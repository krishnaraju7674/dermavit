from typing import Literal, Optional

from pydantic import BaseModel, Field


class RegisterIn(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    email: str = Field(pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    password: str = Field(min_length=6, max_length=100)
    role: Literal["patient", "doctor"] = "patient"
    doctor_code: Optional[str] = None


class LoginIn(BaseModel):
    email: str
    password: str


class ProfileIn(BaseModel):
    age: Optional[int] = Field(default=None, ge=0, le=120)
    sex: Optional[Literal["male", "female", "other"]] = None
    phone: Optional[str] = Field(default=None, max_length=30)
    medical_history: Optional[str] = Field(default=None, max_length=2000)


class ReviewIn(BaseModel):
    decision: Literal["approve", "reject", "modify"]
    final_diagnosis: Optional[str] = None
    notes: Optional[str] = Field(default=None, max_length=2000)
