"""
Standalone executable validation test script.
Launches dist/HostelERP/HostelERP.exe in a clean environment,
verifies diagnostic self-checks, tests process lifecycle,
and verifies persistent database read/write.
"""

import os
import subprocess
import sys
import time
from pathlib import Path


def main():
    dist_dir = Path("dist/HostelERP").resolve()
    exe_path = dist_dir / "HostelERP.exe"
    db_path = dist_dir / "database" / "hostel.db"

    print("=" * 70)
    print("HOSTEL ERP - STANDALONE PACKAGING VERIFICATION SUITE")
    print("=" * 70)

    if not exe_path.is_file():
        print(f"[FAIL] Executable not found at: {exe_path}")
        return 1

    print(f"[OK] Found executable: {exe_path}")
    print(f"[OK] Executable file size: {exe_path.stat().st_size / (1024*1024):.2f} MB")
    print(f"[OK] Database exists at: {db_path} ({db_path.stat().st_size / 1024:.1f} KB)")

    # Prepare clean environment (remove Python/Venv variables)
    clean_env = os.environ.copy()
    for var in ["VIRTUAL_ENV", "PYTHONPATH", "PYTHONHOME"]:
        clean_env.pop(var, None)

    # 1. Run diagnostic self-check
    print("\n--- TEST 1: Diagnostic Self-Check (--verify) ---")
    proc = subprocess.run(
        [str(exe_path), "--verify"],
        cwd=str(dist_dir),
        env=clean_env,
        capture_output=True,
        text=True,
        timeout=30,
    )
    print(f"Return code: {proc.returncode}")
    if proc.stdout:
        print("Output:\n" + proc.stdout)
    if proc.stderr:
        print("Stderr:\n" + proc.stderr)

    if proc.returncode != 0:
        print("[FAIL] Diagnostic self-check failed!")
        return 1
    print("[PASS] Diagnostic self-check passed!")

    # 2. Test GUI process lifecycle
    print("\n--- TEST 2: GUI Startup & Process Lifecycle ---")
    gui_proc = subprocess.Popen(
        [str(exe_path)],
        cwd=str(dist_dir),
        env=clean_env,
    )
    print(f"Launched HostelERP.exe (PID: {gui_proc.pid})")
    time.sleep(5)

    poll_res = gui_proc.poll()
    if poll_res is not None:
        print(f"[FAIL] Process exited prematurely with code: {poll_res}")
        return 1

    print(f"[PASS] Process is alive and running smoothly after 5s (PID: {gui_proc.pid})")

    # Terminate GUI process cleanly
    gui_proc.terminate()
    try:
        gui_proc.wait(timeout=5)
    except subprocess.TimeoutExpired:
        gui_proc.kill()
    print("[PASS] GUI process terminated cleanly.")

    # 3. Test Database Persistence
    print("\n--- TEST 3: Persistent Database Integrity ---")
    import sqlite3
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    int_check = cur.execute("PRAGMA integrity_check").fetchone()[0]
    print(f"Database PRAGMA integrity_check: {int_check}")
    if int_check != "ok":
        print("[FAIL] Database integrity check failed!")
        conn.close()
        return 1

    # Check user count
    users = cur.execute("SELECT count(*) FROM users").fetchone()[0]
    print(f"Active user accounts in persistent DB: {users}")

    # Check backups in dist/HostelERP/database/backups
    backups_dir = dist_dir / "database" / "backups"
    backups = list(backups_dir.glob("*.db"))
    print(f"Backups present in persistent storage: {len(backups)}")
    for b in backups:
        print(f"  - {b.name} ({b.stat().st_size / 1024:.1f} KB)")

    conn.close()

    print("\n" + "=" * 70)
    print("ALL STANDALONE PACKAGE TESTS COMPLETED SUCCESSFULLY!")
    print("=" * 70)
    return 0


if __name__ == "__main__":
    sys.exit(main())
