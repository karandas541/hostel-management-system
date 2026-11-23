"""
Hostel Management System - Local Process Manager & Launcher.
Orchestrates FastAPI backend and React/Vite frontend with health monitoring,
duplicate instance prevention, LAN IP discovery, and clean shutdown.
"""

import os
import sys
import time
import socket
import argparse
import subprocess
import webbrowser
from pathlib import Path

# Force immediate line flushing
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(line_buffering=True)
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(line_buffering=True)

BASE_DIR = Path(__file__).resolve().parents[1]
FRONTEND_DIR = BASE_DIR / "frontend"
DATABASE_FILE = BASE_DIR / "database" / "hostel.db"
PYTHON_EXE = BASE_DIR / ".venv" / "Scripts" / "python.exe"
if not PYTHON_EXE.exists():
    PYTHON_EXE = Path(sys.executable)


def get_local_lan_ip():
    """Detect local network IPv4 address for college LAN/Wi-Fi sharing safely without internet."""
    try:
        hostname = socket.gethostname()
        ip = socket.gethostbyname(hostname)
        if ip and not ip.startswith("127."):
            return ip
    except Exception:
        pass
    return "127.0.0.1"


def is_port_in_use(port, host="127.0.0.1"):
    """Check if a network port is currently occupied."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.5)
        return s.connect_ex((host, port)) == 0


def check_api_health(url="http://127.0.0.1:8000/api/health", timeout=1.5):
    """Probe the backend API health endpoint."""
    try:
        import urllib.request
        import json
        req = urllib.request.Request(url, headers={"User-Agent": "HostelLauncher/1.0"})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            if resp.status == 200:
                data = json.loads(resp.read().decode())
                return True, data
            return False, f"HTTP {resp.status}"
    except Exception as e:
        return False, str(e)


def check_preflight():
    """Verify prerequisites, dependencies, and database presence."""
    print("=" * 68)
    print("   HOSTEL MANAGEMENT SYSTEM - PRE-FLIGHT VERIFICATION")
    print("=" * 68)

    # 1. Check Python virtual environment
    print("[*] Checking Python environment...", end=" ", flush=True)
    try:
        import fastapi
        import uvicorn
        import pydantic
        print("OK")
    except ImportError as e:
        print("FAILED")
        print(f"[ERROR] Required Python dependency missing: {e}")
        print("Please run: .venv\\Scripts\\pip install -r requirements.txt")
        return False

    # 2. Check Database presence (strictly non-destructive)
    print("[*] Checking SQLite production database...", end=" ", flush=True)
    if not DATABASE_FILE.exists():
        print("WARNING")
        print(f"[!] Database file not found at {DATABASE_FILE}.")
        print("[*] A new database will be initialized upon backend startup.")
    else:
        size_kb = DATABASE_FILE.stat().st_size / 1024
        print(f"OK ({size_kb:.1f} KB - preserved)")

    # 3. Check Frontend dependencies
    print("[*] Checking React frontend dependencies...", end=" ", flush=True)
    node_modules = FRONTEND_DIR / "node_modules"
    if not node_modules.exists():
        print("WARNING")
        print("[!] frontend/node_modules not found. Running 'npm install'...")
        try:
            npm_cmd = "npm.cmd" if os.name == "nt" else "npm"
            subprocess.run([npm_cmd, "install"], cwd=str(FRONTEND_DIR), check=True)
            print("[+] npm install completed successfully.")
        except Exception as e:
            print(f"[ERROR] Failed to install frontend dependencies: {e}")
            return False
    else:
        print("OK")

    return True


def terminate_process(proc, name="Process"):
    """Cleanly terminate a subprocess on Windows/Linux."""
    if proc and proc.poll() is None:
        try:
            proc.terminate()
            proc.wait(timeout=2)
        except Exception:
            try:
                proc.kill()
            except Exception:
                pass
        print(f"[-] {name} stopped cleanly.")


def main():
    parser = argparse.ArgumentParser(description="Hostel Management System Launcher")
    parser.add_argument("--no-browser", action="store_true", help="Do not open default browser automatically")
    parser.add_argument("--check-only", action="store_true", help="Run preflight checks and exit")
    parser.add_argument("--timeout", type=int, default=15, help="Startup health-check timeout in seconds")
    args = parser.parse_args()

    if not check_preflight():
        sys.exit(1)

    if args.check_only:
        print("\n[SUCCESS] Preflight checks passed.")
        return

    lan_ip = get_local_lan_ip()

    # Duplicate Prevention Check
    backend_running = is_port_in_use(8000)
    frontend_running = is_port_in_use(5173)

    if backend_running:
        healthy, details = check_api_health()
        if healthy:
            print("\n[!] Hostel Management System is ALREADY RUNNING!")
            print(f"    Status:      {details.get('status', 'healthy')}")
            print("    Backend URL: http://127.0.0.1:8000")
            print("    Frontend UI: http://127.0.0.1:5173 (or http://127.0.0.1:8000)")
            print(f"    LAN URL:     http://{lan_ip}:8000")
            if not args.no_browser:
                print("\nOpening application in your default web browser...")
                webbrowser.open("http://127.0.0.1:5173" if frontend_running else "http://127.0.0.1:8000")
            if sys.stdin.isatty():
                print("Done. Press Enter to exit this launcher window.")
                try:
                    input()
                except (EOFError, KeyboardInterrupt):
                    pass
            return

    # Set local environment variables
    env = os.environ.copy()
    env["ENVIRONMENT"] = "development"
    env["COOKIE_SECURE"] = "False"
    env["DATABASE_PATH"] = str(DATABASE_FILE)

    backend_proc = None
    frontend_proc = None

    try:
        print("\n" + "=" * 68)
        print("   STARTING HOSTEL MANAGEMENT SYSTEM SERVICES")
        print("=" * 68)

        # 1. Start FastAPI Backend
        print("[*] Starting FastAPI Backend on http://0.0.0.0:8000...", flush=True)
        backend_cmd = [
            str(PYTHON_EXE),
            "-m",
            "uvicorn",
            "api.main:app",
            "--host",
            "0.0.0.0",
            "--port",
            "8000",
            "--workers",
            "1",
        ]
        backend_proc = subprocess.Popen(
            backend_cmd,
            cwd=str(BASE_DIR),
            env=env,
        )

        # Wait for Backend to be healthy
        print("[*] Waiting for backend API to initialize...", end="", flush=True)
        backend_ready = False
        max_attempts = int(args.timeout * 2)
        for _ in range(max_attempts):
            time.sleep(0.5)
            print(".", end="", flush=True)
            if backend_proc.poll() is not None:
                print(" FAILED")
                print(f"[ERROR] Backend exited prematurely with code {backend_proc.returncode}.")
                return
            healthy, _ = check_api_health()
            if healthy:
                backend_ready = True
                print(" READY!", flush=True)
                break

        if not backend_ready:
            print(" TIMEOUT")
            print(f"[ERROR] Backend failed to respond at http://127.0.0.1:8000/api/health within {args.timeout}s.")
            return

        # 2. Start React / Vite Frontend
        print("[*] Starting React 18 / Vite Frontend on http://0.0.0.0:5173...", flush=True)
        npm_cmd = "npm.cmd" if os.name == "nt" else "npm"
        frontend_cmd = [
            npm_cmd,
            "run",
            "dev",
            "--",
            "--host",
            "0.0.0.0",
            "--port",
            "5173",
        ]
        frontend_proc = subprocess.Popen(
            frontend_cmd,
            cwd=str(FRONTEND_DIR),
            env=env,
        )

        # Wait for Frontend port
        print("[*] Waiting for frontend server...", end="", flush=True)
        frontend_ready = False
        for _ in range(max_attempts):
            time.sleep(0.5)
            print(".", end="", flush=True)
            if frontend_proc.poll() is not None:
                print(" FAILED")
                print(f"[ERROR] Frontend exited prematurely with code {frontend_proc.returncode}.")
                return
            if is_port_in_use(5173):
                frontend_ready = True
                print(" READY!", flush=True)
                break

        print("\n" + "=" * 68)
        print("   APPLICATION READY FOR EVALUATION & DEMONSTRATION")
        print("=" * 68)
        print("  * Local Web App:     http://127.0.0.1:5173")
        print("  * Unified Backend:   http://127.0.0.1:8000")
        print("  * Interactive Docs:  http://127.0.0.1:8000/docs")
        print("  * Health Check:      http://127.0.0.1:8000/api/health")
        if lan_ip != "127.0.0.1":
            print(f"  * College LAN/Wi-Fi: http://{lan_ip}:8000")
            print("    (Share this LAN URL with examiners on the same Wi-Fi/Hotspot)")
        print("=" * 68, flush=True)

        if not args.no_browser:
            print("[*] Opening application in your default browser...", flush=True)
            webbrowser.open("http://127.0.0.1:5173")

        print("\n[INFO] Both services are running. Press Ctrl+C to stop all services cleanly.", flush=True)

        # Keep running until Ctrl+C or parent termination
        while True:
            time.sleep(1)
            if backend_proc.poll() is not None:
                print("\n[!] Backend process terminated unexpectedly.", flush=True)
                break
            if frontend_proc.poll() is not None:
                print("\n[!] Frontend process terminated unexpectedly.", flush=True)
                break

    except KeyboardInterrupt:
        print("\n\n[*] Shutdown signal received (Ctrl+C)...", flush=True)
    finally:
        print("[*] Shutting down services...", flush=True)
        terminate_process(frontend_proc, "React / Vite Frontend")
        terminate_process(backend_proc, "FastAPI Backend")
        print("[+] All services stopped safely. Database preserved.", flush=True)


if __name__ == "__main__":
    main()
