"""Unit and integration tests for Accountant Role and Cashier Desk."""

import unittest
from database import get_connection, initialize_database
from services.auth_service import login_user
from services.fee_service import (
    get_accountant_fee_summary,
    get_defaulters_list,
    get_all_fees,
    get_unified_fee_records,
    get_next_receipt_number,
    make_payment,
    add_fee,
)
from utils.role_access import get_menu_for_role, is_accountant


class AccountantRoleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        initialize_database()

    def test_accountant_login_and_role_access(self):
        success, user = login_user("accountant", "accountant123")
        self.assertTrue(success)
        self.assertEqual(user["role"], "accountant")
        self.assertTrue(is_accountant("accountant"))
        self.assertFalse(is_accountant("admin"))
        self.assertFalse(is_accountant("student"))
        self.assertFalse(is_accountant("owner"))

        menu = get_menu_for_role("accountant")
        self.assertIn("Dashboard", menu)
        self.assertIn("Fees", menu)
        self.assertIn("Students", menu)
        self.assertIn("Reports", menu)

    def test_accountant_fee_summary_and_defaulters(self):
        _, user = login_user("accountant", "accountant123")
        summary = get_accountant_fee_summary(actor=user)
        self.assertIn("total_assessed", summary)
        self.assertIn("total_collected", summary)
        self.assertIn("pending_dues", summary)
        self.assertIn("modes_breakdown", summary)
        self.assertIsInstance(summary["modes_breakdown"], list)

        defaulters = get_defaulters_list(actor=user)
        self.assertIsInstance(defaulters, list)

    def test_accountant_can_assign_fee_and_collect_payment(self):
        _, accountant = login_user("accountant", "accountant123")
        from services.student_service import get_all_students
        students = get_all_students(actor=accountant)
        self.assertTrue(len(students) > 0)
        target_student_code = students[0]["student_id"] if isinstance(students[0], dict) else students[0][1]
        
        # 1. Assign fee
        assign_ok, msg = add_fee(
            student_id=target_student_code,
            amount=1500.0,
            due_date="2027-01-01",
            actor=accountant
        )
        self.assertTrue(assign_ok, f"Assign fee failed: {msg}")

        # Verify fee exists
        fees = get_all_fees(actor=accountant)
        matching = [f for f in fees if f[1] == target_student_code and f[3] == 1500.0 and f[7] > 0]
        self.assertTrue(len(matching) > 0)
        fee_id = matching[0][0]

        # 2. Check next receipt number
        next_rcpt = get_next_receipt_number()
        self.assertTrue(len(next_rcpt) > 0)

        # 3. Accountant collects payment
        pay_ok, pay_msg = make_payment(
            fee_id=fee_id,
            amount=1500.0,
            payment_mode="UPI",
            receipt_number=next_rcpt,
            actor=accountant
        )
        self.assertTrue(pay_ok, f"Make payment failed: {pay_msg}")

        # 4. Verify payment in unified records
        records = get_unified_fee_records(actor=accountant)
        rcpt_records = [r for r in records if r[1] == next_rcpt]
        self.assertTrue(len(rcpt_records) > 0)
        self.assertEqual(rcpt_records[0][5], 1500.0)
        self.assertEqual(rcpt_records[0][6], "UPI")


if __name__ == "__main__":
    unittest.main()
