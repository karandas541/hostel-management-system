# Project Structure — Hostel Management System ERP

Verified repository layout mapping application entrypoints, services, Flet UI views, analytics, tests, and packaging scripts.

---

## Root Files
- `main.py` — Primary application entrypoint (initializes database, handles `--verify` diagnostic flag, starts desktop UI).
- `app_flet.py` — Flet desktop application bootstrap and route controller (`LoginView` ↔ `DashboardView`).
- `config.py` — Central runtime constants (`ENVIRONMENT`, `IS_PRODUCTION`, `QUICK_LOGIN_ENABLED`, `DEMO_CREDENTIALS_PATH`, DB paths).
- `database.py` — SQLite connection management (`WAL` mode, busy timeout, foreign keys) and 70-table schema bootstrap/migrations.
- `hostel_erp.spec` — PyInstaller bundle specification for `HostelERP.exe`.
- `pytest.ini` — Pytest discovery and default verbose flags (`testpaths = tests`).
- `requirements.txt` — Python dependencies (`flet`, `bcrypt`, `pandas`, `numpy`, `matplotlib`, `seaborn`, `pillow`, `reportlab`, `pytest`).
- `run_desktop.bat` / `start_hostel.bat` / `start_hostel.sh` — Local launch scripts.

---

## Core Packages

### `services/` (24 Business Logic & RBAC Modules)
- `auth_service.py`, `erp_integration_service.py`, `owner_service.py`, `warden_service.py`
- `student_service.py`, `room_service.py`, `fee_service.py`, `attendance_service.py`, `leave_service.py`
- `complaint_service.py`, `feedback_service.py`, `quality_service.py`, `notification_service.py`
- `guard_service.py`, `mess_service.py`, `parent_service.py`, `receptionist_service.py`
- `maintenance_service.py`, `housekeeping_service.py`, `hr_service.py`, `inventory_service.py`
- `audit_service.py`, `backup_service.py`, `search_service.py`

### `flet_views/` (29 Native Flet Desktop Views)
- Core shell & shared: `login_view.py`, `dashboard_view.py`, `theme.py`, `notifications_view.py`, `profile_view.py`, `settings_view.py`, `reports_view.py`, `audit_view.py`, `backup_view.py`
- 12 Role Dashboards:
  - `owner_dashboard_view.py`, `warden_dashboard_view.py`, `student_dashboard_view.py`, `accountant_dashboard_view.py`
  - `parent_dashboard_view.py`, `guard_dashboard_view.py`, `mess_dashboard_view.py`, `receptionist_dashboard_view.py`
  - `maintenance_dashboard_view.py`, `housekeeping_dashboard_view.py`, `hr_dashboard_view.py`, `inventory_dashboard_view.py`
- Shared operational screens: `students_view.py`, `rooms_view.py`, `fees_view.py`, `attendance_view.py`, `complaints_view.py`, `feedback_view.py`, `mess_menu_view.py`, `quality_dashboard_view.py`

### `utils/` (10 Shared Utilities)
- `authorization.py` — Service-layer RBAC (`load_actor`, `require_role`, student scoping).
- `role_access.py` — Role sidebar navigation mappings.
- `demo_accounts.py` — Dev-only Quick Login JSON loader (`is_quick_login_enabled`).
- `security.py`, `validators.py`, `export.py`, `shortcuts.py`, `theme_manager.py`, `ui_theme.py`, `__init__.py`

### `analytics/` (5 Reporting & Chart Modules)
- `chart_generator.py`, `dashboard_analytics.py`, `excel_exporter.py`, `quality_metrics.py`, `satisfaction_analysis.py`

### `dev_credentials/`
- `demo_accounts.example.json` — Committed template schema for local Quick Login testing.
- `demo_accounts.json` — Local-only dev credential file (explicitly excluded via `.gitignore`).

### `tests/` & `scripts/`
- `tests/` — 21+ automated pytest suites (`conftest.py` isolated DB fixture, CRUD, RBAC, workflows, UI rendering, Quick Login).
- `scripts/` — Packaging helpers (`prepare_dist_and_zip.py`, `test_packaged_exe.py`), schema dumps, audit utilities, and academic diagram/report generators.
