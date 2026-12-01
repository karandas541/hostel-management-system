import os
import shutil
from pathlib import Path

dist_dir = Path("dist/HostelERP").resolve()

# 1. Database
db_dir = dist_dir / "database"
db_dir.mkdir(parents=True, exist_ok=True)
shutil.copy2("database/hostel.db", str(db_dir / "hostel.db"))
print(f"[OK] Staged database to {db_dir / 'hostel.db'}")

# 2. Guide
shutil.copy2("INSTALL_AND_USER_GUIDE.txt", str(dist_dir / "INSTALL_AND_USER_GUIDE.txt"))
print(f"[OK] Staged INSTALL_AND_USER_GUIDE.txt")

# 3. Launcher bat
launcher_content = """@echo off
title Hostel Management System (Desktop ERP)
echo Starting Hostel Management System...
start "" "%~dp0HostelERP.exe"
exit
"""
(dist_dir / "Launch_HostelERP.bat").write_text(launcher_content, encoding="utf-8")
print(f"[OK] Staged Launch_HostelERP.bat")

# 4. Copy flet client binaries & assets to dist root for guaranteed runtime discovery
flet_dest = dist_dir / "flet"
if not flet_dest.exists() and Path(".flet_client").exists():
    shutil.copytree(".flet_client", str(flet_dest), dirs_exist_ok=True)
    print(f"[OK] Staged .flet_client to {flet_dest}")

assets_dest = dist_dir / "assets"
if not assets_dest.exists() and Path("assets").exists():
    shutil.copytree("assets", str(assets_dest), dirs_exist_ok=True)
    print(f"[OK] Staged assets to {assets_dest}")

# 4b. Stage dev credentials example schema only (keep quick-login disabled in distributed production builds by default)
dev_cred_dest = dist_dir / "dev_credentials"
dev_cred_dest.mkdir(parents=True, exist_ok=True)
if Path("dev_credentials/demo_accounts.example.json").exists():
    shutil.copy2("dev_credentials/demo_accounts.example.json", str(dev_cred_dest / "demo_accounts.example.json"))
    print(f"[OK] Staged dev_credentials example schema (production quick-login hidden by default)")

# 5. Check critical files in dist
assert (dist_dir / "HostelERP.exe").exists(), "HostelERP.exe missing!"
assert (dist_dir / "database" / "hostel.db").exists(), "hostel.db missing in dist!"
print("[OK] All required files and folders are present in dist/HostelERP.")

# 6. Zip archive
zip_output = Path("dist/HostelERP_v2.1.0_Windows_x64").resolve()
print(f"Creating zip archive {zip_output}.zip ...")
shutil.make_archive(str(zip_output), "zip", root_dir=str(dist_dir.parent), base_dir="HostelERP")

final_zip = Path(str(zip_output) + ".zip")
print(f"[OK] Final ZIP created successfully: {final_zip}")
print(f"[OK] Final ZIP size: {final_zip.stat().st_size / (1024*1024):.2f} MB")
