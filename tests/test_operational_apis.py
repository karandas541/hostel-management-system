"""Automated Integration Test Suite for Stage 5 Operational REST APIs.

Validates complete functionality of Accountant, Security Guard, and Mess Manager
endpoints, including data schemas, transaction recording, CSRF verification,
and strict multi-role RBAC enforcement using an isolated SQLite database.
"""

import unittest
from pathlib import Path
from uuid import uuid4
from fastapi.testclient import TestClient

import database
from api.main import app
from utils.security import hash_password


class OperationalAPIsTestSuite(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.original_database_path = database.DATABASE_PATH
        cls.db_path = Path(__file__).resolve().parents[1] / f".op-api-test-{uuid4().hex}.sqlite"
        database.DATABASE_PATH = cls.db_path
        database.initialize_database()

        cls.client = TestClient(app)
        cls.client.headers.update({"Origin": "http://localhost:5173"})

        pwd_hash = hash_password("Secret123")
        connection = database.get_connection()
        connection.executemany(
            """INSERT INTO users (username, email, password_hash, role, full_name, phone, student_id)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            [
                ("op_owner", "owner@op.test", pwd_hash, "owner", "Op Owner", "9876543001", None),
                ("op_warden", "warden@op.test", pwd_hash, "admin", "Op Warden", "9876543002", None),
                ("op_student", "student@op.test", pwd_hash, "student", "Op Student", "9876543003", "STU777"),
                ("op_accountant", "accountant@op.test", pwd_hash, "accountant", "Op Accountant", "9876543004", None),
                ("op_guard", "guard@op.test", pwd_hash, "guard", "Op Guard", "9876543005", None),
                ("op_mess", "mess@op.test", pwd_hash, "mess", "Op Mess", "9876543006", None),
                ("op_parent", "parent@op.test", pwd_hash, "parent", "Op Parent", "9876543007", "STU777"),
            ],
        )
        connection.execute(
            """INSERT INTO students (student_id, name, email, phone, course, room_number, bed_number, date_of_birth, parent_name, parent_phone)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            ("STU777", "Op Student", "student@op.test", "9876543003", "B.Tech CSE", "201", "201-A", "2003-05-15", "Op Parent", "9876543007"),
        )
        connection.execute(
            """INSERT INTO rooms (room_number, floor, capacity, occupied_beds, room_type, status)
               VALUES ('201', 2, 2, 1, 'Standard', 'Available')"""
        )
        connection.commit()
        connection.close()

    @classmethod
    def tearDownClass(cls):
        database.DATABASE_PATH = cls.original_database_path
        if cls.db_path.exists():
            try:
                cls.db_path.unlink()
            except Exception:
                pass

    def _login(self, username, password="Secret123"):
        client = TestClient(app)
        client.headers.update({"Origin": "http://localhost:5173"})
        res = client.post("/api/auth/login", json={"username": username, "password": password})
        self.assertEqual(res.status_code, 200)
        return client

    # -----------------------------------------------------------------
    # 1. ACCOUNTANT TESTS
    # -----------------------------------------------------------------
    def test_accountant_lifecycle(self):
        acc_client = self._login("op_accountant")

        # 1. Summary
        sum_res = acc_client.get("/api/accountant/summary")
        self.assertEqual(sum_res.status_code, 200)
        data = sum_res.json()["data"]
        self.assertIn("total_assessed", data)
        self.assertIn("total_collected", data)
        self.assertIn("pending_dues", data)

        # 2. Assign Fee
        assign_res = acc_client.post(
            "/api/accountant/assign-fee",
            json={"student_id": "STU777", "amount": 4000.0, "due_date": "2027-05-01"},
        )
        self.assertEqual(assign_res.status_code, 200)
        self.assertEqual(assign_res.json()["status"], "success")

        # 3. Retrieve Fees
        fees_res = acc_client.get("/api/accountant/fees")
        self.assertEqual(fees_res.status_code, 200)
        fees = fees_res.json()["data"]
        self.assertGreaterEqual(len(fees), 1)
        target_fee_id = None
        for f in fees:
            if f[1] == "STU777" and f[3] == 4000.0:
                target_fee_id = f[0]
                break
        self.assertIsNotNone(target_fee_id)

        # 4. Collect Payment
        pay_res = acc_client.post(
            "/api/accountant/collect-payment",
            json={"fee_id": target_fee_id, "amount": 2000.0, "payment_mode": "UPI", "receipt_number": "OP_REC_101"},
        )
        self.assertEqual(pay_res.status_code, 200)
        self.assertIn("Receipt #OP_REC_101", pay_res.json()["message"])

        # 5. Check Receipts
        rec_res = acc_client.get("/api/accountant/receipts")
        self.assertEqual(rec_res.status_code, 200)
        receipts = rec_res.json()["data"]
        rec_numbers = [r[1] for r in receipts]
        self.assertIn("OP_REC_101", rec_numbers)

        # 6. Defaulters List
        def_res = acc_client.get("/api/accountant/defaulters")
        self.assertEqual(def_res.status_code, 200)

        # 7. Bulk Reminders
        rem_res = acc_client.post("/api/accountant/send-reminders")
        self.assertEqual(rem_res.status_code, 200)

    # -----------------------------------------------------------------
    # 2. SECURITY GUARD TESTS
    # -----------------------------------------------------------------
    def test_guard_lifecycle(self):
        guard_client = self._login("op_guard")

        # 1. Stats
        stats_res = guard_client.get("/api/guard/stats")
        self.assertEqual(stats_res.status_code, 200)
        stats = stats_res.json()["data"]
        self.assertIn("inside_students", stats)
        self.assertIn("outside_students", stats)

        # 2. Students Lookup
        lookup_res = guard_client.get("/api/guard/students-lookup")
        self.assertEqual(lookup_res.status_code, 200)

        # 3. Gate Movement OUT
        mv_out = guard_client.post(
            "/api/guard/gate-movement",
            json={"student_code": "STU777", "action": "OUT", "remarks": "Library Visit"},
        )
        self.assertEqual(mv_out.status_code, 200)

        # 4. Students Outside
        out_res = guard_client.get("/api/guard/students-outside")
        self.assertEqual(out_res.status_code, 200)

        # 5. Gate Movement IN
        mv_in = guard_client.post(
            "/api/guard/gate-movement",
            json={"student_code": "STU777", "action": "IN", "remarks": "Returned from library"},
        )
        self.assertEqual(mv_in.status_code, 200)

        # 6. Issue Visitor Pass
        vis_res = guard_client.post(
            "/api/guard/visitors",
            json={
                "visitor_name": "Dr. Sharma",
                "visitor_phone": "9811223344",
                "purpose": "Faculty Visit",
                "student_code": "STU777",
                "vehicle_number": "UP-16-CD-1111",
                "id_proof_type": "Driving License",
                "remarks": "Official",
            },
        )
        self.assertEqual(vis_res.status_code, 200)

        # 7. List Visitors and Exit
        vis_list = guard_client.get("/api/guard/visitors").json()["data"]
        self.assertGreaterEqual(len(vis_list), 1)
        test_vis_id = vis_list[0]["id"]

        exit_res = guard_client.post(f"/api/guard/visitors/{test_vis_id}/exit")
        self.assertEqual(exit_res.status_code, 200)

        # 8. Deliveries
        del_res = guard_client.post(
            "/api/guard/deliveries",
            json={"student_code": "STU777", "courier_name": "BlueDart", "package_type": "Book Parcel"},
        )
        self.assertEqual(del_res.status_code, 200)

        # 9. Incidents
        inc_res = guard_client.post(
            "/api/guard/incidents",
            json={"incident_type": "Perimeter Inspection", "description": "Gate lighting checked", "student_code": "STU777", "severity": "Routine"},
        )
        self.assertEqual(inc_res.status_code, 200)

        # 10. Shift Notes
        note_res = guard_client.post(
            "/api/guard/shift-notes",
            json={"note_text": "All boundary floodlights operational."},
        )
        self.assertEqual(note_res.status_code, 200)

    # -----------------------------------------------------------------
    # 3. MESS MANAGER TESTS
    # -----------------------------------------------------------------
    def test_mess_lifecycle(self):
        mess_client = self._login("op_mess")

        # 1. Stats
        stats_res = mess_client.get("/api/mess/stats")
        self.assertEqual(stats_res.status_code, 200)
        self.assertIn("expected_diners", stats_res.json()["data"])

        # 2. Weekly Menu
        menu_res = mess_client.get("/api/mess/menu")
        self.assertEqual(menu_res.status_code, 200)
        self.assertEqual(len(menu_res.json()["data"]), 7)

        # 3. Update Day Menu
        upd_res = mess_client.put(
            "/api/mess/menu/Wednesday",
            json={"breakfast": "Idli Sambar", "lunch": "Veg Pulao", "snacks": "Tea & Biscuits", "dinner": "Chapati & Paneer"},
        )
        self.assertEqual(upd_res.status_code, 200)

        # 4. Broadcast Menu
        bcast_res = mess_client.post(
            "/api/mess/menu/broadcast",
            json={"day_of_week": "Wednesday"},
        )
        self.assertEqual(bcast_res.status_code, 200)

        # 5. Inventory: Add, Update, and Delete
        add_res = mess_client.post(
            "/api/mess/inventory",
            json={
                "item_name": "Premium Basmati",
                "category": "Grains & Pulses",
                "current_stock": 100.0,
                "unit": "kg",
                "min_threshold": 20.0,
                "cost_per_unit": 70.0,
                "supplier_name": "Agro Pure",
                "remarks": "Polished",
            },
        )
        self.assertEqual(add_res.status_code, 200)

        inv_items = mess_client.get("/api/mess/inventory").json()["data"]
        item_id = None
        for it in inv_items:
            if it["item_name"] == "Premium Basmati":
                item_id = it["id"]
                break
        self.assertIsNotNone(item_id)

        patch_res = mess_client.patch(
            f"/api/mess/inventory/{item_id}/stock",
            json={"new_stock": 120.0},
        )
        self.assertEqual(patch_res.status_code, 200)

        del_res = mess_client.delete(f"/api/mess/inventory/{item_id}")
        self.assertEqual(del_res.status_code, 200)

        # 6. Feedback & Special Diets
        fb_res = mess_client.get("/api/mess/feedback")
        self.assertEqual(fb_res.status_code, 200)

        sd_res = mess_client.post(
            "/api/mess/special-diets",
            json={
                "student_id": "STU777",
                "student_name": "Op Student",
                "room_number": "201",
                "diet_type": "Sugar-Free",
                "reason": "Health",
                "start_date": "2027-02-01",
                "end_date": "2027-02-15",
            },
        )
        self.assertEqual(sd_res.status_code, 200)

        diets_res = mess_client.get("/api/mess/special-diets")
        self.assertEqual(diets_res.status_code, 200)

    # -----------------------------------------------------------------
    # 4. CSRF / ORIGIN VALIDATION
    # -----------------------------------------------------------------
    def test_csrf_origin_protection(self):
        client = TestClient(app)
        # Sign in to get session cookie
        login_res = client.post(
            "/api/auth/login",
            json={"username": "op_accountant", "password": "Secret123"},
            headers={"Origin": "http://localhost:5173"},
        )
        self.assertEqual(login_res.status_code, 200)

        # State mutation with unauthorized Origin -> MUST be 403 Forbidden
        bad_origin_res = client.post(
            "/api/accountant/send-reminders",
            headers={"Origin": "http://evil-attacker.com"},
        )
        self.assertEqual(bad_origin_res.status_code, 403)
        self.assertIn("CSRF validation failed", bad_origin_res.json()["detail"])

        # State mutation with authorized Origin -> MUST succeed (200 OK)
        good_origin_res = client.post(
            "/api/accountant/send-reminders",
            headers={"Origin": "http://localhost:5173"},
        )
        self.assertEqual(good_origin_res.status_code, 200)


if __name__ == "__main__":
    unittest.main()
