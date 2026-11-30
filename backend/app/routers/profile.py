"""Student profile, NLP skill extraction and eligibility check."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db
from ..ml.eligibility import check_scheme_eligibility
from ..ml.skills import extract_skills, normalize_skills
from ..security import get_current_user
from ..services import completeness, get_or_create_profile, profile_to_dict

router = APIRouter(prefix="/api", tags=["Profile"])


@router.get("/profile")
def get_profile(user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    p = profile_to_dict(get_or_create_profile(db, user))
    return {"profile": p, "completeness": completeness(p)}


@router.put("/profile")
def update_profile(data: schemas.ProfileIn, user: models.User = Depends(get_current_user),
                   db: Session = Depends(get_db)):
    profile = get_or_create_profile(db, user)
    values = data.model_dump()
    values["skills"] = normalize_skills(values["skills"])
    for k, v in values.items():
        setattr(profile, k, v)
    db.commit()
    db.refresh(profile)
    p = profile_to_dict(profile)
    return {"profile": p, "completeness": completeness(p),
            "eligibility": check_scheme_eligibility(p)}


@router.post("/profile/extract-skills")
def extract(data: schemas.TextIn, user: models.User = Depends(get_current_user)):
    """NLP: find skills mentioned in free text such as a resume or a 'tell us about yourself' answer."""
    return {"skills": extract_skills(data.text)}


@router.get("/eligibility")
def eligibility(user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    return check_scheme_eligibility(profile_to_dict(get_or_create_profile(db, user)))
