"""
Application entry point for Hostel Management System.
Launches the full 7-role Python Desktop Application.
"""

import os
from pathlib import Path
import subprocess
import sys


def _configure_flet_view_path():
    """Ensure the environment resolves a working offline Flutter desktop client with required data structure."""
    base_dir = Path(sys.executable).resolve().parent if getattr(sys, "frozen", False) else Path(__file__).resolve().parent

    candidates = [
        base_dir / "flet",
        base_dir / "_internal" / "flet",
        base_dir / ".flet_client",
    ]
    if getattr(sys, "frozen", False):
        mei_dir = Path(getattr(sys, "_MEIPASS", base_dir)).resolve()
        candidates.extend([
            mei_dir / "flet",
            mei_dir / "_internal" / "flet",
        ])

    for candidate in candidates:
        if candidate.exists() and (candidate / "flet.exe").is_file():
            # Guarantee data/ subfolder layout required by Flutter Windows engine
            data_dir = candidate / "data"
            try:
                data_dir.mkdir(exist_ok=True)
                if not (data_dir / "app.so").exists() and (candidate / "app.so").exists():
                    import shutil
                    shutil.copy2(candidate / "app.so", data_dir / "app.so")
                if not (data_dir / "icudtl.dat").exists() and (candidate / "icudtl.dat").exists():
                    import shutil
                    shutil.copy2(candidate / "icudtl.dat", data_dir / "icudtl.dat")
                if not (data_dir / "flutter_assets").exists() and (candidate / "flutter_assets").exists():
                    import shutil
                    shutil.copytree(candidate / "flutter_assets", data_dir / "flutter_assets", dirs_exist_ok=True)
            except Exception:
                pass

            os.environ["FLET_VIEW_PATH"] = str(candidate)
            return str(candidate)

    return None


def _relaunch_with_project_environment():
    """Run with the project venv when `python main.py` uses global Python."""
    if getattr(sys, "frozen", False):
        return

    _configure_flet_view_path()

    project_root = Path(__file__).resolve().parent
    environment = project_root / ".venv"
    if sys.platform.startswith("win"):
        project_python = environment / "Scripts" / "python.exe"
    else:
        project_python = environment / "bin" / "python"

    if not project_python.is_file() or Path(sys.prefix).resolve() == environment.resolve():
        return

    result = subprocess.run(
        [str(project_python), str(Path(__file__).resolve()), *sys.argv[1:]],
        cwd=project_root,
        env=os.environ.copy(),
        check=False,
    )
    raise SystemExit(result.returncode)


def main():
    base_dir = Path(sys.executable).resolve().parent if getattr(sys, "frozen", False) else Path(__file__).resolve().parent

    try:
        _relaunch_with_project_environment()

        # Configure bundled Flet desktop client
        client_path = _configure_flet_view_path()

        # Diagnostic verification mode for standalone distribution testing
        if "--verify" in sys.argv or "--healthcheck" in sys.argv:
            print("=" * 65)
            print(">> Running Hostel Management System Diagnostic Check...")
            print("=" * 65)
            print(f"Frozen: {getattr(sys, 'frozen', False)}")
            print(f"Executable: {sys.executable}")
            print(f"Base Directory: {base_dir}")
            from config import DATABASE_PATH, BACKUP_DIR
            print(f"Database Path: {DATABASE_PATH}")
            print(f"Backup Dir: {BACKUP_DIR}")

            import sqlite3
            conn = sqlite3.connect(DATABASE_PATH)
            cursor = conn.cursor()
            cursor.execute("SELECT count(*) FROM sqlite_master WHERE type='table'")
            table_count = cursor.fetchone()[0]
            print(f"Database Table Count: {table_count}")

            from services.auth_service import login_user
            test_creds = [
                ("admin", "karan", "admin123"),
                ("student", "STU005", "student123"),
                ("owner", "owner", "owner123"),
                ("accountant", "accountant", "accountant123"),
                ("parent", "parent", "parent123"),
                ("guard", "guard", "guard123"),
                ("mess", "mess", "mess123"),
                ("receptionist", "receptionist", "receptionist123"),
                ("maintenance_supervisor", "maint_supervisor", "maint123"),
                ("housekeeping_manager", "housekeeping", "housekeeping123"),
                ("hr_manager", "hr_manager", "hr_manager123"),
                ("inventory_manager", "inventory", "inventory123"),
            ]
            all_ok = True
            admin_actor = None
            for role, user, pwd in test_creds:
                success, user_data = login_user(user, pwd)
                if success and isinstance(user_data, dict) and user_data.get("role") == role:
                    print(f"  [OK] Auth Verified: {role:24} (user: {user})")
                    if role == "admin":
                        admin_actor = user_data
                else:
                    print(f"  [FAIL] Auth Failed: {role:24} (user: {user}, err: {user_data})")
                    all_ok = False

            from services.backup_service import create_backup
            if admin_actor:
                bk_success, bk_path, bk_msg = create_backup(admin_actor, notes="Standalone diagnostic check")
                print(f"Backup Service: success={bk_success}, path={bk_path}")
            else:
                bk_success = False
                print("Backup Service: admin actor missing, skipped")

            conn.close()

            if all_ok and table_count >= 40 and bk_success:
                print("=" * 65)
                print("ALL STANDALONE DIAGNOSTIC CHECKS PASSED SUCCESSFULLY")
                print("=" * 65)
                sys.exit(0)
            else:
                print("=" * 65)
                print("DIAGNOSTIC CHECKS ENCOUNTERED FAILURES")
                print("=" * 65)
                sys.exit(1)

        import flet as ft
        from app_flet import main as flet_main

        print("=" * 65)
        print(">> Starting Hostel Management System (12-Role Desktop ERP)...")
        print("=" * 65)

        assets_path = str(base_dir / "assets") if (base_dir / "assets").exists() else "assets"

        ft.run(
            flet_main,
            view=ft.AppView.FLET_APP,
            assets_dir=assets_path,
        )
    except Exception as e:
        crash_log = base_dir / "crash_debug.log"
        try:
            with open(crash_log, "w", encoding="utf-8") as f:
                import traceback
                traceback.print_exc(file=f)
        except Exception:
            pass
        print(f"[CRITICAL STARTUP ERROR] {e}")
        import traceback
        traceback.print_exc()
        raise


if __name__ == "__main__":
    main()
