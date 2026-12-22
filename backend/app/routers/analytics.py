from collections import Counter

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..auth import current_user
from ..database import get_db
from ..models import Prediction, User
from ml.constants import DISEASES, SEVERITIES

router = APIRouter(prefix="/api", tags=["analytics"])


@router.get("/analytics")
def analytics(user: User = Depends(current_user), db: Session = Depends(get_db)):
    """Health analytics: whole system for doctors, own history for patients."""
    q = select(Prediction).order_by(Prediction.created_at)
    if user.role == "patient":
        q = q.where(Prediction.patient_id == user.id)
    rows = list(db.scalars(q))
    dz, sv = Counter(r.disease for r in rows), Counter(r.severity for r in rows)
    st = Counter(r.status for r in rows)
    per_day = Counter(r.created_at.strftime("%Y-%m-%d") for r in rows)
    reviewed = [r for r in rows if r.status != "pending"]
    agree = [r for r in reviewed if r.status == "approved"]
    return {
        "total": len(rows),
        "pending": st["pending"],
        "avg_confidence": round(sum(r.confidence for r in rows) / len(rows), 3) if rows else 0,
        "approval_rate": round(len(agree) / len(reviewed), 3) if reviewed else None,
        "by_disease": [{"name": d, "count": dz[d]} for d in DISEASES],
        "by_severity": [{"name": s, "count": sv[s]} for s in SEVERITIES],
        "by_status": [{"name": k, "count": v} for k, v in st.items()],
        "per_day": [{"date": k, "count": v} for k, v in sorted(per_day.items())],
    }
