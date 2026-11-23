@echo off
title Hostel Management System - Production Server
echo =====================================================================
echo   Launching Hostel Management System (Production Mode)
echo   FastAPI Backend + React 18 SPA Unified Server
echo =====================================================================

set ENVIRONMENT=production
set COOKIE_SECURE=False

.venv\Scripts\python.exe -m uvicorn api.main:app --host 0.0.0.0 --port 8000 --workers 1 --proxy-headers
pause
