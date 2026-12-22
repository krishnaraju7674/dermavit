import os
import secrets
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = Path(os.getenv("DATA_DIR", BASE_DIR / "data"))
UPLOAD_DIR = DATA_DIR / "uploads"
HEATMAP_DIR = DATA_DIR / "heatmaps"

# SQLite = zero-setup file database (swap for PostgreSQL via DATABASE_URL if desired)
DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{DATA_DIR / 'skin_ai.db'}")
SECRET_KEY = os.getenv("SECRET_KEY") or secrets.token_urlsafe(48)
TOKEN_EXPIRE_MINUTES = 60 * 12
_invite = BASE_DIR / "data" / "local-invite.txt"
DOCTOR_INVITE_CODE = os.getenv("DOCTOR_INVITE_CODE") or (_invite.read_text().strip() if _invite.is_file() else None)
CHECKPOINT = Path(os.getenv("MODEL_CHECKPOINT", BASE_DIR / "ml" / "checkpoints" / "best_model.pt"))
CORS_ORIGINS = [v.strip() for v in os.getenv("CORS_ORIGINS", "http://localhost:5000,http://127.0.0.1:5000").split(",")]
MAX_UPLOAD_MB = 10

SEED_DEMO_USERS = os.getenv("SEED_DEMO_USERS") == "1"
