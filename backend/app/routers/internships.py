"""Browse and search internships."""
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import or_
from sqlalchemy.orm import Session

from .. import models
from ..database import get_db
from ..security import get_current_user
from ..services import internship_to_dict

router = APIRouter(prefix="/api/internships", tags=["Internships"])


@router.get("")
def list_internships(search: Optional[str] = None, sector: Optional[str] = None,
                     state: Optional[str] = None, page: int = Query(1, ge=1),
                     page_size: int = Query(12, ge=1, le=50),
                     user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    q = db.query(models.Internship).filter(models.Internship.is_active.is_(True))
    if search:
        like = f"%{search.strip()}%"
        q = q.filter(or_(models.Internship.title.ilike(like), models.Internship.company.ilike(like),
                         models.Internship.description.ilike(like), models.Internship.city.ilike(like)))
    if sector:
        q = q.filter(models.Internship.sector == sector)
    if state:
        q = q.filter(models.Internship.state == state)
    total = q.count()
    rows = (q.order_by(models.Internship.id).offset((page - 1) * page_size).limit(page_size).all())
    return {"total": total, "page": page, "page_size": page_size,
            "pages": max(1, -(-total // page_size)),
            "items": [internship_to_dict(r) for r in rows]}


@router.get("/{internship_id}")
def get_internship(internship_id: int, user: models.User = Depends(get_current_user),
                   db: Session = Depends(get_db)):
    i = db.get(models.Internship, internship_id)
    if not i:
        raise HTTPException(404, "Internship not found")
    return internship_to_dict(i)
