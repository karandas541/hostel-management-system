#!/usr/bin/env bash
# ==============================================================================
# Render Build Script for Hostel Management System
# Compiles Python dependencies and builds the production React 18 SPA.
# ==============================================================================

set -o errexit  # Exit immediately if a command exits with a non-zero status

echo "==> Step 1: Installing Python backend dependencies..."
python -m pip install --upgrade pip
pip install -r requirements.txt

echo "==> Step 2: Installing frontend Node.js dependencies..."
npm --prefix frontend install --include=dev

echo "==> Step 3: Compiling React production bundle with Vite..."
npm --prefix frontend run build

echo "==> Step 4: Verifying compiled distribution assets..."
if [ -d "frontend/dist" ] && [ -f "frontend/dist/index.html" ]; then
    echo "==> Build successful! frontend/dist is ready for FastAPI static serving."
else
    echo "==> ERROR: frontend/dist/index.html not found after build!"
    exit 1
fi
