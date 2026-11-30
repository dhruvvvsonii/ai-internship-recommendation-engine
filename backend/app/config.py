"""App settings, read from environment variables (or a .env file in the backend folder)."""
import os
import secrets
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent          # backend/
PROJECT_DIR = BASE_DIR.parent                              # project root
FRONTEND_DIR = PROJECT_DIR / "frontend"


def _load_dotenv():
    env = BASE_DIR / ".env"
    if env.exists():
        for line in env.read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())


_load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./pmis.db")
# Some hosts give URLs starting with "postgres://"; SQLAlchemy needs "postgresql://"
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = "postgresql+psycopg2://" + DATABASE_URL[len("postgres://"):]
elif DATABASE_URL.startswith("postgresql://"):
    # Keep the driver explicit: SQLAlchemy 2.1 defaults to psycopg (v3), while
    # the production requirements install psycopg2-binary.
    DATABASE_URL = "postgresql+psycopg2://" + DATABASE_URL[len("postgresql://"):]
SECRET_KEY = os.getenv("SECRET_KEY")
if DATABASE_URL.startswith("postgresql") and not SECRET_KEY:
    raise RuntimeError("SECRET_KEY must be set when using PostgreSQL")
SECRET_KEY = SECRET_KEY or secrets.token_urlsafe(32)
TOKEN_EXPIRE_HOURS = int(os.getenv("TOKEN_EXPIRE_HOURS", "24"))
MAX_ACTIVE_APPLICATIONS = int(os.getenv("MAX_ACTIVE_APPLICATIONS", "5"))
