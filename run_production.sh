#!/usr/bin/env bash
# =====================================================================
# Launch Hostel Management System in Unified Production Mode
# =====================================================================

export ENVIRONMENT=${ENVIRONMENT:-production}
export PORT=${PORT:-8000}
export HOST=${HOST:-0.0.0.0}

echo "Starting Uvicorn production server on ${HOST}:${PORT}..."
exec python -m uvicorn api.main:app --host "${HOST}" --port "${PORT}" --workers 1 --proxy-headers
