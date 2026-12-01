@echo off
title Hostel Management System - Desktop Application
cd /d "%~dp0"

echo =====================================================================
echo          HOSTEL MANAGEMENT SYSTEM - 7-ROLE DESKTOP APPLICATION
echo =====================================================================
echo.

REM 1. Verify Virtual Environment
if exist .venv\Scripts\python.exe goto :launch_app

echo [ERROR] Python virtual environment (.venv) not found.
echo.
echo Please set up the environment before running:
echo   python -m venv .venv
echo   .venv\Scripts\pip install -r requirements.txt
echo.
pause
exit /b 1

:launch_app
REM 2. Launch the Native Python Desktop Application Window
.venv\Scripts\python.exe main.py %*

if errorlevel 1 (
    echo.
    echo [ERROR] Application exited with an error.
    pause
    exit /b 1
)
