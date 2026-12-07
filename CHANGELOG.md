# Changelog

All notable project milestones for **Hostel Management System (Hostel ERP)** are documented here.

---

## [v2.1.1-dev] — December 2026
### Added
- **Development Quick Login Panel (`flet_views/login_view.py`, `utils/demo_accounts.py`):** Single-page left-side icon grid displaying all 12 ERP role accounts (`owner`, `admin`, `student`, `accountant`, `parent`, `guard`, `mess`, `receptionist`, `maintenance_supervisor`, `housekeeping_manager`, `hr_manager`, `inventory_manager`), wired through full `auth_service` authentication and automatically hidden when `ENVIRONMENT=production` or `IS_PRODUCTION=True`.
- **External Credential Template (`dev_credentials/demo_accounts.example.json`):** JSON schema for local demo credentials while keeping `dev_credentials/demo_accounts.json` strictly gitignored.
- **Regression Coverage:** Added `tests/test_quick_login_12_roles.py` and `tests/test_demo_accounts_loader.py`.

### Changed
- **Owner & Warden Dashboards:** Removed cluttered alert/priority cards and redundant workflow banners in `flet_views/owner_dashboard_view.py` and `flet_views/warden_dashboard_view.py` to streamline overview density.
- **Documentation:** Updated `README.md`, `INSTALL_AND_USER_GUIDE.txt`, `docs/TESTING_REPORT.md`, and `docs/RBAC_PERMISSION_MATRIX.md` to reflect the native Flet 1.0.5 Desktop ERP and updated test suite counts.

---

## [v2.1.0] — Master ERP Completion
### Added
- Completed feature expansion across all **12 role dashboards** without altering single-hostel architecture.
- Multi-sheet Role-Scoped Excel exporter (`analytics/excel_exporter.py`) with RBAC sheet filtering.
- Centralized cross-department workflows in `services/erp_integration_service.py` covering admissions, leave & QR gate passes, maintenance (`> ₹2,500` Owner gate), purchase orders (`>= ₹5,000` Owner gate), HR payroll masking, housekeeping inspection scorecards, and stock GRN/valuation.

### Packaging & QA
- Packaged Windows x64 distribution (`dist/HostelERP/HostelERP.exe`, `dist/HostelERP_v2.1.0_Windows_x64.zip`).
- Verified SQLite integrity (`PRAGMA integrity_check = ok`, `PRAGMA foreign_key_check = []`) across 70 tables.

---

## [v2.0.0] — Phase 6–11 Standalone Desktop Release
### Added
- Migrated full operations into a unified Python 3.13 + Flet Desktop + SQLite application with 12 role dashboards.
- Added automated hot database backups (`services/backup_service.py`), audit logging (`services/audit_service.py`), and global search (`services/search_service.py`).
- Packaged initial standalone distribution (`HostelERP_v2.0.0_Windows_x64.zip`) and academic submission reports/presentations.
