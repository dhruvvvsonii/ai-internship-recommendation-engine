"""Request / response models (Pydantic). FastAPI uses these to validate JSON input."""
from datetime import date
from typing import List, Optional

from pydantic import BaseModel, Field, field_validator


class RegisterIn(BaseModel):
    full_name: str = Field(min_length=2, max_length=120)
    email: str = Field(min_length=5, max_length=160)
    password: str = Field(min_length=6, max_length=128)

    @field_validator("email")
    @classmethod
    def valid_email(cls, v):
        v = v.strip().lower()
        if "@" not in v or "." not in v.split("@")[-1]:
            raise ValueError("Enter a valid email address")
        return v


class LoginIn(BaseModel):
    email: str
    password: str


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: dict


class ProfileIn(BaseModel):
    date_of_birth: Optional[date] = None
    gender: Optional[str] = None
    phone: Optional[str] = None
    state: Optional[str] = None
    district: Optional[str] = None
    highest_qualification: Optional[str] = None
    degree: Optional[str] = None
    institute_name: Optional[str] = None
    institute_type: str = "regular"
    professional_qualification: str = "none"
    is_final_year: bool = False
    in_full_time_education: bool = False
    is_indian_citizen: bool = True
    in_full_time_employment: bool = False
    family_income: Optional[int] = Field(default=None, ge=0)
    family_govt_employee: bool = False
    skills: List[str] = []
    interests: str = ""
    resume_text: str = ""
    preferred_sectors: List[str] = []
    preferred_locations: List[str] = []
    willing_to_relocate: bool = True

    @field_validator("phone")
    @classmethod
    def valid_phone(cls, v):
        if v and (not v.isdigit() or len(v) != 10):
            raise ValueError("Phone number must have 10 digits")
        return v


class TextIn(BaseModel):
    text: str = Field(max_length=20000)


class ApplyIn(BaseModel):
    internship_id: int


class SimulateIn(BaseModel):
    add_skills: List[str] = Field(min_length=1, max_length=10)
