"""Helpers shared by the routers: convert database rows to plain dicts for the ML engine."""
from sqlalchemy.orm import Session

from . import models

PROFILE_FIELDS = [
    "date_of_birth", "gender", "phone", "state", "district", "highest_qualification", "degree",
    "institute_name", "institute_type", "professional_qualification", "is_final_year",
    "in_full_time_education", "is_indian_citizen", "in_full_time_employment", "family_income",
    "family_govt_employee", "skills", "interests", "resume_text", "preferred_sectors",
    "preferred_locations", "willing_to_relocate",
]

INTERNSHIP_FIELDS = [
    "id", "title", "company", "sector", "city", "state", "description", "required_skills",
    "preferred_skills", "min_qualification", "eligible_degrees", "stipend_monthly",
    "duration_months", "seats",
]

# fields that make a profile "complete" (used for the progress bar)
_COMPLETENESS_FIELDS = ["date_of_birth", "phone", "state", "district", "highest_qualification",
                        "institute_name", "family_income", "skills", "interests",
                        "preferred_sectors", "preferred_locations"]


def profile_to_dict(profile) -> dict:
    if profile is None:
        return {}
    d = {f: getattr(profile, f) for f in PROFILE_FIELDS}
    if d["date_of_birth"] is not None:
        d["date_of_birth"] = d["date_of_birth"].isoformat()
    for f in ("skills", "preferred_sectors", "preferred_locations"):
        d[f] = d[f] or []
    return d


def internship_to_dict(i) -> dict:
    d = {f: getattr(i, f) for f in INTERNSHIP_FIELDS}
    for f in ("required_skills", "preferred_skills", "eligible_degrees"):
        d[f] = d[f] or []
    return d


def active_internships(db: Session) -> list:
    rows = db.query(models.Internship).filter(models.Internship.is_active.is_(True)).all()
    return [internship_to_dict(r) for r in rows]


def applied_ids(db: Session, user_id: int) -> list:
    rows = (db.query(models.Application.internship_id)
            .filter(models.Application.user_id == user_id,
                    models.Application.status != "withdrawn").all())
    return [r[0] for r in rows]


def completeness(profile_dict: dict) -> int:
    if not profile_dict:
        return 0
    filled = sum(1 for f in _COMPLETENESS_FIELDS if profile_dict.get(f) not in (None, "", []))
    return round(filled / len(_COMPLETENESS_FIELDS) * 100)


def get_or_create_profile(db: Session, user) -> models.StudentProfile:
    if user.profile is None:
        user.profile = models.StudentProfile(user_id=user.id, skills=[], preferred_sectors=[],
                                             preferred_locations=[])
        db.add(user.profile)
        db.commit()
        db.refresh(user)
    return user.profile
