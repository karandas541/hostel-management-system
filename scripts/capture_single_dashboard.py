"""Capture Desktop GUI Screenshot for a specific role in Flet."""

import os
import sys
import time
import subprocess
from pathlib import Path

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

# Ensure FLET_VIEW_PATH points to workspace client
flet_client_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".flet_client"))
os.environ["FLET_VIEW_PATH"] = flet_client_path

import flet as ft
from services.auth_service import login_user
from flet_views.dashboard_view import DashboardView
from flet_views.theme import build_theme, get_colors

SCREENSHOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "screenshots"))
ARTIFACT_DIR = r"C:\Users\user\.gemini\antigravity\brain\3c2fa08d-5a8b-43c5-852e-13d6f987e812\screenshots"
os.makedirs(SCREENSHOT_DIR, exist_ok=True)
os.makedirs(ARTIFACT_DIR, exist_ok=True)

role_accounts = {
    "admin": ("karan", "admin123"),
    "student": ("STU005", "student123"),
    "owner": ("owner", "owner123"),
    "accountant": ("accountant", "accountant123"),
    "parent": ("parent", "parent123"),
    "guard": ("guard", "guard123"),
    "mess": ("mess", "mess123"),
    "receptionist": ("receptionist", "receptionist123"),
    "maintenance_supervisor": ("maint_supervisor", "maint123"),
    "housekeeping_manager": ("housekeeping", "housekeeping123"),
    "hr_manager": ("hr_manager", "hr_manager123"),
    "inventory_manager": ("inventory", "inventory123"),
}

target_role = sys.argv[1] if len(sys.argv) > 1 else "admin"
uname, pw = role_accounts.get(target_role, ("karan", "admin123"))

def capture_screen_powershell(output_path):
    output_path = output_path.replace("\\", "/")
    ps_cmd = f"Add-Type -AssemblyName System.Drawing; Add-Type -AssemblyName System.Windows.Forms; $bounds = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds; $bmp = New-Object System.Drawing.Bitmap($bounds.Width, $bounds.Height); $g = [System.Drawing.Graphics]::FromImage($bmp); $p = New-Object System.Drawing.Point(0,0); $g.CopyFromScreen($p, $p, $bmp.Size); $bmp.Save('{output_path}'); $g.Dispose(); $bmp.Dispose(); Write-Host 'Captured {output_path}'"
    res = subprocess.run(["powershell", "-ExecutionPolicy", "Bypass", "-Command", ps_cmd], capture_output=True, text=True)
    print("PS Output:", res.stdout.strip())
    if res.stderr:
        print("PS Error:", res.stderr.strip())

def main(page: ft.Page):
    print("Inside main(page)...", flush=True)
    ok, user = login_user(uname, pw)
    if not ok:
        print(f"Failed to authenticate {uname}")
        page.window.close()
        return

    page.title = f"Hostel ERP - {target_role.replace('_', ' ').title()} Dashboard"
    page.window.width = 1280
    page.window.height = 720
    page.theme_mode = ft.ThemeMode.LIGHT
    page.theme = build_theme(is_dark=False)
    page.bgcolor = get_colors(False)["page"]
    page.padding = 0

    dash = DashboardView(page, user, on_logout=lambda: None)
    page.controls.append(dash)
    page.update()

    # Allow Flutter window to render controls
    time.sleep(2.0)

    # Capture screenshot
    out_file = os.path.join(SCREENSHOT_DIR, f"{target_role}_dashboard.png")
    art_file = os.path.join(ARTIFACT_DIR, f"{target_role}_dashboard.png")
    try:
        capture_screen_powershell(out_file)
        # Also copy to artifact dir
        if os.path.exists(out_file):
            import shutil
            shutil.copy2(out_file, art_file)
            print(f"[SUCCESS] Captured screenshot for {target_role}: {out_file}")
    except Exception as e:
        print(f"[ERROR] Failed to capture {target_role}: {e}")
    finally:
        page.window.close()

if __name__ == "__main__":
    print(f">> Starting Flet capture for {target_role}...", flush=True)
    try:
        ft.run(main, view=ft.AppView.FLET_APP)
    except Exception as e:
        import traceback
        traceback.print_exc()
    print(">> Done ft.run.", flush=True)
