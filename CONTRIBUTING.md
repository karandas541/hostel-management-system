# Contributing Guidelines — Hostel Management System ERP

Please adhere to the following architectural, security, and verification standards when modifying this codebase.

---

## 1. Architecture Invariants
- **Native Desktop Stack:** Maintain **Python 3.13 + Flet 1.0.5 + SQLite** (`main.py`, `app_flet.py`, `database.py`). Do not introduce external web servers or SPA frameworks.
- **Single-Hostel Scope:** This is strictly a single-hostel ERP application. Never add multi-hostel switching, tenant columns, or cross-hostel routing.
- **Service-Layer Reuse:** Put database queries, workflows, and business validations inside `services/*.py` rather than duplicating logic inside `flet_views/*.py`.

---

## 2. Security & RBAC Rules
- **Enforce RBAC in Services:** Always validate the active `actor` with `load_actor(actor)` and `require_role(...)` from `utils/authorization.py` inside service functions—never rely solely on hiding buttons in Flet views.
- **Financial Approval Gates:**
  - Maintenance work orders exceeding `₹2,500` must route through Owner approval (`Pending Approval`) before posting expenses.
  - Purchase Orders (`>= ₹5,000`) require Owner approval before issuance.
- **Payroll & Credentials:**
  - Mask confidential HR salary figures when queried by non-authorized roles such as `admin`.
  - Never hardcode demo/real passwords in Python source files (`tests/test_quick_login_12_roles.py` checks `login_view.py`, `utils/demo_accounts.py`, and `config.py`).

---

## 3. Database Safety & Testing Workflow
- **Backward-Compatible Migrations:** Never drop populated tables or break foreign keys (`PRAGMA foreign_key_check` must remain empty).
- **Isolated Test Harness:** Run tests using pytest so `tests/conftest.py` isolates all mutations in a temporary database:
  ```powershell
  .\.venv\Scripts\python.exe -m pytest tests/ -q
  ```
- **Verify Standalone Build:** After passing pytest, package with `hostel_erp.spec` and run `HostelERP.exe --verify` / `scripts/test_packaged_exe.py`.
