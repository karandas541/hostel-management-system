# Hostel Management System (Hostel ERP)

[![Python](https://img.shields.io/badge/Python-3.13-3776AB.svg?style=flat&logo=python&logoColor=white)](https://www.python.org)
[![Flet](https://img.shields.io/badge/Flet-1.0.5%20Desktop-02569B.svg?style=flat)](https://flet.dev)
[![SQLite](https://img.shields.io/badge/SQLite-WAL%20Mode%20(70%20Tables)-003B57.svg?style=flat&logo=sqlite&logoColor=white)](https://www.sqlite.org)
[![Tests](https://img.shields.io/badge/Tests-163%20Passed-brightgreen.svg?style=flat)]()

A native **single-hostel** desktop Enterprise Resource Planning (ERP) application built with **Python 3.13**, **Flet 1.0.5**, and **SQLite (WAL mode)**, packaged as a standalone Windows x64 executable (`HostelERP.exe`). The platform unifies **12 role-based dashboards**, service-layer Role-Based Access Control (RBAC), cross-department workflows, financial approval gates, automated reporting (PDF/Excel/CSV), and hot SQLite backups.

---

## Key Highlights

### 1. Twelve Interconnected Role Dashboards
1. **Owner / Director (`owner`)** — Executive analytics, P&L & budget variance, smart expense alerts, 12-department command hub, and exclusive high-value financial approval centre.
2. **Admin / Warden (`admin`)** — Daily operations control centre, 11-department oversight, attendance & leave approvals, room transfers, disciplinary fines, and document verification.
3. **Student (`student`)** — Digital Resident ID Card, QR gate pass generation, fee invoices & receipts, leave application, room change requests, complaints, and mess feedback.
4. **Accountant (`accountant`)** — Batch monthly fee generation, late fee assessment, sequential digital receipts, cash & bank reconciliation, refunds, and budget variance.
5. **Parent / Guardian (`parent`)** — Linked ward attendance monitoring, pending fees, leave consent, gate movement logs, and direct Parent–Warden chat & meetings.
6. **Security Guard (`guard`)** — QR gate pass verification, student in/out register, late curfew tracking, visitor passes, vehicle logs, and emergency incidents.
7. **Mess Manager (`mess`)** — Weekly meal planning, kitchen consumption tracking, food wastage analytics, special diets, and monthly mess expense reports.
8. **Receptionist (`receptionist`)** — Admission enquiry CRM, one-click enquiry-to-admission conversion, document uploads, visitor registration, and digital ID previews.
9. **Maintenance Supervisor (`maintenance_supervisor`)** — Work orders, technician assignment, preventive calendar, equipment warranty & SLA tracker, spare parts requests, and Owner gate above `₹2,500`.
10. **Housekeeping Manager (`housekeeping_manager`)** — Cleaning schedules, floor inspection scorecards, hygiene tracking, and linen & laundry batch register.
11. **HR Manager (`hr_manager`)** — Staff lifecycle, attendance, shifts, payroll & salary slips (confidential salary masking enforced), performance reviews, and recruitment tracking.
12. **Inventory Manager (`inventory_manager`)** — Complete stock register, GRN, damaged goods write-off, department issuance, auto reorder suggestions, valuation, and Owner gate at `>= ₹5,000`.

### 2. Enterprise Security & Database Design
- **Service-Layer RBAC (`utils/authorization.py`):** Every sensitive service function validates `actor` session tokens via `load_actor` and `require_role`, preventing UI-bypass or cross-role escalation.
- **Cryptographic Password Hashing:** `bcrypt` password hashing in `utils/security.py` (`auth_service.py`).
- **70-Table SQLite Engine (`database.py`):** WAL concurrency mode, foreign-key integrity checks, transactional multi-step workflows, and automated hot backups (`services/backup_service.py`).
- **Central Audit Trail (`services/audit_service.py`):** Records security, financial, approval, and administrative mutations without exposing credentials.

---

## Quick Start (Development & Source Mode)

### Prerequisites
- **Python 3.13+** (Windows x64)

### Launch from Source
```powershell
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

Or double-click:
```cmd
run_desktop.bat
```

### Development Quick Login Setup
The login screen (`flet_views/login_view.py`) optionally loads a single-page **Quick Login** panel for all 12 roles when running in development mode (`IS_PRODUCTION = False`):
1. Copy `dev_credentials/demo_accounts.example.json` to `dev_credentials/demo_accounts.json` (gitignored).
2. Populate your local test usernames and passwords.
3. Launch `python main.py`.
4. To disable Quick Login in production, set `ENVIRONMENT=production` or `HOSTEL_QUICK_LOGIN=false`.

---

## Standalone Windows Build (`HostelERP.exe`)

Built with PyInstaller (`hostel_erp.spec`):
- Executable: `dist/HostelERP/HostelERP.exe`
- Launcher: `dist/HostelERP/Launch_HostelERP.bat`
- Diagnostic self-check: `HostelERP.exe --verify`
- Runtime crash diagnostics: `crash_debug.log`

---

## Automated Testing

All tests execute inside an isolated temporary database sandbox via `tests/conftest.py` so live data in `database/hostel.db` is never altered:

```powershell
.\.venv\Scripts\python.exe -m pytest tests/ -q
```

Verified suites cover all 12 dashboards, cross-department workflows, financial approval gates (`> ₹2,500` maintenance, `>= ₹5,000` PO), HR salary masking, Quick Login production-mode enforcement, and end-to-end CRUD flows.

---

## Documentation Index
- [Project Structure](docs/PROJECT_STRUCTURE.md)
- [Release Notes (v2.1.0)](docs/RELEASE_NOTES.md)
- [Testing & QA Report](docs/TESTING_REPORT.md)
- [RBAC & Security Permission Matrix](docs/RBAC_PERMISSION_MATRIX.md)
- [Dashboard Connectivity](docs/DASHBOARD_CONNECTIVITY.md)
- [Database Changes & Migrations](docs/DATABASE_CHANGES.md)
- [Contributing Guidelines](CONTRIBUTING.md)
- [Changelog](CHANGELOG.md)
