#!/usr/bin/env bash
# Hostel Management System - 7-Role Python Desktop Application
cd "$(dirname "$0")"

if [ -f ".venv/bin/python" ]; then
    PYTHON_BIN=".venv/bin/python"
else
    PYTHON_BIN="python3"
fi

echo "====================================================================="
echo "   Launching Hostel Management System (Python Desktop Window)..."
echo "====================================================================="
exec "$PYTHON_BIN" main.py "$@"
