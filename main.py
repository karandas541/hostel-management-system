"""Application entry point; prefer this project's isolated environment."""

from pathlib import Path
import subprocess
import sys


def _relaunch_with_project_environment():
    """Run with the project venv when `python main.py` uses global Python."""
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
        check=False,
    )
    raise SystemExit(result.returncode)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
            sys.stderr.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass

    _relaunch_with_project_environment()

    import socket
    import flet as ft
    from app_flet import main as flet_main

    # Run as a professional web application in browser by default, or desktop window with --desktop flag
    is_desktop = "--desktop" in sys.argv
    view_mode = ft.AppView.FLET_APP if is_desktop else ft.AppView.WEB_BROWSER

    def _find_available_port(start_port: int = 8550, max_attempts: int = 10) -> int:
        for p in range(start_port, start_port + max_attempts):
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                try:
                    s.bind(("127.0.0.1", p))
                    return p
                except OSError:
                    continue
        return start_port

    port = _find_available_port(8550) if not is_desktop else 8550

    if is_desktop:
        print("=" * 65)
        print(">> Starting Hostel Management System (Desktop Window Mode)...")
        print("=" * 65)
        ft.run(
            flet_main,
            view=ft.AppView.FLET_APP,
            assets_dir="assets",
        )
    else:
        port = _find_available_port(8550)
        print("=" * 65)
        print(">> Starting Hostel Management System (Enterprise Web Application)")
        print(f">> Local Web URL: http://localhost:{port}")
        print(">> Tip: To launch as desktop window instead, use: python main.py --desktop")
        print("=" * 65)
        ft.run(
            flet_main,
            view=ft.AppView.WEB_BROWSER,
            host="127.0.0.1",
            port=port,
            assets_dir="assets",
        )


if __name__ == "__main__":
    main()
