# DermaViT XAI

A research application for exploring skin photographs and reported symptoms. Patients register, sign in, and submit an assessment. Doctors review cases and record their decisions. The dashboard includes Grad-CAM overlays, SHAP explanations and assessment history.

**Use non-sensitive test data only.** This is not a clinical service. The image classifier was trained on public photographs, while the symptom adjustment and severity estimates depend on synthetic training data. The classifier always selects from eight conditions. It cannot rule out other diagnoses. The [model notes](backend/PHOTO_MODEL.md) describe the evaluation and limitations.

## Run locally

Use Python 3.12 or 3.13 and a recent Node.js LTS with npm. On Windows, run run_app.bat for a single server on port 5000. For manual setup, start in the repository root.

    cd frontend
    npm ci
    npm run build
    cd ../backend
    python -m venv .venv

Activate the environment with .venv\Scripts\Activate.ps1 on Windows or source .venv/bin/activate on Linux. Then run the following from backend.

    python -m pip install -r requirements.txt
    python -m uvicorn app.main:app --host 127.0.0.1 --port 5174

Open http://localhost:5174 and register a patient account. Registration does not sign you in. For doctor registration set DOCTOR_INVITE_CODE privately on the server before startup. Without it, new deployments disable doctor registration. The local signing key resets on each restart unless SECRET_KEY is configured.

For live editing, run FastAPI on port 5000 instead and use npm run dev from frontend on port 5174. Run python -m pytest -q tests from backend for an isolated API test.

## Deployment

See [Vercel and FastAPI setup](DEPLOYMENT.md) for the frontend, backend and storage settings. Both model checkpoints are included. Raw training archives, clinical photographs, local accounts, uploaded files, logs and machine-specific runtimes are excluded.

The public build uses labeled illustrative samples. For research photo sources and license terms, read [image credits](frontend/public/examples/sources.txt). The training datasets include noncommercial and share-alike terms. Verify permissions before reusing models or publishing images. Original project credit goes to the IT26TSA11 team.
