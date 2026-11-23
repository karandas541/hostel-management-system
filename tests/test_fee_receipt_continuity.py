"""
Test Suite for Automated Continuous Fee Receipt Generation and Owner Fee Access.
Verifies:
1. Continuous sequential receipt numbers starting from 10001 (10001, 10002, 10003...).
2. Automatic receipt assignment when receipt_number is empty or None.
3. Owner role access to Fees in sidebar menu and fee operations.
"""

import unittest
from pathlib import Path
from uuid import uuid4
import database
from services import auth_service, fee_service
from utils.role_access import get_menu_for_role, has_menu_access
from utils.security import hash_password


class FeeReceiptContinuityTests(unittest.TestCase):
    def setUp(self):
        self.original_database_path = database.DATABASE_PATH
        self.db_path = Path(__file__).resolve().parents[1] / f".qa-{uuid4().hex}.sqlite"
        database.DATABASE_PATH = self.db_path
        database.initialize_database()

        shared_hash = hash_password("SecurePass123")
        connection = database.get_connection()
        connection.executemany(
            "INSERT INTO users (username, email, password_hash, role, full_name) "
            "VALUES (?, ?, ?, ?, ?)",
            [
                ("owner_user", "owner@hostel.test", shared_hash, "owner", "Owner Admin"),
                ("warden_user", "warden@hostel.test", shared_hash, "admin", "Warden Admin"),
                ("student_user", "student@hostel.test", shared_hash, "student", "Karan Das"),
            ],
        )
        connection.execute(
            "INSERT INTO students (student_id, name, email, phone, room_number, date_of_birth) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            ("STU001", "Karan Das", "student@hostel.test", "9876543210", "101", "2000-01-01"),
        )
        connection.commit()
        connection.close()

        _, self.owner = auth_service.login_user("owner_user", "SecurePass123")
        _, self.admin = auth_service.login_user("warden_user", "SecurePass123")

    def tearDown(self):
        database.DATABASE_PATH = self.original_database_path
        if self.db_path.exists():
            try:
                self.db_path.unlink()
            except OSError:
                pass

    def test_owner_menu_contains_fees(self):
        owner_menu = get_menu_for_role("owner")
        self.assertIn("Fees", owner_menu)
        self.assertTrue(has_menu_access("owner", "Fees"))

    def test_continuous_receipt_number_generation(self):
        # Initial receipt number must start at 10001
        self.assertEqual(fee_service.get_next_receipt_number(), "10001")

        # Create sample fees
        self.assertTrue(fee_service.add_fee("STU001", "3000.00", "2026-12-01", actor=self.owner)[0])
        fees = fee_service.get_all_fees(actor=self.owner)
        self.assertEqual(len(fees), 1)
        fee_id = fees[0][0]

        # 1st Payment with receipt_number=None -> must auto-assign 10001
        ok1, msg1 = fee_service.make_payment(fee_id, 1000.0, "UPI", receipt_number=None, actor=self.owner)
        self.assertTrue(ok1)
        self.assertIn("10001", msg1)

        # After 1st payment, next receipt must be 10002
        self.assertEqual(fee_service.get_next_receipt_number(), "10002")

        # 2nd Payment with empty string "" -> must auto-assign 10002
        ok2, msg2 = fee_service.make_payment(fee_id, 1000.0, "Card", receipt_number="", actor=self.owner)
        self.assertTrue(ok2)
        self.assertIn("10002", msg2)

        # After 2nd payment, next receipt must be 10003
        self.assertEqual(fee_service.get_next_receipt_number(), "10003")

        # 3rd Payment with pre-filled string "10003" -> must record 10003
        ok3, msg3 = fee_service.make_payment(fee_id, 1000.0, "Cash", receipt_number="10003", actor=self.owner)
        self.assertTrue(ok3)
        self.assertIn("10003", msg3)

        # After 3rd payment, next receipt must be 10004
        self.assertEqual(fee_service.get_next_receipt_number(), "10004")

        # Verify receipt map returns receipts for this fee
        rcpt_map = fee_service.get_fee_receipts_map(actor=self.owner)
        self.assertEqual(rcpt_map.get(fee_id), ["10001", "10002", "10003"])


if __name__ == "__main__":
    unittest.main()
