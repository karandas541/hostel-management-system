# Hostel Management ERP — Complete System & Feature Gap Audit

**Audit Date:** 2026-12-10  
**Scope:** Native Python 3.13.1 + Flet 1.0.5 + SQLite 3 (WAL Mode, 70 Tables) Desktop ERP across all 12 Role Dashboards  
**Baseline Verification:** 151/151 pytest cases passing (`79.53s`), `PRAGMA integrity_check = ok`, `PRAGMA foreign_key_check = 0 violations`, Verified backup created at `database/backups/hostel_pre_master_audit_20261210_133730.db`.

---

## 1. Existing Account & Login Audit (Including Previously Reported Problem Accounts)

All 12 dashboard accounts were tested via `services.auth_service.login_user`, `utils.role_access.get_menu_for_role`, and full route instantiation in `flet_views.dashboard_view.DashboardView`:

| Role | Test Username | Login | Routes | Rendering Status | Previously Buggy? |
| :--- | :--- | :---: | :---: | :--- | :--- |
| `owner` | `owner` | PASS | 26 | All 26 routes OK | No |
| `admin` (Warden) | `karan` | PASS | 24 | All 24 routes OK | No |
| `student` | `STU005` | PASS | 9 | All 9 routes OK | No |
| `accountant` | `accountant` | PASS | 6 | All 6 routes OK | No |
| `parent` | `parent` | PASS | 6 | All 6 routes OK | No |
| `guard` | `guard` | PASS | 6 | All 6 routes OK | No |
| `mess` | `mess` | PASS | 8 | All 8 routes OK | No |
| `receptionist` | `receptionist` | PASS | 8 | All 8 routes OK | Yes (verified working now) |
| `maintenance_supervisor` | `maint_supervisor` | PASS | 8 | All 8 routes OK | Yes (verified working now) |
| `housekeeping_manager` | `housekeeping` | PASS | 7 | All 7 routes OK | No |
| `hr_manager` | `hr_manager` | PASS | 7 | All 7 routes OK | Yes (verified working now) |
| `inventory_manager` | `inventory` | PASS | 8 | All 8 routes OK | Yes (verified working now) |

---

## 2. Database & Architecture Audit Summary

- **Total Tables:** 70 SQLite tables (`PRAGMA integrity_check = ok`, 0 FK violations).
- **Empty / Under-utilized Existing Tables Found:**
  - `fee_refunds` (0 rows) — service exists (`request_fee_refund`, `get_fee_refund_requests`), missing UI & Owner approval wiring.
  - `inventory_transactions` (0 rows) — needs Stock In/Out & Department Stock Issue UI integration.
  - `inventory_damaged_goods` (0 rows) — service exists (`record_damaged_goods`, `get_damaged_goods_register`), missing UI tab.
  - `student_documents` (0 rows) — service exists (`upload_student_document`, `get_student_documents`), missing UI in Receptionist & Student.
  - `complaint_updates` (0 rows) — exists in schema, needs active logging on status transitions.
- **Unwired Service Functions Discovered:** 79 backend functions exist across `services/*.py` without corresponding UI controls in `flet_views/*.py`.
- **RBAC Security Findings:**
  - `erp_integration_service.process_approval` currently accepts `"admin"` for ALL approval types instead of restricting `"purchase_order"`, `"facility_maintenance"`, and `"fee_refund"` approvals strictly to `"owner"`.
  - `erp_integration_service.process_approval` (`student_leave` notification lookup) queries `users WHERE student_id = ?` using integer `student_leaves.student_id` instead of joining `students.student_id` string code (`STU005`).
  - `hr_service.py`, `receptionist_service.py`, `housekeeping_service.py` (`5/9`), `maintenance_service.py` (`8/11`), `inventory_service.py` (`10/17`), `leave_service.py` (`0/5`), `search_service.py` (`0/1`) have functions without explicit `require_role` checks (UI-only hiding on those endpoints).

---

## 3. Dashboard-by-Dashboard Feature Classification Matrix

Classification legend:
- **ALREADY IMPLEMENTED**: Working end-to-end (UI + Service + DB).
- **PARTIALLY IMPLEMENTED**: Backend or table exists, but UI missing/incomplete, or approval/workflow incomplete.
- **MISSING**: Neither backend nor UI complete for this requirement.
- **BROKEN**: Implemented with logic/RBAC/query bug.

