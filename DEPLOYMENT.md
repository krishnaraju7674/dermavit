# Deploy a DermaViT research preview

Use non-sensitive test records only. The current server exposes uploaded images and heatmaps at static file URLs. Anyone with a file URL can retrieve it. Protect the entire test environment before accepting uploads. A real patient service requires per-case authorization on media, private storage, retention controls, a privacy and security review and independent clinical validation.

## 1. Run the API on a persistent Python host

Use a container or VM with HTTPS, a persistent disk and enough memory for PyTorch, SHAP and both checkpoints. Start with one worker and measure peak memory during prediction. Set the service root to backend. Use Python 3.12 or 3.13.

    pip install -r requirements.txt
    python -m uvicorn app.main:app --host 0.0.0.0 --port $PORT --workers 1

Use the port supplied by the host or replace $PORT with 8000. Allow for model startup before health checks. Request /api/health and verify status is ok and the model reports real photos + synthetic clinical data. Keep both files in ml/checkpoints together. The model flag demo_model should stay true.

Set these on the API host, never in the frontend.

| Setting | Value |
| --- | --- |
| SECRET_KEY | A stable random secret. Generate locally with python -c "import secrets; print(secrets.token_urlsafe(48))" |
| DOCTOR_INVITE_CODE | A separate private invitation value. Omit to disable new doctor signups. |
| DATA_DIR | Persistent mounted directory such as /var/data/dermavit. Stores SQLite, uploads and heatmaps. Do not mount over the application or its checkpoints. |
| CORS_ORIGINS | Exact HTTPS frontend origin without a trailing slash. Separate additional trusted origins with commas. |
| SEED_DEMO_USERS | Leave unset or use 0. |
| NO_ALBUMENTATIONS_UPDATE | 1 |

DATABASE_URL is optional. SQLite on a persistent disk is the default for a single test instance. For PostgreSQL install the matching SQLAlchemy driver and configure the database URL privately. A separate database does not persist uploads.

## 2. Import the GitHub repository into Vercel

| Setting | Value |
| --- | --- |
| Production branch | main |
| Root Directory | frontend |
| Framework Preset | Vite |
| Install Command | npm ci |
| Build Command | npm run build |
| Output Directory | dist |
| VITE_API_ORIGIN | Public HTTPS API origin, e.g. https://api.example.org without /api or a trailing slash |

VITE_API_ORIGIN is visible in the browser. Never put a secret in a VITE_ variable. Set it for the intended deployment environments, then redeploy. Do not use localhost for a hosted frontend. Update the backend CORS_ORIGINS to match the actual frontend URL and restart the backend. frontend/vercel.json handles navigation to nested React routes.

Optional VITE_EXAMPLE_ORIGIN points to a permitted static host serving the eight /examples/photo-*.png paths in frontend/src/examples.json. The host must allow cross-origin GET from your frontend. Only publish photos with appropriate rights and update credits for replacements. With no gallery origin and no local research photos the build uses synthetic illustrations. The model weights are unchanged.

## 3. Verify with test data

Reload /register directly. Register, sign in separately, open the patient dashboard, submit a non-sensitive example and check the heatmap and symptom chart. Test doctor review with a separate authorized test account. Restart the backend and confirm history and images persist.

If the API is offline, check HTTPS availability, /api/health, the Vercel build environment and exact CORS origin. A Vite-only deployment cannot run the model. Changes pushed to main can trigger production builds once the Git integration is enabled. Configure the API host separately.

References: [Vercel Vite guide](https://vercel.com/docs/frameworks/frontend/vite), [Vite environment variables](https://vite.dev/guide/env-and-mode), [Vercel function limits](https://vercel.com/docs/functions/limitations).
