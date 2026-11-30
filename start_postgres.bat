@echo off
title PMIS Recommender (PostgreSQL)
cd /d "%~dp0backend"

set PY=python
where python >nul 2>nul || set PY=py
%PY% --version >nul 2>nul || (
  echo Python was not found. Install Python from python.org and tick "Add Python to PATH".
  pause
  exit /b
)

if not exist venv (
  echo First run: creating Python environment...
  %PY% -m venv venv
)
call venv\Scripts\activate.bat

echo Installing packages. The first time this takes a few minutes...
python -m pip install -q --disable-pip-version-check -r requirements.txt
if errorlevel 1 (
  echo Package install failed. Check your internet connection and try again.
  pause
  exit /b
)

echo.
set /p PGPASS=Type your PostgreSQL password and press Enter:
set DATABASE_URL=postgresql://postgres:%PGPASS%@localhost:5432/pmis_db

python create_db.py
if errorlevel 1 (
  pause
  exit /b
)

echo.
echo ============================================================
echo  App is starting. The browser will open in a few seconds.
echo  KEEP THIS WINDOW OPEN. To stop the app, close this window.
echo ============================================================
start "" cmd /c "timeout /t 8 >nul & start http://localhost:8000"
python -m uvicorn app.main:app
pause
