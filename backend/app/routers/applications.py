"""Apply to internships and track applications."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import models, schemas
from ..config import MAX_ACTIVE_APPLICATIONS
from ..database import get_db
from ..ml.eligibility import check_scheme_eligibility, meets_internship_requirements
from ..ml.recommender import score_internships
from ..security import get_current_user
from ..services import (applied_ids, get_or_create_profile, internship_to_dict,
                        profile_to_dict)

router = APIRouter(prefix="/api/applications", tags=["Applications"])


def _out(a):
    return {"id": a.id, "status": a.status, "match_score": a.match_score,
            "applied_at": a.applied_at.isoformat() if a.applied_at else None,
            "internship": internship_to_dict(a.internship)}


@router.get("")
def my_applications(user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = (db.query(models.Application).filter(models.Application.user_id == user.id)
            .order_by(models.Application.applied_at.desc()).all())
    return {"items": [_out(a) for a in rows], "max_active": MAX_ACTIVE_APPLICATIONS}


@router.post("")
def apply(data: schemas.ApplyIn, user: models.User = Depends(get_current_user),
          db: Session = Depends(get_db)):
    internship = db.get(models.Internship, data.internship_id)
    if not internship or not internship.is_active:
        raise HTTPException(404, "Internship not found")
    profile = profile_to_dict(get_or_create_profile(db, user))

    elig = check_scheme_eligibility(profile)
    if not elig["eligible"]:
        raise HTTPException(400, elig["summary"])
    i = internship_to_dict(internship)
    ok, msg = meets_internship_requirements(profile, i)
    if not ok:
        raise HTTPException(400, msg)
    if len(applied_ids(db, user.id)) >= MAX_ACTIVE_APPLICATIONS:
        raise HTTPException(400, f"You can have at most {MAX_ACTIVE_APPLICATIONS} active applications")

    existing = (db.query(models.Application)
                .filter_by(user_id=user.id, internship_id=internship.id).first())
    if existing and existing.status != "withdrawn":
        raise HTTPException(400, "You have already applied for this internship")

    score = score_internships(profile, [i])
    match = score[0]["match_score"] if score else None
    if existing:                                   # re-apply after withdrawing
        existing.status, existing.match_score = "applied", match
        app = existing
    else:
        app = models.Application(user_id=user.id, internship_id=internship.id, match_score=match)
        db.add(app)
    db.commit()
    db.refresh(app)
    return _out(app)


@router.delete("/{application_id}")
def withdraw(application_id: int, user: models.User = Depends(get_current_user),
             db: Session = Depends(get_db)):
    app = db.get(models.Application, application_id)
    if not app or app.user_id != user.id:
        raise HTTPException(404, "Application not found")
    app.status = "withdrawn"
    db.commit()
    return {"ok": True}
