@echo off
title PMIS Internship Recommendation Engine

cd /d "%~dp0"

echo.
echo ==========================================
echo   PMIS Internship Recommendation Engine
echo ==========================================
echo.

if not exist ".venv\Scripts\python.exe" (
    echo ERROR: Project virtual environment not found.
    echo.
    echo Please create .venv in this project folder first.
    pause
    exit /b 1
)

call ".venv\Scripts\activate.bat"

cd /d "%~dp0backend"

echo Starting PMIS backend...
echo.
echo Application: http://127.0.0.1:8000
echo API Docs:    http://127.0.0.1:8000/docs
echo.
echo Keep this window open while using PMIS.
echo.

start "" "http://127.0.0.1:8000"

python run_local.py

pause