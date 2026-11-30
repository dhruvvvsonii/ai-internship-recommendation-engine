@echo off
setlocal
cd /d "%~dp0backend"
set "DATABASE_URL=sqlite:///./pmis.db"
set "PYTHONPATH=%CD%"
set PY=python
where python >nul 2>nul || set PY=py
%PY% --version
if exist venv\Scripts\python.exe call venv\Scripts\activate.bat
python -c "import fastapi, sqlalchemy, jwt, sklearn, numpy; print('Python packages: OK')" || goto :bad
python -c "from app.main import app; print('Backend import: OK')" || goto :bad
python -c "from app.database import Base,engine; Base.metadata.create_all(bind=engine); print('Database: OK')" || goto :bad
echo All local checks passed.
pause
exit /b 0
:bad
echo One or more checks failed.
pause
exit /b 1
