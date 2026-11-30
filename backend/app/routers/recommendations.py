"""AI recommendations and skill-gap analysis."""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db
from ..ml.eligibility import check_scheme_eligibility
from ..ml.recommender import recommend
from ..ml.skill_gap import internship_gap, overall_gap, simulate
from ..security import get_current_user
from ..services import (active_internships, applied_ids, get_or_create_profile,
                        internship_to_dict, profile_to_dict)

router = APIRouter(prefix="/api", tags=["Recommendations"])


def _context(user, db):
    profile = profile_to_dict(get_or_create_profile(db, user))
    return profile, active_internships(db), applied_ids(db, user.id)


@router.get("/recommendations")
def recommendations(top_n: int = Query(10, ge=1, le=50),
                    user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile, internships, applied = _context(user, db)
    return recommend(profile, internships, applied, top_n=top_n)


@router.get("/skill-gap")
def skill_gap(user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile, internships, applied = _context(user, db)
    elig = check_scheme_eligibility(profile)
    result = overall_gap(profile, internships, applied)
    result["eligibility"] = elig
    return result


@router.get("/skill-gap/internship/{internship_id}")
def skill_gap_for_internship(internship_id: int, user: models.User = Depends(get_current_user),
                             db: Session = Depends(get_db)):
    i = db.get(models.Internship, internship_id)
    if not i:
        raise HTTPException(404, "Internship not found")
    profile = profile_to_dict(get_or_create_profile(db, user))
    return internship_gap(profile, internship_to_dict(i))


@router.post("/skill-gap/simulate")
def skill_gap_simulate(data: schemas.SimulateIn, user: models.User = Depends(get_current_user),
                       db: Session = Depends(get_db)):
    profile, internships, applied = _context(user, db)
    return simulate(profile, internships, data.add_skills, applied)
