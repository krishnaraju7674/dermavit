import io
import json
import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile
from PIL import Image, UnidentifiedImageError
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..auth import current_user, require_role
from ..config import HEATMAP_DIR, MAX_UPLOAD_MB, UPLOAD_DIR
from ..database import get_db
from ..models import Prediction, User
from ..schemas import ReviewIn
from ml.constants import BINARY_FEATURES, DISEASES, NUMERIC_FEATURES, SEVERITIES, SEX_OPTIONS

router = APIRouter(prefix="/api", tags=["predictions"])

# set by main.py at startup
state = {"predictor": None}


def serialize(p: Prediction, full: bool = True) -> dict:
    d = {
        "id": p.id,
        "patient": {"id": p.patient_id, "name": p.patient.name},
        "disease": p.disease, "confidence": p.confidence,
        "severity": p.severity, "severity_confidence": p.severity_confidence,
        "status": p.status, "final_diagnosis": p.final_diagnosis,
        "doctor": p.doctor.name if p.doctor else None,
        "created_at": p.created_at.isoformat(), "demo_model": bool(p.demo_model),
        "image_url": f"/files/uploads/{p.image_file}",
    }
    if full:
        d.update(
            heatmap_url=f"/files/heatmaps/{p.heatmap_file}" if p.heatmap_file else None,
            clinical=json.loads(p.clinical_json),
            disease_probs=json.loads(p.disease_probs_json),
            severity_probs=json.loads(p.severity_probs_json),
            shap=json.loads(p.shap_json),
            recommendations=json.loads(p.recommendations_json),
            doctor_notes=p.doctor_notes, model_version=p.model_version,
            reviewed_at=p.reviewed_at.isoformat() if p.reviewed_at else None,
        )
    return d


@router.get("/meta")
def meta():
    return {
        "diseases": DISEASES, "severities": SEVERITIES, "sex_options": SEX_OPTIONS,
        "numeric_features": NUMERIC_FEATURES, "binary_features": BINARY_FEATURES,
        "model": state["predictor"].model_version if state["predictor"] else None,
        "demo_model": state["predictor"].is_demo if state["predictor"] else True,
    }


@router.post("/predictions")
def create_prediction(
    image: UploadFile = File(...),
    clinical: str = Form("{}"),
    user: User = Depends(require_role("patient")),
    db: Session = Depends(get_db),
):
    raw = image.file.read(MAX_UPLOAD_MB * 1024 * 1024 + 1)
    if len(raw) > MAX_UPLOAD_MB * 1024 * 1024:
        raise HTTPException(413, f"Image larger than {MAX_UPLOAD_MB} MB")
    try:
        img = Image.open(io.BytesIO(raw))
        img.load()
        img = img.convert("RGB")
    except (UnidentifiedImageError, OSError):
        raise HTTPException(400, "File is not a valid image")
    try:
        clin = json.loads(clinical)
        assert isinstance(clin, dict)
    except Exception:
        raise HTTPException(400, "clinical must be a JSON object")

    uid = uuid.uuid4().hex
    img.thumbnail((1024, 1024))
    img.save(UPLOAD_DIR / f"{uid}.jpg", quality=92)  # re-encoding also strips EXIF metadata
    heat_name = f"{uid}.png"
    res = state["predictor"].predict(img, clin, HEATMAP_DIR / heat_name)

    p = Prediction(
        patient_id=user.id, image_file=f"{uid}.jpg",
        heatmap_file=heat_name if res["has_heatmap"] else None,
        clinical_json=json.dumps(res["clinical"]),
        disease=res["disease"], confidence=res["confidence"],
        severity=res["severity"], severity_confidence=res["severity_confidence"],
        disease_probs_json=json.dumps(res["disease_probs"]),
        severity_probs_json=json.dumps(res["severity_probs"]),
        shap_json=json.dumps(res["shap"]),
        recommendations_json=json.dumps(res["recommendations"]),
        model_version=res["model_version"], demo_model=int(res["demo_model"]),
    )
    db.add(p)
    db.commit()
    return serialize(p)


@router.get("/predictions")
def list_predictions(
    status: str | None = Query(default=None),
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
):
    q = select(Prediction).order_by(Prediction.created_at.desc())
    if user.role == "patient":
        q = q.where(Prediction.patient_id == user.id)
    if status:
        q = q.where(Prediction.status == status)
    return [serialize(p, full=False) for p in db.scalars(q)]


def _get_visible(pid: int, user: User, db: Session) -> Prediction:
    p = db.get(Prediction, pid)
    if not p or (user.role == "patient" and p.patient_id != user.id):
        raise HTTPException(404, "Prediction not found")
    return p


@router.get("/predictions/{pid}")
def get_prediction(pid: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    return serialize(_get_visible(pid, user, db))


@router.post("/predictions/{pid}/review")
def review(pid: int, body: ReviewIn, doctor: User = Depends(require_role("doctor")), db: Session = Depends(get_db)):
    p = _get_visible(pid, doctor, db)
    if body.decision == "modify":
        if body.final_diagnosis not in DISEASES:
            raise HTTPException(400, "final_diagnosis must be one of the supported diseases")
        p.status, p.final_diagnosis = "modified", body.final_diagnosis
    elif body.decision == "approve":
        p.status, p.final_diagnosis = "approved", p.disease
    else:
        p.status, p.final_diagnosis = "rejected", None
    p.doctor_id, p.doctor_notes = doctor.id, body.notes
    p.reviewed_at = datetime.now(timezone.utc)
    db.commit()
    return serialize(p)
