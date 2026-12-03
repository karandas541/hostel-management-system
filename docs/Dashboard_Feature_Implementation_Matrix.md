# Dashboard Feature Implementation Matrix
**Hostel Management System ERP - All 12 Dashboards Feature Expansion**
**Date:** 2026-11-29  
**Architecture:** Single-Hostel Native Python 3.13 + Flet Desktop + SQLite + Windows x64 Standalone EXE

---

## 1. Scope & Constraints Summary
- **Absolute Exclusion:** NO Multiple Hostel Management. The system operates strictly as a unified single-hostel ERP.
- **Safety Guarantee:** Zero loss of existing user accounts, passwords, roles, 136 passing tests, financial records, or schema data.
- **Approval Gates Preserved:**
  - Facility Maintenance Work Orders > ₹2,500 route to Owner Approvals Centre before expense posting.
  - Inventory Purchase Orders > ₹5,000 route to Owner Approvals Centre before vendor dispatch.
- **RBAC Policy:** Role-based security enforced inside services and SQLite transactions.

---

## 2. Dashboard Feature Matrix (All 12 Roles)

| # | Role | Existing Implemented Modules | Approved Expansion Modules | Service Layer | Target View File |
|---|------|------------------------------|----------------------------|---------------|------------------|
| 1 | **Owner / Director** | Executive Overview, KPI Cards, Critical Alerts, Approvals Centre (4 workflows), Department Scorecards, Staff Roster, Financials, Maintenance, Audit Trail | Financial Forecasting, Department Performance Ranking, Monthly P&L Analysis, Staff Performance Analytics, Annual Financial Reports, Smart Unusual Expense Alerts | `owner_service.py`, `erp_integration_service.py` | `flet_views/owner_dashboard_view.py` |
| 2 | **Admin / Warden** | Daily Operations Checklist (8-point), Department Tasks, Student Directory, Rooms Allocation, Fees, Complaints Escalation, Attendance, Feedback, Quality, Reports | Student Lifecycle Manager, Attendance Analytics, Rule Violation Tracking, Fine & Penalty Management, Emergency Command, Circulars & Notices, Operational Reports | `student_service.py`, `erp_integration_service.py` | `flet_views/dashboard_view.py`, `flet_views/students_view.py` |
| 3 | **Student** | Profile View, Room Occupancy, Fee Ledger & Status, Complaint Filing, Mess Menu View, Notifications, Feedback | Digital ID Card (QR/Photo), Attendance History, Downloadable Receipts, Leave Application & QR Gate Pass, Room Change Requests, Event Calendar, Lost & Found | `student_service.py`, `leave_service.py` | `flet_views/student_dashboard_view.py` |
| 4 | **Accountant / Finance** | Fee Payment Collection, Cashier Ledger, Payment Receipts, Defaulter Tracking, Financial Overview | Auto Monthly Fee Generation, Due Reminders, Configurable Late Fees, Student Statements, Income/Expense Category Breakdown, Bank Reconciliation, Refund Management, Tax/GST Reports, Budget vs Actual Analysis | `fee_service.py`, `owner_service.py` | `flet_views/accountant_dashboard_view.py` |
| 5 | **Parent / Guardian** | Ward Attendance, Fee History, Mess Menu, Notifications | Real-Time Attendance Monitoring, Direct Fee Dues & Receipts, Parent Leave Consent, Gate Movement History, Complaint Progress Tracking, Monthly Ward Summary, Emergency Broadcasts, Warden Messaging, Meeting Scheduling | `parent_service.py`, `student_service.py` | `flet_views/parent_dashboard_view.py` |
| 6 | **Security Guard** | Gatepass & Outpass Register, Active Visitors, Incident Reporting, Handover Notes, Curfew Alert | QR Gate Pass Verifier, Visitor Check-Out Timestamp, Student Late Entry Register, Vehicle Entry Management, Parcel Tracking, Blacklisted Visitor Alerts, Daily Security Report | `guard_service.py`, `erp_integration_service.py` | `flet_views/guard_dashboard_view.py` |
| 7 | **Mess Manager** | Weekly 7-Day Menu, Grocery Inventory, Meal Headcount & Special Diets, Dining Reviews & Ratings, Kitchen Staff Shifts | Monthly Menu Planner, Daily Meal Check-in Attendance, Food Wastage Tracking (kg/cost), Raw Material Kitchen Consumption, Kitchen Expense Ledger, Vendor Directory, Monthly Mess Expense Report | `mess_service.py`, `inventory_service.py` | `flet_views/mess_dashboard_view.py` |
| 8 | **Receptionist** | Guest Enquiries Intake, 1-Click Admission Conversion, Visitor Appointments, Room Availability Matrix, Parcel Desk, Emergency Directory | Admission CRM & Pipeline, Document Upload & Verification Status, Follow-Up Reminders, Room Availability Calendar, Student Check-in/Check-out Desk, Digital ID Card Issuer, Admission Conversion Analytics, Parent Directory | `receptionist_service.py`, `student_service.py` | `flet_views/receptionist_dashboard_view.py` |
| 9 | **Maintenance Supervisor** | Ticket System, Technicians Directory, Preventive Maintenance Schedules, Cost Tracking, Complaint Conversion | Electrical & Plumbing Categorization, Technician Assignment, Equipment Repair History, Priority & SLA Tracking, Inspection Checklists, Spare Parts Request (Inventory Sync), Equipment Warranty Tracking, > ₹2,500 Owner Approval Gate | `maintenance_service.py`, `owner_service.py` | `flet_views/maintenance_dashboard_view.py` |
| 10 | **Housekeeping Manager** | Cleaning Schedules (4 floors), Task Checklists, Hygiene Complaints, Inspection Reports | Floor-Wise Staff Shift Roster, Bathroom Hygiene Audit, Linen & Laundry Register, Cleaning Supplies Stock Usage, Photo/Visual Verification Status, Cleaning Quality Reports, Pending Cleaning Escalation | `housekeeping_service.py`, `inventory_service.py` | `flet_views/housekeeping_dashboard_view.py` |
| 11 | **HR Manager** | Staff Directory, Daily Attendance Punch, Leave Review (Owner sync), Payroll & Wages Calculator | Employee Digital Profiles, Shift Scheduling, Salary Slip Generator (PDF/Print), Employee Performance Reviews, Staff Document Compliance, Training Records, Job Recruitment & Applicants, Contract Expiry Alerts | `hr_service.py`, `owner_service.py` | `flet_views/hr_dashboard_view.py` |
| 12 | **Inventory Manager** | Stock Register, Purchase Orders (> ₹5,000 Owner Approval), Vendor Directory, Stock Movement Log, Low Stock Alerts | Auto Reorder Suggestions, Goods Received Notes (GRN), Department-Wise Stock Issuance (Mess/Maint/HK), Product Expiry Tracking, Damaged Goods Register & Write-Off, Monthly Inventory Valuation | `inventory_service.py`, `owner_service.py` | `flet_views/inventory_dashboard_view.py` |

