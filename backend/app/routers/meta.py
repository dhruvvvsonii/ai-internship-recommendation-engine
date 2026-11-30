"""Dropdown options for the frontend and the dashboard summary."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from .. import models
from ..config import MAX_ACTIVE_APPLICATIONS
from ..database import get_db
from ..ml.eligibility import (INSTITUTE_LABELS, PROFESSIONAL_LABELS, QUALIFICATION_LABELS,
                              check_scheme_eligibility)
from ..ml.recommender import recommend
from ..ml.skill_gap import overall_gap
from ..ml.skills import all_skills
from ..security import get_current_user
from ..seed_data import SECTORS, STATES
from ..services import (active_internships, applied_ids, completeness, get_or_create_profile,
                        profile_to_dict)

router = APIRouter(prefix="/api", tags=["Meta"])


@router.get("/health")
def health():
    return {"status": "ok"}


@router.get("/meta")
def meta():
    return {
        "sectors": SECTORS,
        "states": STATES,
        "skills": all_skills(),
        "qualifications": QUALIFICATION_LABELS,
        "institute_types": INSTITUTE_LABELS,
        "professional_qualifications": PROFESSIONAL_LABELS,
        "degrees": ["B.Tech", "B.E.", "BCA", "B.Sc", "B.Com", "BBA", "BA", "B.Pharma", "Other"],
    }


@router.get("/dashboard")
def dashboard(user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = profile_to_dict(get_or_create_profile(db, user))
    internships = active_internships(db)
    applied = applied_ids(db, user.id)
    elig = check_scheme_eligibility(profile)
    data = {
        "user": {"full_name": user.full_name, "email": user.email},
        "completeness": completeness(profile),
        "eligibility": elig,
        "total_internships": len(internships),
        "applications": len(applied),
        "max_applications": MAX_ACTIVE_APPLICATIONS,
        "top_recommendations": [],
        "top_skills": [],
        "readiness": None,
        "ready_count": 0,
    }
    if elig["eligible"]:
        rec = recommend(profile, internships, applied, top_n=3)
        gap = overall_gap(profile, internships, applied, top_k=3)
        data.update({
            "top_recommendations": rec["recommendations"],
            "qualified_internships": rec["total_considered"],
            "top_skills": gap["skills_to_learn"],
            "readiness": gap["readiness"],
            "ready_count": gap["ready_count"],
            "target_internships": gap["pool_size"],
        })
    return data
