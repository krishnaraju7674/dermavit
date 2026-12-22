"""End-to-end API test.  Run from backend/:  pytest -q"""
import io
import json
import os
import tempfile
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

_tmp = tempfile.mkdtemp()
os.environ["SEED_DEMO_USERS"] = "1"
os.environ["DATABASE_URL"] = f"sqlite:///{_tmp}/test.db"

from fastapi.testclient import TestClient  # noqa: E402

from app import config  # noqa: E402

config.DATA_DIR = Path(_tmp)
config.UPLOAD_DIR = Path(_tmp) / "uploads"
config.HEATMAP_DIR = Path(_tmp) / "heatmaps"

from app.main import app  # noqa: E402


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c


def login(c, email, pw):
    r = c.post("/api/auth/login", json={"email": email, "password": pw})
    assert r.status_code == 200, r.text
    return {"Authorization": "Bearer " + r.json()["token"]}


def fake_image():
    arr = (np.random.rand(160, 160, 3) * 255).astype("uint8")
    buf = io.BytesIO()
    Image.fromarray(arr).save(buf, "JPEG")
    return buf.getvalue()


def test_file_routes(client):
    assert client.get("/files/test.db").status_code == 404
    assert client.get("/api/missing").status_code == 404


@pytest.mark.skipif(not (config.BASE_DIR.parent / "frontend/dist/index.html").exists(),
                    reason="Build the frontend first")
def test_frontend(client):
    home = client.get("/")
    assert home.status_code == 200 and '<div id="root">' in home.text
    for path in ("/login", "/patient/new", "/doctor", "/case/1"):
        assert client.get(path).content == home.content
    assert client.get("/examples/scabies.png").headers["content-type"] == "image/png"


def test_full_flow(client):
    assert client.get("/api/health").json()["status"] == "ok"
    assert len(client.get("/api/meta").json()["diseases"]) == 8

    # auth rules
    assert client.post("/api/auth/register", json={"name": "Doc", "email": "x@y.com", "password": "secret1",
                                                   "role": "doctor", "doctor_code": "bad"}).status_code == 403
    assert client.get("/api/predictions").status_code == 401

    patient, doctor = login(client, "patient@demo.com", "patient123"), login(client, "doctor@demo.com", "doctor123")

    # patient submits image + symptoms
    clinical = {"age": 9, "sex": "male", "fever": 1, "itching": 1, "lesion_count": 120, "temperature_c": 38.4}
    r = client.post("/api/predictions", headers=patient,
                    files={"image": ("lesion.jpg", fake_image(), "image/jpeg")},
                    data={"clinical": json.dumps(clinical)})
    assert r.status_code == 200, r.text
    pred = r.json()
    assert pred["disease"] and 0 <= pred["confidence"] <= 1
    assert abs(sum(pred["disease_probs"].values()) - 1) < 1e-3
    assert pred["severity"] in ("Mild", "Moderate", "Severe")
    assert pred["heatmap_url"] and pred["shap"] and pred["recommendations"]["recommended_actions"]
    assert client.get(pred["heatmap_url"]).status_code == 200

    # bad uploads
    assert client.post("/api/predictions", headers=patient, files={"image": ("a.txt", b"nope", "text/plain")}
                       ).status_code == 400
    assert client.post("/api/predictions", headers=doctor,
                       files={"image": ("l.jpg", fake_image(), "image/jpeg")}).status_code == 403

    # doctor workflow
    assert client.get("/api/predictions?status=pending", headers=doctor).json()[0]["id"] == pred["id"]
    assert client.post(f"/api/predictions/{pred['id']}/review", headers=patient,
                       json={"decision": "approve"}).status_code == 403
    rv = client.post(f"/api/predictions/{pred['id']}/review", headers=doctor,
                     json={"decision": "modify", "final_diagnosis": "Measles", "notes": "Koplik spots seen"})
    assert rv.status_code == 200 and rv.json()["status"] == "modified" and rv.json()["final_diagnosis"] == "Measles"

    # patient sees the verdict; analytics available
    assert client.get(f"/api/predictions/{pred['id']}", headers=patient).json()["doctor_notes"] == "Koplik spots seen"
    a = client.get("/api/analytics", headers=doctor).json()
    assert a["total"] == 1 and a["pending"] == 0