---

## 3. Common ERP & Cross-Department Integrations

| Feature | Scope & Integration Points | Services Involved |
|---------|---------------------------|-------------------|
| **Central Notification Centre** | Broadcasts, categorized urgent alerts, mark-as-read, real-time unread badges | `notification_service.py` |
| **Global Search** | Universal lookup for students, staff, rooms, invoices, tickets, visitors | `search_service.py` |
| **Department Task Management** | Cross-department assignment, status tracking, SLA monitoring | `erp_integration_service.py` |
| **Document Centre** | Document metadata, student admissions, staff contracts, regulatory certs | `erp_integration_service.py` |
| **Audit Trail** | User action logging, IP timestamping, rollback audit | `audit_service.py` |
| **Emergency Management** | 1-click panic alerts, emergency directory, incident notifications | `erp_integration_service.py` |
| **Cross-Department Workflow Auto-Sync** | Student admission -> Room allocation -> Fee schedule -> Mess diet -> ID pass | Core services |

---

## 4. Phase Breakdown & Execution Sequence
1. **Phase A (Current):** System audit, backups, database schema migration plan, feature matrix.
2. **Phase B:** Student, Parent, Guard, and Receptionist features.
3. **Phase C:** Accountant and Owner financial features.
4. **Phase D:** Mess, Inventory, Maintenance, and Housekeeping features.
5. **Phase E:** HR and Admin features.
6. **Phase F:** Common ERP services and cross-department automation.
7. **Phase G:** Full regression testing, security testing, database validation, EXE rebuild, and final deliverables.
