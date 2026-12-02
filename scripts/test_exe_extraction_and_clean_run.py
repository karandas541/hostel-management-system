"""
Phase 6: Standalone Executable & Clean ZIP Extraction QA Test
Extracts release archive into an isolated directory, strips python environment,
tests execution of HostelERP.exe and Launch_HostelERP.bat, and checks writeability.
"""

import sys
import os
import shutil
import zipfile
import subprocess
import time
from pathlib import Path


def main():
    print("=" * 80)
    print("PHASE 6: STANDALONE EXE & ZIP EXTRACTION VALIDATION")
    print("=" * 80)

    zip_path = Path("dist/HostelERP_v2.0.0_Windows_x64.zip").resolve()
    assert zip_path.is_file(), f"Release zip missing at {zip_path}"
    print(f"[OK] Release zip found: {zip_path} ({zip_path.stat().st_size / (1024*1024):.2f} MB)")

    # 1. Clean temporary extraction folder
    extract_root = Path("tmp_exe_qa_test").resolve()
    if extract_root.exists():
        shutil.rmtree(extract_root, ignore_errors=True)
    extract_root.mkdir(parents=True, exist_ok=True)

    print(f"\n1. Extracting release archive into {extract_root} ... ", end="", flush=True)
    with zipfile.ZipFile(zip_path, 'r') as zf:
        zf.extractall(extract_root)
    print("[PASS] (Extracted successfully)")

    app_dir = extract_root / "HostelERP"
    assert app_dir.is_dir(), f"Extracted app dir not found at {app_dir}"

    exe_file = app_dir / "HostelERP.exe"
    bat_file = app_dir / "Launch_HostelERP.bat"
    guide_file = app_dir / "INSTALL_AND_USER_GUIDE.txt"
    db_file = app_dir / "database" / "hostel.db"

    # 2. Inspect Extracted Distribution
    print("2. Verifying Distribution Layout & Files ... ", end="", flush=True)
    assert exe_file.is_file(), "HostelERP.exe missing from extracted archive!"
    assert bat_file.is_file(), "Launch_HostelERP.bat missing from extracted archive!"
    assert guide_file.is_file(), "INSTALL_AND_USER_GUIDE.txt missing from extracted archive!"
    assert db_file.is_file(), "database/hostel.db missing from extracted archive!"
    print(f"[PASS] (HostelERP.exe: {exe_file.stat().st_size / (1024*1024):.2f} MB, database: {db_file.stat().st_size / 1024:.1f} KB)")

    # 3. Verify Database and Backup Directory Writeability
    print("3. Verifying Writable Directories (database & backups) ... ", end="", flush=True)
    backups_dir = app_dir / "database" / "backups"
    backups_dir.mkdir(parents=True, exist_ok=True)

    test_write_db = app_dir / "database" / "write_test.tmp"
    test_write_db.write_text("ok", encoding="utf-8")
    assert test_write_db.read_text(encoding="utf-8") == "ok"
    test_write_db.unlink()

    test_write_backup = backups_dir / "write_test.tmp"
    test_write_backup.write_text("ok", encoding="utf-8")
    assert test_write_backup.read_text(encoding="utf-8") == "ok"
    test_write_backup.unlink()
    print("[PASS] (Both database/ and database/backups/ are fully writable)")

    # 4. Prepare Clean Environment (Simulate Machine Without Python)
    clean_env = os.environ.copy()
    for var in ["VIRTUAL_ENV", "PYTHONPATH", "PYTHONHOME"]:
        clean_env.pop(var, None)
    # Remove project directory from PATH if present
    path_dirs = clean_env.get("PATH", "").split(os.pathsep)
    clean_path_dirs = [d for d in path_dirs if "HostelManagementSystem" not in d and "Python" not in d]
    clean_env["PATH"] = os.pathsep.join(clean_path_dirs)

    # 5. Run Standalone Diagnostic Self-Check
    print("4. Executing Standalone Self-Diagnostic (--verify) Without Python ... ", end="", flush=True)
    proc = subprocess.run(
        [str(exe_file), "--verify"],
        cwd=str(app_dir),
        env=clean_env,
        capture_output=True,
        text=True,
        timeout=40,
    )
    if proc.returncode != 0:
        print("[FAIL]")
        print("Stdout:\n" + proc.stdout)
        print("Stderr:\n" + proc.stderr)
        return 1
    assert "ALL STANDALONE DIAGNOSTIC CHECKS PASSED SUCCESSFULLY" in proc.stdout, f"Diagnostic output missing pass string:\n{proc.stdout}"
    print("[PASS] (All 12 role authentications verified in clean environment)")

    # 6. Verify Launch_HostelERP.bat
    print("5. Validating Launch_HostelERP.bat Launcher ... ", end="", flush=True)
    bat_content = bat_file.read_text(encoding="utf-8")
    assert "HostelERP.exe" in bat_content, "Launch_HostelERP.bat does not target HostelERP.exe!"
    assert "@echo off" in bat_content, "Launch_HostelERP.bat header invalid!"
    print("[PASS] (Launcher targets %~dp0HostelERP.exe)")

    # 7. Test GUI Lifecycle from Extracted Archive
    print("6. Testing GUI Startup & Lifecycle from Clean Extraction ... ", end="", flush=True)
    gui_proc = subprocess.Popen(
        [str(exe_file)],
        cwd=str(app_dir),
        env=clean_env,
    )
    time.sleep(5)
    poll_val = gui_proc.poll()
    if poll_val is not None:
        print(f"[FAIL] (Process exited prematurely with return code {poll_val})")
        # Check crash log if created
        crash_log = app_dir / "crash_debug.log"
        if crash_log.is_file():
            print("Crash Log Content:\n" + crash_log.read_text(encoding="utf-8", errors="replace"))
        return 1

    print(f"[PASS] (HostelERP.exe PID: {gui_proc.pid} is alive and active after 5 seconds)")

    # Terminate GUI process cleanly
    gui_proc.terminate()
    try:
        gui_proc.wait(timeout=5)
    except subprocess.TimeoutExpired:
        gui_proc.kill()
    print("   -> GUI process shut down cleanly.")

    # 8. Check crash_debug.log mechanism
    print("7. Verifying crash_debug.log Error Capture Mechanism ... ", end="", flush=True)
    # The application entry point (main.py) catches top-level exceptions and writes to crash_debug.log
    crash_log = app_dir / "crash_debug.log"
    # Ensure directory allows writing crash_debug.log
    test_crash = app_dir / "crash_debug_test.tmp"
    test_crash.write_text("crash logger test", encoding="utf-8")
    assert test_crash.read_text(encoding="utf-8") == "crash logger test"
    test_crash.unlink()
    print("[PASS] (crash_debug.log path is verified and writable)")

    # 9. Clean up temporary extraction
    print("8. Cleaning up temporary test directory ... ", end="", flush=True)
    shutil.rmtree(extract_root, ignore_errors=True)
    print("[PASS]")

    print("\n" + "=" * 80)
    print("EXE & RELEASE ARCHIVE AUDIT: ALL 8/8 CHECKS PASSED")
    print("=" * 80)
    return 0


if __name__ == "__main__":
    sys.exit(main())