### Dashboard 1: Owner / Director (`owner_dashboard_view.py`, `owner_service.py`)
| Feature Module | Status | Notes / Gap |
| :--- | :---: | :--- |
| Executive Overview (students, rooms, beds, occupancy, P&L) | ALREADY IMPLEMENTED | Live telemetry verified (`₹602.8k` rev, `₹187.9k` exp, `₹414.9k` profit). |
| Revenue Analytics, Forecast, Monthly P&L, Smart Alerts, Dept Ranking | PARTIALLY IMPLEMENTED | 4 analytics functions (`get_financial_forecasting`, `get_monthly_profit_and_loss`, `get_smart_unusual_expense_alerts`, `get_department_performance_ranking`) exist in `owner_service.py` but are NOT surfaced in `owner_dashboard_view.py`! |
| Financial Management (expenses, modes, receipts) | PARTIALLY IMPLEMENTED | Missing Budget vs Actual, Refund Approvals UI & Bank Reconciliation view inside Owner Financials. |
| Student / Room / Complaint / Attendance / Mess / Security / Housekeeping / HR / Inventory / Reception Overviews | ALREADY IMPLEMENTED | Accessible via 12-Department Hub + dedicated sidebar routes (`Accountant Desk`, `Mess & Dining`, `Reception Desk`, etc.). |
| Approval Center (PO > ₹5,000, Maint > ₹2,500, Leaves, Refunds, Room Transfers) | PARTIALLY IMPLEMENTED | PO, Maint, Leaves implemented; missing Refund approvals & Room Transfer approvals inside Approval Center, and `process_approval` allowed `admin` on financial items (RBAC fix needed). |
| System Administration (User Mgmt, RBAC, Backup, Integrity, Audit Logs) | ALREADY IMPLEMENTED | All operational via dedicated views. |
| Reports & Exports (CSV, PDF, Excel) | PARTIALLY IMPLEMENTED | CSV + 1 summary PDF exist; Excel (`.xlsx`) export & Inventory/Mess/HR/Maint/Security reports missing in `reports_view.py`. |

### Dashboard 2: Admin / Warden (`warden_dashboard_view.py`, `warden_service.py`, `dashboard_view.py`)
| Feature Module | Status | Notes / Gap |
| :--- | :---: | :--- |
| Daily Operations Overview, 11-Dept Hub, Checklist, Dept Tasks | ALREADY IMPLEMENTED | Live Warden Central Control Centre active. |
| Student / Room / Attendance / Leave / Complaints / Visitor / Fee Monitoring | ALREADY IMPLEMENTED | Connected via sidebar & Workflow Centre tabs. |
| Discipline Management (Rule violations & fines) | PARTIALLY IMPLEMENTED | `get_hostel_violations`, `record_hostel_violation`, `resolve_hostel_violation` exist in `erp_integration_service.py` with `hostel_violations` table (4 rows), but NO dedicated Discipline UI tab in Warden view! |
| Room Transfer Approvals & Document Verification | PARTIALLY IMPLEMENTED | `room_change_requests` and `student_documents` tables exist, need Warden review UI. |
| Departmental Overviews (Mess, Maint, Housekeeping, HR Masked) | ALREADY IMPLEMENTED | HR salary masking for `admin` active. |

### Dashboard 3: Student (`student_dashboard_view.py`, `student_service.py`)
| Feature Module | Status | Notes / Gap |
| :--- | :---: | :--- |
| Overview, My Profile, Room Details, Attendance, Fees, Complaints, Mess, Notices, Feedback | ALREADY IMPLEMENTED | 7 tabs + Feedback & Settings sidebar routes working. |
| Digital ID Card + QR Gate Pass | PARTIALLY IMPLEMENTED | `generate_student_qr_gate_pass`, `get_student_active_gate_pass`, `generate_digital_id_card` exist in services, NOT rendered in `student_dashboard_view.py`! |
| Leave Application Management (Apply & track own leaves) | PARTIALLY IMPLEMENTED | Students have to navigate away or lack direct tab inside `StudentDashboardSubView`; `leave_service` lacks RBAC scoping. |
| Room Change Requests, Lost & Found, Hostel Event Calendar, Documents | PARTIALLY IMPLEMENTED | Service methods (`request_room_change`, `get_student_room_change_requests`, `report_lost_item`, `get_lost_and_found_items`, `get_hostel_events`, `get_student_documents`) exist in `student_service.py` / `receptionist_service.py` but are NOT wired in `student_dashboard_view.py`! |
| Receipt PDF/Print Export (`_download_receipt`) | ALREADY IMPLEMENTED | Download dialog/export exists; add direct PDF/text voucher save. |

