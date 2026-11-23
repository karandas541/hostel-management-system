#!/usr/bin/env bash
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "====================================================================="
echo "         HOSTEL MANAGEMENT SYSTEM - ONE-CLICK LAUNCHER"
echo "====================================================================="
echo ""

if [ -f ".venv/bin/python" ]; then
    PYTHON_EXE=".venv/bin/python"
elif command -v python3 &>/dev/null; then
    PYTHON_EXE="python3"
else
    echo "[ERROR] Python 3 not found!"
    exit 1
fi

"$PYTHON_EXE" scripts/launcher.py "$@"
