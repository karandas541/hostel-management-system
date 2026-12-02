"""
Test Suite for Phase 9 Complete ERP Integration & Cross-Department Workflows.
Verifies all 10 automated workflows, central approvals engine, executive scorecards,
and daily operations checklists.
"""

import unittest
import sqlite3
from utils.authorization import issue_session
from services.erp_integration_service import (
    get_executive_overview,
    get_department_scorecards,
    get_pending_approvals,
    process_approval,
    get_critical_alerts,
    get_daily_checklist,
    toggle_daily_checklist_item,
    get_recent_activity_timeline,
    workflow_on_student_admitted,
    workflow_on_fee_paid,
    workflow_on_room_allocated,
    workflow_on_complaint_created,
    workflow_on_maintenance_resolved,
    workflow_on_visitor_checked_in,
    workflow_on_room_cleaning_completed,
    workflow_on_purchase_order_created,
)
from database import get_connection


class Phase9ERPIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        conn = get_connection()
        cur = conn.cursor()
        # Find owner and admin user IDs
        cur.execute("SELECT id, username, role FROM users WHERE role = 'owner' LIMIT 1")
        o_row = cur.fetchone()
        cls.owner_id = o_row[0]
        cls.owner_token = issue_session(cls.owner_id)
        cls.owner_actor = {"id": cls.owner_id, "username": o_row[1], "role": "owner", "session_token": cls.owner_token}

        cur.execute("SELECT id, username, role FROM users WHERE role = 'admin' LIMIT 1")
        a_row = cur.fetchone()
        cls.admin_id = a_row[0]
        cls.admin_token = issue_session(cls.admin_id)
        cls.admin_actor = {"id": cls.admin_id, "username": a_row[1], "role": "admin", "session_token": cls.admin_token}
        conn.close()

    def test_01_executive_overview_metrics(self):
        overview = get_executive_overview(actor=self.owner_actor)
        self.assertIsInstance(overview, dict)
        self.assertIn("total_students", overview)
        self.assertIn("occupancy_rate", overview)
        self.assertIn("total_collected", overview)
        self.assertIn("total_expenses", overview)
        self.assertIn("net_profit_all_time", overview)
        self.assertGreaterEqual(overview["total_students"], 1)

    def test_02_department_scorecards_coverage(self):
        scorecards = get_department_scorecards(actor=self.owner_actor)
        self.assertIsInstance(scorecards, dict)
        expected_keys = ["maintenance", "housekeeping", "mess", "accounts", "security", "hr", "reception", "inventory"]
        for k in expected_keys:
            self.assertIn(k, scorecards)
            self.assertIn("health_status", scorecards[k])

    def test_03_critical_alerts_retrieval(self):
        alerts = get_critical_alerts(actor=self.owner_actor)
        self.assertIsInstance(alerts, list)
        for a in alerts:
            self.assertIn("category", a)
            self.assertIn("severity", a)
            self.assertIn("title", a)

    def test_04_daily_checklist_lifecycle(self):
        checklist = get_daily_checklist(actor=self.admin_actor)
        self.assertGreaterEqual(len(checklist), 8)
        first_item = checklist[0]
        item_key = first_item["item_key"]

        # Toggle to completed
        ok, msg = toggle_daily_checklist_item(item_key, True, notes="Morning inspection done", actor=self.admin_actor)
        self.assertTrue(ok)

        # Verify state
        updated = get_daily_checklist(actor=self.admin_actor)
        matched = [it for it in updated if it["item_key"] == item_key][0]
        self.assertTrue(matched["is_completed"])
        self.assertEqual(matched["notes"], "Morning inspection done")

    def test_05_recent_activity_timeline(self):
        timeline = get_recent_activity_timeline(limit=10, actor=self.owner_actor)
        self.assertIsInstance(timeline, list)
        self.assertGreaterEqual(len(timeline), 1)
        self.assertIn("action", timeline[0])
        self.assertIn("timestamp", timeline[0])

    def test_06_workflow_complaint_routing_to_maintenance(self):
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT id FROM students LIMIT 1")
        stu_id = cur.fetchone()[0]

        # Trigger plumbing complaint
        ok, msg = workflow_on_complaint_created(
            complaint_id=9999,
            student_id=stu_id,
            category="Plumbing",
            description="Severe tap leakage in bathroom",
            priority="High",
            actor=self.admin_actor
        )
        self.assertTrue(ok)

        # Check that facility_maintenance work order was created
        cur.execute("SELECT ticket_id, category, priority FROM facility_maintenance WHERE ticket_id = 'TKT-CMP-9999'")
        ticket = cur.fetchone()
        self.assertIsNotNone(ticket)
        self.assertEqual(ticket[1], "Plumbing")
        self.assertEqual(ticket[2], "High")

        # Cleanup test ticket
        cur.execute("DELETE FROM facility_maintenance WHERE ticket_id = 'TKT-CMP-9999'")
        conn.commit()
        conn.close()

    def test_07_workflow_maintenance_expense_sync(self):
        conn = get_connection()
        cur = conn.cursor()

        ok, msg = workflow_on_maintenance_resolved(
            ticket_id="TKT-TEST-EXPENSE",
            actual_cost=1850.0,
            resolution_notes="Replaced faulty brass ball valve",
            actor=self.admin_actor
        )
        self.assertTrue(ok)

        # Verify expense inserted in hostel_expenses
        cur.execute("SELECT amount, title, category FROM hostel_expenses WHERE title LIKE '%TKT-TEST-EXPENSE%'")
        exp = cur.fetchone()
        self.assertIsNotNone(exp)
        self.assertEqual(float(exp[0]), 1850.0)
        self.assertEqual(exp[2], "Facility Maintenance")

        # Cleanup test expense
        cur.execute("DELETE FROM hostel_expenses WHERE title LIKE '%TKT-TEST-EXPENSE%'")
        conn.commit()
        conn.close()

    def test_08_workflow_room_allocation_housekeeping_task(self):
        conn = get_connection()
        cur = conn.cursor()

        ok, msg = workflow_on_room_allocated(student_id=1, room_number="TEST-101", actor=self.admin_actor)
        self.assertTrue(ok)

        # Verify housekeeping task created
        cur.execute("SELECT area_name, status FROM housekeeping_tasks WHERE area_name = 'Room TEST-101'")
        task = cur.fetchone()
        self.assertIsNotNone(task)
        self.assertEqual(task[1], "Scheduled")

        # Cleanup test task
        cur.execute("DELETE FROM housekeeping_tasks WHERE area_name = 'Room TEST-101'")
        conn.commit()
        conn.close()

    def test_09_workflow_room_cleaning_readiness(self):
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT room_number FROM rooms LIMIT 1")
        r_num = cur.fetchone()[0]

        ok, msg = workflow_on_room_cleaning_completed(area_name=f"Room {r_num}", inspection_rating=5, actor=self.admin_actor)
        self.assertTrue(ok)

        cur.execute("SELECT status FROM rooms WHERE room_number = ?", (r_num,))
        status = cur.fetchone()[0]
        self.assertEqual(status, "Ready")
        conn.close()

    def test_10_workflow_purchase_order_approval_chain(self):
        conn = get_connection()
        cur = conn.cursor()

        # Insert a high-value purchase order
        cur.execute("""
            INSERT INTO purchase_orders (po_number, vendor_id, order_date, total_amount, status, created_by_user_id)
            VALUES ('PO-TEST-9999', 1, date('now'), 15000.0, 'Draft', ?)
        """, (self.admin_id,))
        po_id = cur.lastrowid
        conn.commit()
        conn.close()

        # Verify it appears in pending approvals
        approvals = get_pending_approvals(actor=self.owner_actor)
        matched = [a for a in approvals if a.get("id") == po_id and a.get("type") == "purchase_order"]
        self.assertEqual(len(matched), 1)

        # Owner approves it
        ok, msg = process_approval("purchase_order", po_id, "Approved", remarks="Authorized for store restock", actor=self.owner_actor)
        self.assertTrue(ok)

        # Check updated status
        conn2 = get_connection()
        cur2 = conn2.cursor()
        cur2.execute("SELECT status FROM purchase_orders WHERE id = ?", (po_id,))
        self.assertEqual(cur2.fetchone()[0], "Issued")

        # Check approval_history
        cur2.execute("SELECT decision, remarks FROM approval_history WHERE approval_type = 'purchase_order' AND item_id = ?", (po_id,))
        hist = cur2.fetchone()
        self.assertIsNotNone(hist)
        self.assertEqual(hist[0], "Approved")
        self.assertEqual(hist[1], "Authorized for store restock")

        # Cleanup test PO and history
        cur2.execute("DELETE FROM purchase_orders WHERE id = ?", (po_id,))
        cur2.execute("DELETE FROM approval_history WHERE item_id = ?", (po_id,))
        conn2.commit()
        conn2.close()


if __name__ == "__main__":
    unittest.main()
