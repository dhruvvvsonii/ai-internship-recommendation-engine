"""Load sample internships into the database.

Runs automatically on startup if the internships table is empty.
To reload manually:  python -m app.seed --reset
"""
import sys

from . import models
from .seed_data import generate_internships


def seed_internships(db, reset=False) -> int:
    if reset:
        db.query(models.Application).delete()
        db.query(models.Internship).delete()
        db.commit()
    if db.query(models.Internship).count() > 0:
        return 0
    rows = generate_internships()
    db.add_all(models.Internship(**r) for r in rows)
    db.commit()
    return len(rows)


if __name__ == "__main__":
    from .database import Base, SessionLocal, engine
    Base.metadata.create_all(bind=engine)
    session = SessionLocal()
    n = seed_internships(session, reset="--reset" in sys.argv)
    print(f"Inserted {n} internships" if n else "Internships already present (use --reset to reload)")
    session.close()
