"""
AI-based Internship Recommendation Engine for the PM Internship Scheme.

Run (from the backend folder):
    uvicorn app.main:app --reload
Then open http://localhost:8000  (API docs: http://localhost:8000/docs)
"""
from contextlib import asynccontextmanager
import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from .config import FRONTEND_DIR
from .database import Base, SessionLocal, engine
from .routers import applications, auth, internships, meta, profile, recommendations
from .seed import seed_internships


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Runs once when the server starts."""
    Base.metadata.create_all(bind=engine)          # create tables if they do not exist
    db = SessionLocal()
    try:
        seed_internships(db)                       # load sample internships on first run
    finally:
        db.close()
    yield


app = FastAPI(
    lifespan=lifespan,
    title="PMIS Internship Recommendation Engine",
    description="AI-based internship recommendations, eligibility checks and skill-gap analysis "
                "for the PM Internship Scheme.",
    version="1.0.0",
)

# Same-origin production hosting needs no CORS exception. Configure explicit origins
# for a separately hosted frontend or local development server.
allowed_origins = [origin.strip() for origin in os.getenv("ALLOWED_ORIGINS", "").split(",") if origin.strip()]
if allowed_origins:
    app.add_middleware(CORSMiddleware, allow_origins=allowed_origins,
                       allow_methods=["*"], allow_headers=["*"])

for r in (auth, profile, internships, recommendations, applications, meta):
    app.include_router(r.router)


# Serve the HTML/CSS/JS frontend from the same server (must be mounted last)
if FRONTEND_DIR.exists():
    app.mount("/", StaticFiles(directory=str(FRONTEND_DIR), html=True), name="frontend")
