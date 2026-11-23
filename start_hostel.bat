@echo off
setlocal enabledelayedexpansion
title Hostel Management System - One-Click Launcher
cd /d "%~dp0"

echo =====================================================================
echo          HOSTEL MANAGEMENT SYSTEM - ONE-CLICK LAUNCHER
echo =====================================================================
echo.

:: 1. Verify Virtual Environment
if not exist ".venv\Scripts\python.exe" (
    echo [ERROR] Python virtual environment (.venv) not found!
    echo.
    echo Please set up the environment before running:
    echo   python -m venv .venv
    echo   .venv\Scripts\pip install -r requirements.txt
    echo.
    pause
    exit /b 1
)

:: 2. Launch the Python Process Orchestrator
".venv\Scripts\python.exe" scripts\launcher.py %*

if errorlevel 1 (
    echo.
    echo [ERROR] Launcher encountered an unexpected error.
    pause
    exit /b 1
)