### Dashboard 4: Accountant / Finance (`accountant_dashboard_view.py`, `fee_service.py`)
| Feature Module | Status | Notes / Gap |
| :--- | :---: | :--- |
| Finance Overview, Fee Collection, Defaulters, Receipts, CSV Export, Bulk Reminders | ALREADY IMPLEMENTED | Core cashier desk & 3 tabs working. |
| Automatic Monthly Batch Fee Generation & Late Fee Calculation | PARTIALLY IMPLEMENTED | `generate_monthly_fees_batch` and `calculate_late_fees` exist in `fee_service.py` (unwired in UI!). |
| Cash & Bank Reconciliation, Refund Management, Budget vs Actual | PARTIALLY IMPLEMENTED | `reconcile_bank_and_cash`, `get_bank_reconciliation_history`, `request_fee_refund`, `get_fee_refund_requests`, `get_budget_vs_actual_analysis` exist in `fee_service.py` (unwired in UI!). |
| Operating Expense Recording, Vendor Payments & Compliance/Tax Summary | MISSING / PARTIAL | Expense ledger (`add_hostel_expense`, `get_hostel_expenses`) locked only to `owner`/`admin`; Accountant should view/record verified vendor/operational disbursements and tax summary with audit logging. |

### Dashboard 5: Parent / Guardian (`parent_dashboard_view.py`, `parent_service.py`)
| Feature Module | Status | Notes / Gap |
| :--- | :---: | :--- |
| Overview, Child Movement/Gatepass, Attendance & Mess, Fee Receipts, Alerts, Leave Consent | ALREADY IMPLEMENTED | 5 tabs active & scoped strictly to linked ward. |
| Parent-Warden Messaging & Meeting Scheduling | PARTIALLY IMPLEMENTED | `send_parent_warden_message`, `get_parent_warden_messages`, `schedule_parent_meeting`, `get_parent_meetings` exist in `parent_service.py` — unwired in `parent_dashboard_view.py` Helpline tab! |
| Student Profile Summary, Documents & Printable Receipt Download | PARTIALLY IMPLEMENTED | Add linked student profile card + verified documents summary + receipt export. |

### Dashboard 6: Security Guard (`guard_dashboard_view.py`, `guard_service.py`)
| Feature Module | Status | Notes / Gap |
| :--- | :---: | :--- |
| Overview, Outside Watchlist, Gate Movements, Visitor Entry/Exit, Incidents, Shift Handover, Quick Parcels | ALREADY IMPLEMENTED | 5 tabs working. |
| QR Gate Pass Verification Scanner | PARTIALLY IMPLEMENTED | `verify_qr_gate_pass` exists in `guard_service.py`, unwired in `guard_dashboard_view.py`! |
| Vehicle Entry / Exit Register & Security Reports | PARTIALLY IMPLEMENTED | `record_vehicle_entry`, `record_vehicle_exit`, `get_vehicle_entries`, `record_student_late_entry` exist in `guard_service.py`, unwired in `guard_dashboard_view.py`! |

### Dashboard 7: Mess Manager (`mess_dashboard_view.py`, `mess_service.py`)
| Feature Module | Status | Notes / Gap |
| :--- | :---: | :--- |
| Overview, 7-Day Menu Planner, Grocery Pantry Stock, Meal Headcount & Special Diets, Dining Reviews, Kitchen Shifts | ALREADY IMPLEMENTED | 6 tabs working cleanly. |
| Food Wastage Tracking, Kitchen Consumption, Monthly Mess Expense Report & Stock Request to Inventory | PARTIALLY IMPLEMENTED | `record_food_wastage`, `get_food_wastage_report`, `record_kitchen_stock_consumption`, `get_monthly_mess_expense_report` exist in `mess_service.py`, unwired in `mess_dashboard_view.py`! Add Expiry alerts & Reorder request to Inventory. |

### Dashboard 8: Receptionist (`receptionist_dashboard_view.py`, `receptionist_service.py`)
| Feature Module | Status | Notes / Gap |
| :--- | :---: | :--- |
| Overview, Guest Enquiries, Visitor Appointments, Courier Parcels, Room Availability, Emergency Directory | ALREADY IMPLEMENTED | 5 tabs active. |
| Admission CRM Pipeline Conversion (`Enquiry -> Admission`), Document Upload/Checklist & Digital ID Card Generation | PARTIALLY IMPLEMENTED | `convert_enquiry_to_admission`, `get_admission_pipeline_crm`, `upload_student_document`, `get_student_documents`, `generate_digital_id_card` exist in `receptionist_service.py`, NOT wired in `receptionist_dashboard_view.py`! Also `convert_enquiry_to_admission` should support creating actual student record or handoff cleanly. |
| Digital Student Check-In / Check-Out Lookup | PARTIALLY IMPLEMENTED | Room availability is read-only; add front-desk Check-In/Check-Out status workflow. |

