"""Start PMIS locally with SQLite. No PostgreSQL setup is required."""
import uvicorn

if __name__ == "__main__":
    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=False)
