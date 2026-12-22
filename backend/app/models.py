from datetime import datetime, timezone

from sqlalchemy import Float, ForeignKey, Integer, String, Text, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


def now():
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120))
    email: Mapped[str] = mapped_column(String(160), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(300))
    role: Mapped[str] = mapped_column(String(10))  # patient | doctor
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)
    profile: Mapped["PatientProfile"] = relationship(back_populates="user", uselist=False, cascade="all, delete")


class PatientProfile(Base):
    __tablename__ = "patient_profiles"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), unique=True)
    age: Mapped[int | None] = mapped_column(Integer, nullable=True)
    sex: Mapped[str | None] = mapped_column(String(10), nullable=True)
    phone: Mapped[str | None] = mapped_column(String(30), nullable=True)
    medical_history: Mapped[str | None] = mapped_column(Text, nullable=True)
    user: Mapped[User] = relationship(back_populates="profile")


class Prediction(Base):
    __tablename__ = "predictions"
    id: Mapped[int] = mapped_column(primary_key=True)
    patient_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    image_file: Mapped[str] = mapped_column(String(200))
    heatmap_file: Mapped[str | None] = mapped_column(String(200), nullable=True)
    clinical_json: Mapped[str] = mapped_column(Text)
    disease: Mapped[str] = mapped_column(String(60))
    confidence: Mapped[float] = mapped_column(Float)
    severity: Mapped[str] = mapped_column(String(20))
    severity_confidence: Mapped[float] = mapped_column(Float)
    disease_probs_json: Mapped[str] = mapped_column(Text)
    severity_probs_json: Mapped[str] = mapped_column(Text)
    shap_json: Mapped[str] = mapped_column(Text)
    recommendations_json: Mapped[str] = mapped_column(Text)
    model_version: Mapped[str] = mapped_column(String(120))
    demo_model: Mapped[int] = mapped_column(Integer, default=1)
    # doctor approval workflow
    status: Mapped[str] = mapped_column(String(15), default="pending")  # pending | approved | rejected | modified
    doctor_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    final_diagnosis: Mapped[str | None] = mapped_column(String(60), nullable=True)
    doctor_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now, index=True)

    patient: Mapped[User] = relationship(foreign_keys=[patient_id])
    doctor: Mapped[User | None] = relationship(foreign_keys=[doctor_id])
