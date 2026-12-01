@echo off
title Hostel Management System - Desktop Window
cd /d "%~dp0"
echo =====================================================================
echo   Launching Hostel Management System (7-Role Desktop Application)...
echo =====================================================================
.venv\Scripts\python.exe main.py
if errorlevel 1 pause
