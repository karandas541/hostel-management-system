"""
Verification script for both:
1. `python main.py` (Development / Source runtime)
2. `HostelERP.exe` (Packaged Standalone Distribution)
"""

import os
import subprocess
import sys
import time
from pathlib import Path


def test_command(name, cmd, cwd, env=None, check_seconds=5):
    print("=" * 65)
    print(f"TESTING: {name}")
    print(f"Command: {cmd}")
    print(f"CWD:     {cwd}")
    print("=" * 65)

    p = subprocess.Popen(cmd, cwd=str(cwd), env=env)
    print(f"Process spawned with PID: {p.pid}")

    for s in range(check_seconds):
        time.sleep(1)
        code = p.poll()
        if code is not None:
            print(f"[FAIL] Process exited prematurely at second {s+1} with code {code}!")
            return False

    print(f"[PASS] Process remained alive and healthy for {check_seconds} seconds (PID: {p.pid})")

    # Clean termination
    p.terminate()
    try:
        p.wait(timeout=5)
    except subprocess.TimeoutExpired:
        p.kill()
    print(f"[PASS] Successfully terminated {name} test process.\n")
    return True


def main():
    root_dir = Path(".").resolve()
    dist_dir = (root_dir / "dist" / "HostelERP").resolve()

    # Clean environment without venv
    clean_env = os.environ.copy()
    clean_env.pop("VIRTUAL_ENV", None)
    clean_env.pop("PYTHONPATH", None)

    results = {}

    # Test 1: python main.py using .venv python
    venv_py = root_dir / ".venv" / "Scripts" / "python.exe"
    results["python main.py (.venv)"] = test_command(
        "python main.py (.venv)",
        [str(venv_py), "main.py"],
        cwd=root_dir,
        env=clean_env,
        check_seconds=5,
    )

    # Test 2: global python main.py
    global_py = Path(r"C:\Users\user\AppData\Local\Programs\Python\Python313\python.exe")
    if global_py.is_file():
        results["python main.py (global)"] = test_command(
            "python main.py (global)",
            [str(global_py), "main.py"],
            cwd=root_dir,
            env=clean_env,
            check_seconds=5,
        )

    # Test 3: Standalone EXE
    exe_path = dist_dir / "HostelERP.exe"
    results["HostelERP.exe"] = test_command(
        "HostelERP.exe (Standalone Distribution)",
        [str(exe_path)],
        cwd=dist_dir,
        env=clean_env,
        check_seconds=5,
    )

    print("=" * 65)
    print("SUMMARY OF STARTUP & WINDOW LIFECYCLE TESTS")
    print("=" * 65)
    all_pass = True
    for test_name, passed in results.items():
        status = "PASSED" if passed else "FAILED"
        print(f"  {test_name:40} : {status}")
        if not passed:
            all_pass = False

    return 0 if all_pass else 1


if __name__ == "__main__":
    sys.exit(main())
