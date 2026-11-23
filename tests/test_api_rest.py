"""Automated Integration Test Suite for FastAPI REST API.

Tests authentication, HttpOnly cookie sessions, strict RBAC enforcement,
and domain endpoints across all 7 dashboards using FastAPI TestClient.
"""

import unittest
from pathlib import Path
from uuid import uuid4
from fastapi.testclient import TestClient

import database
from api.main import app
from utils.security import hash_password


class APIRestIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.original_database_path = database.DATABASE_PATH
        cls.db_path = Path(__file__).resolve().parents[1] / f".api-qa-{uuid4().hex}.sqlite"
        database.DATABASE_PATH = cls.db_path
        database.initialize_database()

        cls.client = TestClient(app)
        cls.client.headers.update({"Origin": "http://localhost:5173"})

        # Seed personas with known credentials
        pwd_hash = hash_password("Secret123")
        connection = database.get_connection()
        connection.executemany(
            """INSERT INTO users (username, email, password_hash, role, full_name, phone, student_id)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            [
                ("api_owner", "owner@api.test", pwd_hash, "owner", "API Owner", "9876543201", None),
                ("api_warden", "warden@api.test", pwd_hash, "admin", "API Warden", "9876543202", None),
                ("api_student", "student@api.test", pwd_hash, "student", "API Student", "9876543203", "STU999"),
                ("api_student2", "student2@api.test", pwd_hash, "student", "API Student 2", "9876543208", "STU888"),
                ("api_accountant", "accountant@api.test", pwd_hash, "accountant", "API Accountant", "9876543204", None),
                ("api_guard", "guard@api.test", pwd_hash, "guard", "API Guard", "9876543205", None),
                ("api_mess", "mess@api.test", pwd_hash, "mess", "API Mess", "9876543206", None),
                ("api_parent", "parent@api.test", pwd_hash, "parent", "API Parent", "9876543207", "STU999"),
            ],
        )
        # Seed matching student record for student and parent tests
        connection.execute(
            """INSERT INTO students (student_id, name, email, phone, course, room_number, bed_number, date_of_birth, parent_name, parent_phone)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            ("STU999", "API Student", "student@api.test", "9876543203", "B.Tech CSE", "101", "101-A", "2003-05-15", "API Parent", "9876543207"),
        )
        connection.execute(
            """INSERT INTO students (student_id, name, email, phone, course, room_number, bed_number, date_of_birth, parent_name, parent_phone)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            ("STU888", "API Student 2", "student2@api.test", "9876543208", "B.Tech IT", "101", "101-B", "2003-08-20", "Parent 2", "9876543209"),
        )
        # Ensure room 101 exists for allocations
        connection.execute(
            """INSERT INTO rooms (room_number, floor, capacity, occupied_beds, room_type, status)
               VALUES ('101', 1, 3, 1, 'Standard', 'Available')"""
        )
        connection.commit()
        connection.close()

    @classmethod
    def tearDownClass(cls):
        database.DATABASE_PATH = cls.original_database_path
        if cls.db_path.exists():
            try:
                cls.db_path.unlink()
            except OSError:
                pass

    def _login_as(self, username, password="Secret123"):
        """Helper to login and return client with active cookies and token."""
        res = self.client.post("/api/auth/login", json={"username": username, "password": password})
        self.assertEqual(res.status_code, 200, f"Login failed for {username}: {res.text}")
        data = res.json()
        token = data["token"]
        return token

    # =========================================================================
    # 1. Health & System
    # =========================================================================
    def test_01_health_check(self):
        res = self.client.get("/api/health")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()["status"], "healthy")

    # =========================================================================
    # 2. Authentication & Session Security
    # =========================================================================
    def test_02_auth_login_invalid_credentials(self):
        res = self.client.post("/api/auth/login", json={"username": "api_owner", "password": "WrongPassword"})
        self.assertEqual(res.status_code, 401)
        self.assertIn("Invalid username or password", res.json()["detail"])

    def test_03_auth_login_and_cookie_generation(self):
        res = self.client.post("/api/auth/login", json={"username": "api_owner", "password": "Secret123"})
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data["status"], "success")
        self.assertEqual(data["user"]["role"], "owner")
        self.assertTrue(bool(data["token"]))
        self.assertIn("session_token", res.cookies)

    def test_04_auth_me_authenticated_and_unauthenticated(self):
        # Unauthenticated request fails with 401
        headless_client = TestClient(app)
        res_unauth = headless_client.get("/api/auth/me")
        self.assertEqual(res_unauth.status_code, 401)

        # Authenticated with session cookie succeeds
        token = self._login_as("api_student")
        res = self.client.get("/api/auth/me")
        self.assertEqual(res.status_code, 200)
        user = res.json()["user"]
        self.assertEqual(user["username"], "api_student")
        self.assertEqual(user["role"], "student")

        # Also supports Authorization Bearer header
        res_bearer = headless_client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
        self.assertEqual(res_bearer.status_code, 200)
        self.assertEqual(res_bearer.json()["user"]["username"], "api_student")

    def test_05_auth_logout_revokes_session(self):
        token = self._login_as("api_guard")
        res_me = self.client.get("/api/auth/me")
        self.assertEqual(res_me.status_code, 200)

        # Logout
        res_logout = self.client.post("/api/auth/logout")
        self.assertEqual(res_logout.status_code, 200)

        # Attempt to access after logout fails
        res_after = self.client.get("/api/auth/me")
        self.assertEqual(res_after.status_code, 401)

    # =========================================================================
    # 3. RBAC Enforcement Across Boundaries
    # =========================================================================
    def test_06_rbac_student_cannot_access_owner_or_accountant(self):
        self._login_as("api_student")
        # Try accessing owner financial metrics
        res_owner = self.client.get("/api/owner/financial-metrics")
        self.assertEqual(res_owner.status_code, 403)
        # Try accessing accountant fee summary
        res_acc = self.client.get("/api/accountant/summary")
        self.assertEqual(res_acc.status_code, 403)

    def test_07_rbac_guard_cannot_access_warden_allocations(self):
        self._login_as("api_guard")
        res = self.client.get("/api/warden/allocations")
        self.assertEqual(res.status_code, 403)

    def test_08_rbac_parent_cannot_access_mess_inventory(self):
        self._login_as("api_parent")
        res = self.client.get("/api/mess/inventory")
        self.assertEqual(res.status_code, 403)

    # =========================================================================
    # 4. Owner Dashboard API
    # =========================================================================
    def test_09_owner_api_endpoints(self):
        self._login_as("api_owner")
        # 1. Financial metrics
        res = self.client.get("/api/owner/financial-metrics")
        self.assertEqual(res.status_code, 200)
        self.assertIn("occupancy_rate", res.json()["data"])

        # 2. Add expense
        res_exp = self.client.post(
            "/api/owner/expenses",
            json={
                "category": "Utilities",
                "title": "Monthly Electricity Bill",
                "amount": 15000.0,
                "expense_date": "2026-11-20",
                "paid_to": "State Electricity Board",
                "payment_mode": "Online Bank Transfer",
                "notes": "November bill",
            },
        )
        self.assertEqual(res_exp.status_code, 200)

        # 3. Get expenses
        res_list = self.client.get("/api/owner/expenses")
        self.assertEqual(res_list.status_code, 200)
        self.assertTrue(len(res_list.json()["data"]) >= 1)

        # 4. Wardens and Guards staff lists
        res_w = self.client.get("/api/owner/wardens")
        self.assertEqual(res_w.status_code, 200)
        res_g = self.client.get("/api/owner/guards")
        self.assertEqual(res_g.status_code, 200)

        # 5. Audit logs
        res_audit = self.client.get("/api/owner/audit-logs")
        self.assertEqual(res_audit.status_code, 200)

    # =========================================================================
    # 5. Warden Dashboard API
    # =========================================================================
    def test_10_warden_api_endpoints(self):
        self._login_as("api_warden")
        # 1. Rooms
        res_rooms = self.client.get("/api/warden/rooms")
        self.assertEqual(res_rooms.status_code, 200)

        # 2. Allocations
        res_alloc = self.client.get("/api/warden/allocations")
        self.assertEqual(res_alloc.status_code, 200)

        # 3. Students
        res_stu = self.client.get("/api/warden/students")
        self.assertEqual(res_stu.status_code, 200)
        self.assertTrue(any(s["student_id"] == "STU999" for s in res_stu.json()["data"]))

        # 4. Attendance today
        res_att = self.client.get("/api/warden/attendance/today")
        self.assertEqual(res_att.status_code, 200)

        # 5. Complaints
        res_comp = self.client.get("/api/warden/complaints")
        self.assertEqual(res_comp.status_code, 200)

        # 6. Leaves
        res_leaves = self.client.get("/api/warden/leaves")
        self.assertEqual(res_leaves.status_code, 200)

    # =========================================================================
    # 6. Student Portal API
    # =========================================================================
    def test_11_student_api_endpoints(self):
        self._login_as("api_student")
        # 1. Dashboard summary
        res_dash = self.client.get("/api/student/dashboard")
        self.assertEqual(res_dash.status_code, 200)
        self.assertEqual(res_dash.json()["data"]["student"]["student_id"], "STU999")

        # 2. Profile
        res_prof = self.client.get("/api/student/profile")
        self.assertEqual(res_prof.status_code, 200)
        self.assertEqual(res_prof.json()["data"]["name"], "API Student")

        # 3. Fees
        res_fees = self.client.get("/api/student/fees")
        self.assertEqual(res_fees.status_code, 200)

        # 4. Attendance
        res_att = self.client.get("/api/student/attendance")
        self.assertEqual(res_att.status_code, 200)

        # 5. Lodge complaint
        res_comp = self.client.post(
            "/api/student/complaints",
            json={
                "category": "Plumbing",
                "description": "Bathroom tap is leaking constantly",
                "priority": "Medium",
            },
        )
        self.assertEqual(res_comp.status_code, 200)

        # 6. Mess menu
        res_menu = self.client.get("/api/student/mess-menu")
        self.assertEqual(res_menu.status_code, 200)
        self.assertEqual(len(res_menu.json()["data"]), 7)

    # =========================================================================
    # 7. Accountant Dashboard API
    # =========================================================================
    def test_12_accountant_api_endpoints(self):
        self._login_as("api_accountant")
        # 1. Summary
        res_sum = self.client.get("/api/accountant/summary")
        self.assertEqual(res_sum.status_code, 200)
        self.assertIn("total_assessed", res_sum.json()["data"])
        self.assertIn("total_collected", res_sum.json()["data"])

        # 2. Defaulters
        res_def = self.client.get("/api/accountant/defaulters")
        self.assertEqual(res_def.status_code, 200)

        # 3. Assign fee
        res_assign = self.client.post(
            "/api/accountant/assign-fee",
            json={
                "student_id": "STU999",
                "amount": 25000.0,
                "due_date": "2026-12-01",
            },
        )
        self.assertEqual(res_assign.status_code, 200)

        # 4. Receipts
        res_rec = self.client.get("/api/accountant/receipts")
        self.assertEqual(res_rec.status_code, 200)

    # =========================================================================
    # 8. Security Guard Desk API
    # =========================================================================
    def test_13_guard_api_endpoints(self):
        self._login_as("api_guard")
        # 1. Stats
        res_stats = self.client.get("/api/guard/stats")
        self.assertEqual(res_stats.status_code, 200)
        self.assertIn("inside_students", res_stats.json()["data"])

        # 2. Gate student lookup
        res_lookup = self.client.get("/api/guard/students-lookup")
        self.assertEqual(res_lookup.status_code, 200)

        # 3. Gate movement OUT
        res_mov = self.client.post(
            "/api/guard/gate-movement",
            json={"student_code": "STU999", "action": "OUT", "remarks": "Market visit"},
        )
        self.assertEqual(res_mov.status_code, 200)

        # 4. Check students outside
        res_out = self.client.get("/api/guard/students-outside")
        self.assertEqual(res_out.status_code, 200)
        self.assertTrue(any(s["student_id"] == "STU999" for s in res_out.json()["data"]))

        # 5. Visitor entry
        res_vis = self.client.post(
            "/api/guard/visitors",
            json={
                "visitor_name": "Ramesh Kumar",
                "visitor_phone": "9988776655",
                "purpose": "Guardian meeting",
                "student_code": "STU999",
            },
        )
        self.assertEqual(res_vis.status_code, 200)

        # 6. Record incident
        res_inc = self.client.post(
            "/api/guard/incidents",
            json={
                "incident_type": "Late Entry",
                "description": "Student returned after 10 PM gate closure",
                "student_code": "STU999",
                "severity": "Low",
            },
        )
        self.assertEqual(res_inc.status_code, 200)

    # =========================================================================
    # 9. Mess Manager API
    # =========================================================================
    def test_14_mess_api_endpoints(self):
        self._login_as("api_mess")
        # 1. Stats
        res_stats = self.client.get("/api/mess/stats")
        self.assertEqual(res_stats.status_code, 200)
        self.assertIn("total_items_count", res_stats.json()["data"])

        # 2. Menu 7-day
        res_menu = self.client.get("/api/mess/menu")
        self.assertEqual(res_menu.status_code, 200)
        self.assertEqual(len(res_menu.json()["data"]), 7)

        # 3. Update day menu
        res_update = self.client.put(
            "/api/mess/menu/Monday",
            json={
                "breakfast": "Poha, Boiled Eggs, Tea",
                "lunch": "Rajma Chawal, Roti, Salad",
                "snacks": "Samosa, Chai",
                "dinner": "Paneer Butter Masala, Roti, Dal, Kheer",
            },
        )
        self.assertEqual(res_update.status_code, 200)

        # 4. Add inventory item
        res_inv = self.client.post(
            "/api/mess/inventory",
            json={
                "item_name": "Basmati Rice",
                "category": "Grains & Pulses",
                "current_stock": 100.0,
                "unit": "kg",
                "min_threshold": 20.0,
                "cost_per_unit": 65.0,
            },
        )
        self.assertEqual(res_inv.status_code, 200)

        # 5. List inventory
        res_inv_list = self.client.get("/api/mess/inventory")
        self.assertEqual(res_inv_list.status_code, 200)
        self.assertTrue(any(i["item_name"] == "Basmati Rice" for i in res_inv_list.json()["data"]))

    # =========================================================================
    # 10. Parent Portal API
    # =========================================================================
    def test_15_parent_api_endpoints(self):
        self._login_as("api_parent")
        # 1. Child overview
        res_ov = self.client.get("/api/parent/child-overview")
        self.assertEqual(res_ov.status_code, 200)
        self.assertEqual(res_ov.json()["data"]["name"], "API Student")

        # 2. Child attendance
        res_att = self.client.get("/api/parent/child-attendance")
        self.assertEqual(res_att.status_code, 200)

        # 3. Child fees
        res_fees = self.client.get("/api/parent/child-fees")
        self.assertEqual(res_fees.status_code, 200)

        # 4. Submit welfare concern
        res_concern = self.client.post(
            "/api/parent/welfare-concerns",
            json={
                "category": "Health",
                "description": "Please ensure warm water is available for morning bath.",
                "priority": "Medium",
            },
        )
        self.assertEqual(res_concern.status_code, 200)

    # =========================================================================
    # 11. Security Audit: CSRF & Origin Verification
    # =========================================================================
    def test_16_csrf_protection_rejects_malicious_origin(self):
        """Verify CSRF defense-in-depth across valid, invalid, missing, and bearer scenarios."""
        token = self._login_as("api_owner")
        expense_payload = {
            "category": "Maintenance",
            "title": "CSRF Test Expense",
            "amount": 500.0,
            "expense_date": "2026-11-21",
        }

        # Case 1: Valid Origin in ALLOWED_ORIGINS succeeds
        res_valid_origin = self.client.post(
            "/api/owner/expenses",
            json=expense_payload,
            headers={"Origin": "http://localhost:5173"},
        )
        self.assertEqual(res_valid_origin.status_code, 200)

        # Case 2: Missing Origin, but Valid Referer succeeds
        headless_client = TestClient(app)
        headless_client.cookies.set("session_token", token)
        res_valid_referer = headless_client.post(
            "/api/owner/expenses",
            json=expense_payload,
            headers={"Referer": "http://localhost:5173/dashboard"},
        )
        self.assertEqual(res_valid_referer.status_code, 200)

        # Case 3: Missing BOTH Origin and Referer with session cookie is rejected with 403
        res_missing_both = headless_client.post(
            "/api/owner/expenses",
            json=expense_payload,
        )
        self.assertEqual(res_missing_both.status_code, 403)
        self.assertIn("Missing Origin or Referer header", res_missing_both.json()["detail"])

        # Case 4: Untrusted Origin is rejected with 403
        res_bad_origin = self.client.post(
            "/api/owner/expenses",
            json=expense_payload,
            headers={"Origin": "http://evil-attacker.com"},
        )
        self.assertEqual(res_bad_origin.status_code, 403)
        self.assertIn("Request origin is not permitted", res_bad_origin.json()["detail"])

        # Case 5: Untrusted Referer when Origin is absent is rejected with 403
        res_bad_referer = headless_client.post(
            "/api/owner/expenses",
            json=expense_payload,
            headers={"Referer": "http://evil-attacker.com/exploit.html"},
        )
        self.assertEqual(res_bad_referer.status_code, 403)
        self.assertIn("Request referer is not permitted", res_bad_referer.json()["detail"])

        # Case 6: Bearer token without cookies and without Origin/Referer succeeds for programmatic clients
        bearer_client = TestClient(app)
        res_bearer = bearer_client.post(
            "/api/owner/expenses",
            json=expense_payload,
            headers={"Authorization": f"Bearer {token}"},
        )
        self.assertEqual(res_bearer.status_code, 200)

    # =========================================================================
    # 12. Security Audit: Student-to-Student Data Isolation
    # =========================================================================
    def test_17_student_to_student_data_isolation(self):
        """Verify that Student 1 cannot view or modify Student 2's data."""
        # Accountant assigns fee to Student 1 (STU999) and Student 2 (STU888)
        self._login_as("api_accountant")
        self.client.post("/api/accountant/assign-fee", json={"student_id": "STU999", "amount": 10000.0, "due_date": "2026-12-15"})
        self.client.post("/api/accountant/assign-fee", json={"student_id": "STU888", "amount": 20000.0, "due_date": "2026-12-20"})

        # Log in as Student 1
        self._login_as("api_student")
        res1 = self.client.get("/api/student/fees")
        self.assertEqual(res1.status_code, 200)
        fees1 = res1.json()["data"]
        # Student 1 must only see fees assigned to STU999
        self.assertTrue(all(f[1] == "STU999" for f in fees1))
        self.assertFalse(any(f[1] == "STU888" for f in fees1))

        # Log in as Student 2
        self._login_as("api_student2")
        res2 = self.client.get("/api/student/fees")
        self.assertEqual(res2.status_code, 200)
        fees2 = res2.json()["data"]
        # Student 2 must only see fees assigned to STU888
        self.assertTrue(all(f[1] == "STU888" for f in fees2))
        self.assertFalse(any(f[1] == "STU999" for f in fees2))

    # =========================================================================
    # 13. Security Audit: Parent Child Link Isolation
    # =========================================================================
    def test_18_parent_access_isolation(self):
        """Verify Parent can only view their linked child's records."""
        self._login_as("api_parent")
        # Parent is linked to STU999
        res_overview = self.client.get("/api/parent/child-overview")
        self.assertEqual(res_overview.status_code, 200)
        self.assertEqual(res_overview.json()["data"]["student_id"], "STU999")
        self.assertNotEqual(res_overview.json()["data"]["student_id"], "STU888")

        # Parent fee statement must only show linked child's fees
        res_fees = self.client.get("/api/parent/child-fees")
        self.assertEqual(res_fees.status_code, 200)
        parent_invoices = res_fees.json()["data"]["invoices"]
        # Must contain only STU999's assigned fee (10000.0), never STU888's fee (20000.0)
        self.assertTrue(any(inv["amount"] == 10000.0 for inv in parent_invoices))
        self.assertFalse(any(inv["amount"] == 20000.0 for inv in parent_invoices))

    # =========================================================================
    # 14. Security Audit: Comprehensive 7-Role & Unauthenticated RBAC Matrix
    # =========================================================================
    def test_19_role_based_access_all_seven_roles(self):
        """Verify that all 7 personas + unauthenticated users are strictly governed across all domains."""
        # Matrix of protected domain endpoints and the authorized database roles
        # Roles: "owner", "admin" (warden), "student", "accountant", "guard", "mess", "parent"
        endpoints_to_test = [
            # Owner domain (strictly owner)
            ("/api/owner/financial-metrics", {"owner"}),
            ("/api/owner/expenses", {"owner"}),
            # Warden domain (admin + owner)
            ("/api/warden/rooms", {"admin", "owner"}),
            ("/api/warden/allocations", {"admin", "owner"}),
            # Student personal domain (strictly student)
            ("/api/student/dashboard", {"student"}),
            ("/api/student/profile", {"student"}),
            # Accountant domain
            ("/api/accountant/summary", {"accountant", "admin", "owner"}),
            ("/api/accountant/fees", {"accountant", "admin", "owner"}),
            # Security Guard desk
            ("/api/guard/stats", {"guard", "admin", "owner"}),
            ("/api/guard/incidents", {"guard", "admin", "owner"}),
            # Mess management
            ("/api/mess/stats", {"mess", "admin", "owner"}),
            ("/api/mess/inventory", {"mess", "admin", "owner"}),
            # Parent domain (strictly parent)
            ("/api/parent/child-overview", {"parent"}),
            ("/api/parent/child-attendance", {"parent"}),
        ]

        personas = [
            ("api_owner", "owner"),
            ("api_warden", "admin"),
            ("api_student", "student"),
            ("api_accountant", "accountant"),
            ("api_guard", "guard"),
            ("api_mess", "mess"),
            ("api_parent", "parent"),
        ]

        # Pre-authenticate each persona once to avoid re-hashing in inner loops
        persona_clients = {}
        for uname, role in personas:
            p_client = TestClient(app)
            p_client.headers.update({"Origin": "http://localhost:5173"})
            res_login = p_client.post("/api/auth/login", json={"username": uname, "password": "Secret123"})
            self.assertEqual(res_login.status_code, 200)
            persona_clients[uname] = p_client

        unauth_client = TestClient(app)

        for endpoint, authorized_roles in endpoints_to_test:
            # 1. Unauthenticated request MUST receive 401
            res_unauth = unauth_client.get(endpoint)
            self.assertEqual(
                res_unauth.status_code,
                401,
                f"Unauthenticated request to {endpoint} did not return 401, got {res_unauth.status_code}",
            )

            # 2. Every role must receive 200 (if authorized) or 403 (if unauthorized)
            for uname, role in personas:
                client = persona_clients[uname]
                res = client.get(endpoint)
                if role in authorized_roles:
                    self.assertEqual(
                        res.status_code,
                        200,
                        f"Authorized persona {uname} ({role}) was unexpectedly rejected on {endpoint} with {res.status_code}",
                    )
                else:
                    self.assertEqual(
                        res.status_code,
                        403,
                        f"Unauthorized persona {uname} ({role}) was not forbidden on {endpoint}, got {res.status_code}",
                    )


if __name__ == "__main__":
    unittest.main()