### Dashboard 9: Maintenance Supervisor (`maintenance_dashboard_view.py`, `maintenance_service.py`)
| Feature Module | Status | Notes / Gap |
| :--- | :---: | :--- |
| Overview, Work Orders, Technicians Roster, Preventive Schedules, Category Costs | ALREADY IMPLEMENTED | 4 tabs active. |
| Spare Parts Request (connected to Inventory) & Equipment Warranty / SLA Tracking | PARTIALLY IMPLEMENTED | `request_spare_parts`, `get_preventive_maintenance_calendar`, `get_equipment_warranty_and_sla_tracking` exist in `maintenance_service.py`, partially/not wired in UI! |
| Maintenance Completion -> Financial Expense & Complaint Sync | BROKEN / PARTIAL | `update_work_order_status` should enforce > ₹2,500 Owner approval before posting expense and trigger `workflow_on_maintenance_resolved` cleanly! |

### Dashboard 10: Housekeeping Manager (`housekeeping_dashboard_view.py`, `housekeeping_service.py`)
| Feature Module | Status | Notes / Gap |
| :--- | :---: | :--- |
| Overview, Daily Cleaning Roster, Common-Area Checklists, Cleanliness Grievances, Inspection Scorecard | ALREADY IMPLEMENTED | 4 tabs active. |
| Linen & Laundry Batch Management + Floor Inspection Report | PARTIALLY IMPLEMENTED | `record_laundry_batch`, `get_laundry_records`, `update_laundry_status`, `get_floor_cleaning_inspection_report` exist in `housekeeping_service.py`, NOT wired in UI! |
| Cleaning Supplies Request (to Inventory) & Completion Workflow Hook | MISSING / PARTIAL | Wire `workflow_on_room_cleaning_completed` on room cleaning completion and add Cleaning Supplies requisition to Inventory. |

### Dashboard 11: HR Manager (`hr_dashboard_view.py`, `hr_service.py`)
| Feature Module | Status | Notes / Gap |
| :--- | :---: | :--- |
| Overview, Employee Directory, Staff Attendance, Leave Requests, Payroll Summary | ALREADY IMPLEMENTED | 4 tabs active (with salary masking for `admin`). |
| Employee Registration / Onboarding CRUD, Recruitment Pipeline, Performance Reviews, Payslip Generation & Contract Expiry Alerts | PARTIALLY IMPLEMENTED | `generate_salary_slip`, `record_staff_performance_review`, `get_staff_performance_reviews`, `create_job_opening`, `get_job_recruitment_pipeline`, `get_contract_expiry_alerts` exist in `hr_service.py`, NOT wired in `hr_dashboard_view.py`! Missing Employee Onboarding form + Exit/Clearance tracking. |
| Service-Layer RBAC | BROKEN | Zero `require_role` calls inside `hr_service.py`! |

### Dashboard 12: Inventory Manager (`inventory_dashboard_view.py`, `inventory_service.py`)
| Feature Module | Status | Notes / Gap |
| :--- | :---: | :--- |
| Overview, Central Store SKUs, Purchase Orders, Vendors, Stock Movement, Low-Stock Alerts | ALREADY IMPLEMENTED | 5 tabs active. |
| Goods Received Note (GRN), Damaged Goods / Returns Register, Automatic Reorder Suggestions, Monthly Inventory Valuation | PARTIALLY IMPLEMENTED | `record_goods_received_note`, `get_goods_received_notes`, `record_damaged_goods`, `get_damaged_goods_register`, `issue_department_stock`, `get_automatic_reorder_suggestions`, `get_monthly_inventory_valuation` exist in `inventory_service.py`, NOT wired in UI! |
| PO > ₹5,000 Approval Workflow Integration | PARTIALLY IMPLEMENTED | `create_purchase_order` does not auto-call `workflow_on_purchase_order_created`! |

### Common ERP Services: Reports & Exports (`reports_view.py`)
| Feature Module | Status | Notes / Gap |
| :--- | :---: | :--- |
| PDF Executive Report + 6 CSV Exports + Visual Gauges | ALREADY IMPLEMENTED | Students, Fees, Occupancy, Expenses, Complaints, Attendance CSV + Executive PDF. |
| Excel (`.xlsx`) Multi-Sheet Export + Date Range Filter + Departmental Reports (Mess, Maintenance, Housekeeping, HR, Inventory, Security) | MISSING | `xlsxwriter` is installed in `.venv`; add date-range filtering, native `.xlsx` workbook export, and departmental report generators across all 12 domains. |
