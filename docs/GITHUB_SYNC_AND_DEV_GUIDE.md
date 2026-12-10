# GitHub Repository Sync & Local Dev Credential Guide

This guide documents how local development credentials, SQLite runtime files, and standalone EXE builds remain cleanly separated from version control.

---

## 1. Local Quick Login Setup
Quick Login cards on the desktop login screen are intended **strictly for local development and demonstration** (`IS_PRODUCTION = False`).

1. Copy the template file:
   ```powershell
   Copy-Item dev_credentials\demo_accounts.example.json dev_credentials\demo_accounts.json
   ```
2. Update `username` and `password` values locally in `dev_credentials/demo_accounts.json`.
3. Never commit `dev_credentials/demo_accounts.json` — it is explicitly excluded in `.gitignore`.

### Disabling Quick Login
Quick Login automatically turns off whenever any of these conditions hold (`utils/demo_accounts.py`):
- `ENVIRONMENT=production`
- `config.IS_PRODUCTION == True`
- `HOSTEL_QUICK_LOGIN=false` (or `0` / `no`)
- `dev_credentials/demo_accounts.json` does not exist

---

## 2. Ignored Artifacts Policy (`.gitignore`)
To protect user privacy and stay well below GitHub's 100 MB file limit, the following paths stay local-only:
- `dev_credentials/demo_accounts.json` — Local dev test passwords.
- `database/*.db`, `database/backups/`, `*.db` — Live SQLite databases and backup snapshots.
- `dist/`, `build/` — PyInstaller output binaries and release `.zip` archives.
- `backups_source/`, `backup_web_migration/`, `tmp_exe_qa_test/` — Full-tree source archives and temporary extraction QA directories.
- `.flet_client/`, `flet/` — Local Flet desktop client cache.

---

## 3. Pre-Push Checklist
Before pushing changes to `origin/main`:
1. Confirm `git status` shows no `.db`, `.zip`, or `demo_accounts.json` files staged.
2. Run the full test suite inside the isolated fixture:
   ```powershell
   .\.venv\Scripts\python.exe -m pytest tests/ -q
   ```
3. Confirm `0` failed and `0` skipped tests.
