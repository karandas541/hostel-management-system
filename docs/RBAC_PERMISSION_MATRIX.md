# Role-Based Access Control (RBAC) & Security Permission Matrix

Authorization is enforced at the **service layer** (`utils/authorization.py`: `load_actor`, `require_role`, `resolve_student`, `resolve_student_target`) in addition to sidebar menu filtering (`utils/role_access.py`). Forged or expired session tokens raise `AuthorizationError`.

---

## 1. 12-Role Capability & Service Access Matrix

| Role | `role` Key | Full Finance & P&L / Refunds | Maintenance `> ₹2,500` & PO `>= ₹5,000` Approvals | HR Payroll & Salary Slips | Operations (Leaves / Rooms / Violations / Directives) | Dept-Specific Modules |
|------|-----------|-----------------------------|--------------------------------------------------|---------------------------|--------------------------------------------------------|-----------------------|
| **Owner / Director** | `owner` | Full Read & Write | **Approve / Reject (Exclusive)** | Full Read & Write | Full Read & Write | All 12 Dashboards |
| **Admin / Warden** | `admin` | Read-only Fee Dues; **No P&L / Recon / Refunds** | Blocked (cannot approve/bypass) | Blocked from Payroll & Slips; `salary_amount = 0.0` masked | **Approve/Reject Student Leaves, Room Changes, Discipline Violations, Directives** | Operational Oversight |
| **Accountant** | `accountant` | Fees, Payments, Late Fees, Recon, Refunds (create), Budget vs Actual | Blocked from Owner Approval | Blocked from HR Slips/Reviews | Student Fee Lookup | Accounting & Cashflow |
| **HR Manager** | `hr_manager` | Blocked from Student Fee Ledger | Blocked | **Full Staff Lifecycle, Payroll, Payslips, Reviews, Hiring** | Staff Attendance & Staff Leave Review | HR Control Desk |
| **Student** | `student` | Own Fee History & Receipts only | Blocked | Blocked | Own Profile, Leave App, QR Gate Pass, Room Change Request, Complaints, Lost/Found | Student Portal |
| **Parent** | `parent` | Linked Student Fee Statements only | Blocked | Blocked | Linked Student Attendance/Leaves/Consent, Warden Messages & Meetings | Parent Safety Portal |
| **Security Guard** | `guard` | Blocked | Blocked | Blocked | QR Gate Pass Verification (`verify_qr_gate_pass`), Gate In/Out, Visitors, Vehicles, Late Entries, Incidents | Security Checkpost |
| **Mess Manager** | `mess` | Mess Expense Summary only | Blocked | Blocked | Weekly Menu, Pantry Consumption (`record_kitchen_stock_consumption`), Wastage, Special Diets | Dining & Kitchen |
| **Receptionist** | `receptionist` | Blocked | Blocked | Blocked | Enquiries, Conversion (`convert_enquiry_to_admission`), Appointments, Parcels, Student Docs, Digital IDs | Front Desk |
| **Maintenance Supervisor** | `maintenance_supervisor` | Blocked | Blocked (`> ₹2,500` auto-routes to `Pending Approval`) | Blocked | Work Orders, Technicians, Preventive Calendar, Spare Parts (`request_spare_parts`) | Facility Maintenance |
| **Housekeeping Manager** | `housekeeping_manager` | Blocked | Blocked | Blocked | Cleaning Roster, Checklists, Laundry (`record_laundry_batch`), Floor Scorecards | Housekeeping |
| **Inventory Manager** | `inventory_manager` | Blocked | Blocked (`>= ₹5,000` PO cannot be issued without Owner) | Blocked | Stock Register, Dept Issues, POs, Vendors, GRN, Damaged Stock, Reorders, Valuation | Central Store |

---

## 2. Hardened Service-Layer Security Controls

- **Owner Approval Gate Enforcement:**
  - `services/erp_integration_service.py` (`process_approval`): `purchase_order`, `facility_maintenance`, `fee_refund`, and `salary_adjustment` enforce `require_role(actor, "owner")`. Only `student_leave`, `staff_leave`, and `room_change` permit `("owner", "admin")`.
  - `services/maintenance_service.py` (`update_work_order_status`) & `workflow_on_maintenance_resolved`: Non-Owner completions exceeding `₹2,500` automatically pause in `Pending Approval` without posting to `hostel_expenses`.
  - `services/inventory_service.py` (`update_po_status`): POs `>= ₹5,000` in `Draft`/`Pending Approval` reject non-Owner issuance (`Approved`/`Issued`/`Ordered`/`Completed`).
- **Confidential Payroll & Salary Masking:**
  - `services/hr_service.py`: `get_department_payroll_summary`, `generate_salary_slip`, `record_staff_performance_review`, `get_staff_performance_reviews`, `create_job_opening`, `get_job_recruitment_pipeline`, `register_staff_employee`, `deactivate_staff_employee` require `("hr_manager", "owner")`.
  - `get_hr_stats` returns `total_payroll = None` and `get_staff_directory` zeroes `salary_amount` (`0.0`) when queried by `admin`.
- **Excel Export RBAC (`analytics/excel_exporter.py`):**
  - `Operating Expenses` sheet is written only for `("owner", "accountant")`. `Staff & HR` masks salaries for `admin`.
- **Leave & Global Search Session Validation:**
  - `services/leave_service.py` enforces role scoping on `get_all_leaves`, `update_leave_status`, `delete_leave`, and `get_leave_statistics`.
  - `services/search_service.py` validates `actor` via `load_actor(actor)` before executing queries.
- **Quick Login Production Safeguard (`utils/demo_accounts.py`, `flet_views/login_view.py`):**
  - `is_quick_login_enabled()` returns `False` whenever `ENVIRONMENT=production`, `config.IS_PRODUCTION` is `True`, `HOSTEL_QUICK_LOGIN` is disabled, or `dev_credentials/demo_accounts.json` is absent.
  - Clicking a Quick Login card fills username/password and runs full `auth_service.authenticate_user()` + `bcrypt` verification without bypassing RBAC or session tokens.
