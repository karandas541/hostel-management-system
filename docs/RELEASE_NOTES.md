# Release Notes — Hostel Management System ERP v2.1.0 (Master Integration)

**Release Archive:** `dist/HostelERP_v2.1.0_Windows_x64.zip` (`199.00 MB`)  
**Previous Archive Preserved:** `dist/HostelERP_v2.0.0_Windows_x64.zip`  
**Standalone Executable:** `dist/HostelERP/HostelERP.exe` (`20.14 MB`)  
**Quick Launcher:** `dist/HostelERP/Launch_HostelERP.bat`

---

## Highlights in v2.1.0

1. **All 12 Dashboards Feature-Completed & Synchronized:**
   - **Owner:** Forecast & P&L Analytics, Budget vs Actual Variance, Smart Expense Alerts, Reconciliation & Refunds Console, Fee Refund/Room Transfer Approval Center, and dynamic Department Performance Ranking.
   - **Admin / Warden:** Fixed Daily Checklist toggle (`item_key`/`is_completed`), migrated dialogs to Flet 1.0.5 `show_dialog`/`pop_dialog`, and added Room Transfers, Disciplinary Violations & Fines Ledger, and Document Verification Queue.
   - **Student:** Digital Resident ID Card, QR Gate Pass Generator, Leave Application & History, Room Change Requests, Document Status, Hostel Event Calendar, and Lost & Found Register.
   - **Accountant:** Finance Ops, Reconciliation & Refunds tab with Batch Monthly Fee Generation, Configurable Late Fee Assessment, Cash & Bank Reconciliation, Fee Refunds, and Budget Variance.
   - **Parent:** Direct Parent–Warden Chat Messages and Parent–Warden Meeting Scheduling.
   - **Security Guard:** QR Gate Pass Verification (`verify_qr_gate_pass`), Late Curfew Entry Marking, and Campus Vehicle Entry/Exit Register.
   - **Mess Manager:** Pantry Consumption Tracking, Food Wastage Register & Cost Loss Analytics, and Monthly Mess Expense Reports.
   - **Receptionist:** One-Click Enquiry→Admission Conversion, Live CRM Pipeline Banner, Admission Document Uploads, and Digital ID Card Preview.
   - **Maintenance Supervisor:** Live Preventive Maintenance Calendar, Equipment Warranty & SLA Tracker, Store Spare Parts Requisition, and enforced `> ₹2,500` Owner Approval Gate.
   - **Housekeeping Manager:** Live Floor Inspection Scorecards and Linen & Laundry Batch Register.
   - **HR Manager:** Full Service-Layer Payroll & Salary RBAC (salary masked for Admin/Warden), Employee Registration & Exit Clearance, Salary Slip Generator, Performance Appraisals, Recruitment Openings, and Contract Expiry Monitor.
   - **Inventory Manager:** Enforced `>= ₹5,000` PO Owner Approval Gate (`update_po_status`), fixed `inventory_transactions` outward `CHECK` constraint (`'Issued / Outward'`), and added GRN Registry, Damaged Stock Write-Off, Department Issuance, Auto Reorder Suggestions, and Monthly Valuation.
2. **Enterprise Reporting & Exports:**
   - Added Date-Range Filter + presets and Multi-Sheet Role-Scoped Excel (`.xlsx`) export (`analytics/excel_exporter.py`).

## Upgrade & Verification Summary

- Verified pre-upgrade SQLite backup stored at `database/backups/hostel_pre_master_audit_20261210_133730.db`.
- `163` automated tests passed (`0` failed, `0` skipped) including the 12-role Quick Login and production-hide safeguards (`tests/test_quick_login_12_roles.py`, `tests/test_demo_accounts_loader.py`).
- Standalone EXE (`HostelERP.exe --verify`) and GUI lifecycle checks passed cleanly.
