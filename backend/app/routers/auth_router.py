from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..auth import create_token, current_user, hash_password, verify_password
from ..config import DOCTOR_INVITE_CODE, SEED_DEMO_USERS
from ..database import get_db
from ..models import PatientProfile, User
from ..schemas import LoginIn, ProfileIn, RegisterIn

router = APIRouter(prefix="/api", tags=["auth"])


def user_out(u: User) -> dict:
    p = u.profile
    return {
        "id": u.id, "name": u.name, "email": u.email, "role": u.role,
        "profile": {"age": p.age, "sex": p.sex, "phone": p.phone, "medical_history": p.medical_history} if p else None,
    }


@router.post("/auth/register")
def register(body: RegisterIn, db: Session = Depends(get_db)):
    email = body.email.lower()
    if db.scalar(select(User).where(User.email == email)):
        raise HTTPException(409, "Email already registered")
    if body.role == "doctor" and (not DOCTOR_INVITE_CODE or body.doctor_code != DOCTOR_INVITE_CODE):
        raise HTTPException(403, "Invalid doctor invite code")
    u = User(name=body.name.strip(), email=email, password_hash=hash_password(body.password), role=body.role)
    if body.role == "patient":
        u.profile = PatientProfile()
    db.add(u)
    db.commit()
    return {"registered": True}


@router.post("/auth/login")
def login(body: LoginIn, db: Session = Depends(get_db)):
    u = db.scalar(select(User).where(User.email == body.email.lower()))
    # Reject the old seeded credentials without deleting historical records.
    legacy_demo = (body.email.lower(), body.password) in {
        ("patient@demo.com", "patient123"), ("doctor@demo.com", "doctor123")
    }
    if (legacy_demo and not SEED_DEMO_USERS) or not u or not verify_password(body.password, u.password_hash):
        raise HTTPException(401, "Incorrect email or password")
    return {"token": create_token(u), "user": user_out(u)}


@router.get("/auth/me")
def me(user: User = Depends(current_user)):
    return user_out(user)


@router.put("/profile")
def update_profile(body: ProfileIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    if user.role != "patient":
        raise HTTPException(403, "Patients only")
    if not user.profile:
        user.profile = PatientProfile()
    for k, v in body.model_dump().items():
        setattr(user.profile, k, v)
    db.commit()
    return user_out(user)
