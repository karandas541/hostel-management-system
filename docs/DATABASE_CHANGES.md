# Database Schema & Changes Report

**Database Engine:** SQLite (`database/hostel.db`)  
**Verified Pre-Upgrade Backup:** `database/backups/hostel_pre_master_audit_20261210_133730.db` (`614,400` bytes)  
**Verified Integrity Check:** `PRAGMA integrity_check = [('ok',)]`  
**Verified Foreign Keys Check:** `PRAGMA foreign_key_check = []` (`0` violations)  
**Total SQLite Tables:** `70` (preserved backward-compatibly; zero destructive column/table drops)

---

## Schema Integrity & Transaction Behavior Verified/Fixed

1. **No Breaking Schema Drops:** All 70 tables, existing user credentials, historical transactions, and foreign-key relationships were preserved intact. Single-hostel architecture was strictly maintained (no multi-hostel or tenant tables exist).
2. **Existing Under-Utilized Tables Activated in UI & Services:**
   - `fee_refunds` (`id`, `student_id`, `amount`, `reason`, `status`, `approved_by`, `refund_date`, `created_at`) — wired into Accountant Finance Ops tab and Owner Approvals Centre (`process_approval`).
   - `bank_reconciliations` — wired into Accountant Finance Ops tab and Owner Recon & Refunds modal.
   - `student_documents` (`id`, `student_id`, `doc_type`, `file_name`, `verification_status`, `verified_by`, `uploaded_at`) — wired into Receptionist Docs & Digital IDs tab, Student Gate Pass & ID tab, and Warden Verification Queue.
   - `room_change_requests` (`id`, `student_id`, `current_room_id`, `requested_room_type`, `reason`, `status`, `created_at`, `reviewed_by`, `reviewed_at`, `resolution_notes`) — wired into Student requests and Warden/Owner approvals.
   - `qr_gate_passes` & `vehicle_entries` — wired end-to-end between Student Dashboard and Guard Dashboard.
   - `hostel_violations`, `lost_and_found`, `hostel_events`, `parent_communications`, `parent_meetings`, `mess_food_wastage`, `laundry_records`, `staff_performance_reviews`, `job_recruitment_openings`, `goods_received_notes`, `inventory_damaged_goods` — all activated with real read/write database operations.
3. **Bug Fixes on Database Operations:**
   - `services/inventory_service.py` (`issue_department_stock`): Changed inserted `inventory_transactions.transaction_type` from invalid `'OUT'` to schema-valid `'Issued / Outward'` (satisfying `CHECK(transaction_type IN ('Inward / Restock', 'Issued / Outward', 'Return / Replacement', 'Damaged / Write-off'))`).
   - `services/erp_integration_service.py` (`process_approval`): Joined `students s ON s.id = sl.student_id` to resolve `student_leaves.student_id` properly to `users.id` when dispatching student leave notifications; added atomic approval updates and Owner-only `fee_refund` posting into `hostel_expenses`.
   - `analytics/excel_exporter.py` & `flet_views/reports_view.py`: Aligned queries strictly to actual table/column names (`fees.amount`, `payments`, `facility_maintenance.assigned_vendor`, `visitor_logs`).
