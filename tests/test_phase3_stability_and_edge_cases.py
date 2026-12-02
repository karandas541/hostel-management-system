"""Stability, Edge Cases, and Input Validation Test Suite for Phase 3.
Verifies application robustness against invalid inputs, duplicate submissions,
empty result sets, and UI dialog lifecycle.
"""

import unittest
import flet as ft
from database import get_connection
from utils.authorization import issue_session, AuthorizationError

import services.student_service as student_svc
import services.fee_service as fee_svc
import services.complaint_service as complaint_svc
import services.receptionist_service as rec_svc
import services.maintenance_service as maint_svc
import services.housekeeping_service as hk_svc
import services.hr_service as hr_svc
import services.inventory_service as inv_svc


class MockPage:
    def __init__(self):
        self.theme_mode = ft.ThemeMode.LIGHT
        self.overlay = []
        self.dialog = None
        self.snack_bar = None
        self.web = True

    def update(self):
        pass

    def show_dialog(self, dlg):
        self.dialog = dlg
        self.overlay.append(dlg)

    def close_dialog(self):
        self.dialog = None


class TestPhase3StabilityAndEdgeCases(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        conn = get_connection()
        admin_row = conn.execute("SELECT id, username, role FROM users WHERE username = 'karan'").fetchone()
        cls.admin = {"id": admin_row[0], "username": admin_row[1], "role": admin_row[2]}
        cls.admin["session_token"] = issue_session(cls.admin["id"])

        acct_row = conn.execute("SELECT id, username, role FROM users WHERE username = 'accountant'").fetchone()
        cls.accountant = {"id": acct_row[0], "username": acct_row[1], "role": acct_row[2]}
        cls.accountant["session_token"] = issue_session(cls.accountant["id"])

        inv_row = conn.execute("SELECT id, username, role FROM users WHERE username = 'inventory'").fetchone()
        cls.inventory = {"id": inv_row[0], "username": inv_row[1], "role": inv_row[2]}
        cls.inventory["session_token"] = issue_session(cls.inventory["id"])
        conn.close()

    def setUp(self):
        self.page = MockPage()

    # 1. Invalid form inputs rejection
    def test_receptionist_empty_enquiry_rejected(self):
        """Stability: Empty enquirer name or phone is rejected with clear validation message."""
        ok, msg = rec_svc.create_guest_enquiry("", "", "", "", "", actor=self.admin)
        self.assertFalse(ok)
        self.assertIn("required", msg.lower())

    def test_maintenance_empty_work_order_rejected(self):
        """Stability: Work order with missing facility or description is rejected."""
        ok, msg = maint_svc.create_work_order("", "", actor=self.admin)
        self.assertFalse(ok)
        self.assertIn("required", msg.lower())

    def test_fee_negative_amount_rejected(self):
        """Stability: Adding fee with negative amount is rejected."""
        ok, msg = fee_svc.add_fee("STU005", -5000.0, "2026-12-31", actor=self.accountant)
        self.assertFalse(ok)
        self.assertIn("greater than zero", msg.lower())

    def test_inventory_excessive_issuance_rejected(self):
        """Stability: Attempting to issue more stock than available is rejected."""
        items = inv_svc.get_inventory_items(actor=self.inventory)
        if items:
            target = items[0]
            curr_qty = int(target["quantity_on_hand"])
            ok, msg = inv_svc.update_item_stock(
                target["id"],
                delta_qty=-(curr_qty + 1000),
                transaction_type="Issued / Outward",
                actor=self.inventory,
            )
            self.assertFalse(ok)
            self.assertIn("insufficient", msg.lower())

    # 2. Non-existent and edge-case queries
    def test_nonexistent_student_resolution_safe(self):
        """Stability: Querying non-existent student ID returns empty/None gracefully."""
        res = student_svc.get_student("STU_NONEXISTENT_999", actor=self.admin)
        self.assertIsNone(res)

    def test_empty_search_query_returns_all_items(self):
        """Stability: Blank/empty search queries return full collection without crash."""
        items = inv_svc.get_inventory_items(search_query="", actor=self.inventory)
        self.assertIsInstance(items, list)
        self.assertTrue(len(items) > 0)

    # 3. Dialog lifecycle test
    def test_dialog_open_close_cycle(self):
        """Stability: Dialog instantiation, presentation, and closing cycle operates cleanly."""
        dlg = ft.AlertDialog(title=ft.Text("Test Dialog"), content=ft.Text("Content"))
        self.page.show_dialog(dlg)
        self.assertIsNotNone(self.page.dialog)
        self.assertEqual(len(self.page.overlay), 1)

        self.page.close_dialog()
        self.assertIsNone(self.page.dialog)


if __name__ == "__main__":
    unittest.main()
