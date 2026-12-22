"""Serve the API and the Vite build together on http://127.0.0.1:5000."""
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import select

from . import config
from .auth import hash_password
from .database import Base, SessionLocal, engine
from .models import PatientProfile, User
from .routers import analytics, auth_router, predictions

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("app")


def seed_demo_users():
    with SessionLocal() as db:
        if db.scalar(select(User).limit(1)):
            return
        doctor = User(name="Dr. Demo Doctor", email="doctor@demo.com", role="doctor",
                      password_hash=hash_password("doctor123"))
        patient = User(name="Demo Patient", email="patient@demo.com", role="patient",
                       password_hash=hash_password("patient123"))
        patient.profile = PatientProfile(age=28, sex="female", phone="9999999999", medical_history="No known allergies")
        db.add_all([doctor, patient])
        db.commit()
        log.info("Seeded the two demo accounts")


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(engine)
    if config.SEED_DEMO_USERS:
        seed_demo_users()
    from ml.predictor import Predictor  # imported here so the API starts fast and errors are logged

    predictions.state["predictor"] = Predictor(config.CHECKPOINT)
    yield


app = FastAPI(title="Explainable Multimodal ViT - Skin Disease Diagnosis", version="1.0.0", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=config.CORS_ORIGINS, allow_methods=["*"], allow_headers=["*"])
app.include_router(auth_router.router)
app.include_router(predictions.router)
app.include_router(analytics.router)

# Never serve the parent data directory, which also contains the SQLite database.
for directory in (config.UPLOAD_DIR, config.HEATMAP_DIR):
    directory.mkdir(parents=True, exist_ok=True)
    app.mount(f"/files/{directory.name}", StaticFiles(directory=directory), name=directory.name)


@app.get("/api/health")
def health():
    p = predictions.state["predictor"]
    return {"status": "ok", "model": p.model_version if p else None, "demo_model": p.is_demo if p else None}


# The API also works before the first frontend build, e.g. during backend tests.
dist = config.BASE_DIR.parent / "frontend" / "dist"
if (dist / "index.html").is_file():
    app.mount("/assets", StaticFiles(directory=dist / "assets"), name="assets")
    app.mount("/examples", StaticFiles(directory=dist / "examples"), name="examples")

    def frontend():
        return FileResponse(dist / "index.html", headers={"Cache-Control": "no-cache"})

    # Support direct links and reloads on React Router pages without masking API errors.
    for path in ("/", "/login", "/register", "/patient", "/patient/new", "/profile", "/doctor", "/case/{id}"):
        app.add_api_route(path, frontend, methods=["GET", "HEAD"], include_in_schema=False)
