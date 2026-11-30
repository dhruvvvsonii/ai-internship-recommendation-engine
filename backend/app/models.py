"""Database tables (SQLAlchemy ORM). See database/schema.sql for the same schema in plain SQL."""
from datetime import datetime

from sqlalchemy import (Boolean, Column, Date, DateTime, Float, ForeignKey, Integer, String,
                        Text, UniqueConstraint, JSON)
from sqlalchemy.orm import relationship

from .database import Base


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    full_name = Column(String(120), nullable=False)
    email = Column(String(160), unique=True, nullable=False, index=True)
    password_hash = Column(String(256), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    profile = relationship("StudentProfile", back_populates="user", uselist=False,
                           cascade="all, delete-orphan")
    applications = relationship("Application", back_populates="user", cascade="all, delete-orphan")


class StudentProfile(Base):
    __tablename__ = "student_profiles"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)

    # personal
    date_of_birth = Column(Date)
    gender = Column(String(20))
    phone = Column(String(15))
    state = Column(String(60))
    district = Column(String(80))

    # education
    highest_qualification = Column(String(20))      # class_10 | class_12 | iti | diploma | graduate | postgraduate
    degree = Column(String(60))                     # B.Tech, BCA, B.Com ...
    institute_name = Column(String(160))
    institute_type = Column(String(20), default="regular")
    professional_qualification = Column(String(20), default="none")
    is_final_year = Column(Boolean, default=False)
    in_full_time_education = Column(Boolean, default=False)

    # eligibility declarations
    is_indian_citizen = Column(Boolean, default=True)
    in_full_time_employment = Column(Boolean, default=False)
    family_income = Column(Integer)
    family_govt_employee = Column(Boolean, default=False)

    # skills & preferences
    skills = Column(JSON, default=list)
    interests = Column(Text, default="")
    resume_text = Column(Text, default="")
    preferred_sectors = Column(JSON, default=list)
    preferred_locations = Column(JSON, default=list)
    willing_to_relocate = Column(Boolean, default=True)

    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    user = relationship("User", back_populates="profile")


class Internship(Base):
    __tablename__ = "internships"
    id = Column(Integer, primary_key=True)
    title = Column(String(160), nullable=False)
    company = Column(String(160), nullable=False)
    sector = Column(String(80), nullable=False, index=True)
    city = Column(String(80))
    state = Column(String(60), index=True)
    description = Column(Text)
    required_skills = Column(JSON, default=list)
    preferred_skills = Column(JSON, default=list)
    min_qualification = Column(String(20), default="class_10")
    eligible_degrees = Column(JSON, default=list)
    stipend_monthly = Column(Integer, default=5000)
    duration_months = Column(Integer, default=12)
    seats = Column(Integer, default=1)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class Application(Base):
    __tablename__ = "applications"
    __table_args__ = (UniqueConstraint("user_id", "internship_id", name="uq_user_internship"),)
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    internship_id = Column(Integer, ForeignKey("internships.id", ondelete="CASCADE"), nullable=False)
    status = Column(String(20), default="applied")   # applied | shortlisted | selected | rejected | withdrawn
    match_score = Column(Float)
    applied_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="applications")
    internship = relationship("Internship")
