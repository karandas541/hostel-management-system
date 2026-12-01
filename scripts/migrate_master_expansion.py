import sqlite3
import os

DB_PATH = 'database/hostel.db'

def run_migration():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    # Enable foreign keys
    cur.execute("PRAGMA foreign_keys = ON;")

    tables = [
        # 1. Rule Violations & Fines
        """
        CREATE TABLE IF NOT EXISTS hostel_violations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            violation_type TEXT NOT NULL,
            description TEXT NOT NULL,
            fine_amount REAL DEFAULT 0.0,
            paid_status TEXT DEFAULT 'Unpaid',
            issued_by INTEGER,
            issued_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            status TEXT DEFAULT 'Open',
            FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE
        );
        """,

        # 2. Room Change Requests
        """
        CREATE TABLE IF NOT EXISTS room_change_requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            current_room_id INTEGER,
            requested_room_type TEXT NOT NULL,
            reason TEXT NOT NULL,
            status TEXT DEFAULT 'Pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            reviewed_by INTEGER,
            reviewed_at TIMESTAMP,
            resolution_notes TEXT,
            FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE
        );
        """,

        # 3. Lost and Found Register
        """
        CREATE TABLE IF NOT EXISTS lost_and_found (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_name TEXT NOT NULL,
            category TEXT NOT NULL,
            description TEXT,
            found_location TEXT NOT NULL,
            status TEXT DEFAULT 'Reported Lost',
            reported_by TEXT,
            contact_info TEXT,
            reported_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            claimed_by TEXT,
            claimed_at TIMESTAMP
        );
        """,

        # 4. Hostel Event Calendar
        """
        CREATE TABLE IF NOT EXISTS hostel_events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            event_type TEXT NOT NULL,
            event_date TEXT NOT NULL,
            start_time TEXT,
            end_time TEXT,
            location TEXT,
            organizer TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """,

        # 5. QR Gate Passes
        """
        CREATE TABLE IF NOT EXISTS qr_gate_passes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            token TEXT UNIQUE NOT NULL,
            student_id INTEGER NOT NULL,
            leave_id INTEGER,
            pass_type TEXT DEFAULT 'Gate Pass',
            valid_from TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            valid_until TIMESTAMP,
            status TEXT DEFAULT 'Active',
            verified_by_guard INTEGER,
            verified_at TIMESTAMP,
            FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE
        );
        """,

        # 6. Vehicle Entry Management
        """
        CREATE TABLE IF NOT EXISTS vehicle_entries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            vehicle_number TEXT NOT NULL,
            vehicle_type TEXT DEFAULT 'Car',
            driver_name TEXT NOT NULL,
            driver_phone TEXT,
            purpose TEXT NOT NULL,
            student_or_visitor TEXT,
            entry_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            exit_time TIMESTAMP,
            gate_number TEXT DEFAULT 'Gate 1',
            guard_id INTEGER,
            remarks TEXT
        );
        """,

        # 7. Parent Communications
        """
        CREATE TABLE IF NOT EXISTS parent_communications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            parent_user_id INTEGER NOT NULL,
            student_id INTEGER NOT NULL,
            sender_role TEXT NOT NULL,
            message_text TEXT NOT NULL,
            status TEXT DEFAULT 'Sent',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """,

        # 8. Parent Meetings
        """
        CREATE TABLE IF NOT EXISTS parent_meetings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            parent_user_id INTEGER NOT NULL,
            student_id INTEGER NOT NULL,
            staff_user_id INTEGER,
            meeting_date TEXT NOT NULL,
            meeting_time TEXT NOT NULL,
            purpose TEXT NOT NULL,
            status TEXT DEFAULT 'Scheduled',
            remarks TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """,

        # 9. Mess Food Wastage
        """
        CREATE TABLE IF NOT EXISTS mess_food_wastage (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            waste_date TEXT NOT NULL,
            meal_type TEXT NOT NULL,
            waste_quantity_kg REAL NOT NULL DEFAULT 0.0,
            waste_cost REAL DEFAULT 0.0,
            recorded_by INTEGER,
            notes TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """,

        # 10. Laundry & Linen Records
        """
        CREATE TABLE IF NOT EXISTS laundry_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            batch_number TEXT NOT NULL,
            item_type TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            issued_date TEXT NOT NULL,
            return_date TEXT,
            status TEXT DEFAULT 'Sent to Laundry',
            notes TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """,

        # 11. Staff Performance Reviews
        """
        CREATE TABLE IF NOT EXISTS staff_performance_reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            staff_id INTEGER NOT NULL,
            review_period TEXT NOT NULL,
            rating REAL DEFAULT 4.0,
            feedback TEXT,
            goals TEXT,
            reviewer_id INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """,

        # 12. Job Recruitment Openings
        """
        CREATE TABLE IF NOT EXISTS job_recruitment_openings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            department TEXT NOT NULL,
            positions INTEGER DEFAULT 1,
            status TEXT DEFAULT 'Active',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """,

        # 13. Job Applicants
        """
        CREATE TABLE IF NOT EXISTS job_applicants (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            opening_id INTEGER,
            applicant_name TEXT NOT NULL,
            phone TEXT NOT NULL,
            email TEXT,
            applied_position TEXT NOT NULL,
            status TEXT DEFAULT 'Applied',
            interview_date TEXT,
            remarks TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (opening_id) REFERENCES job_recruitment_openings(id) ON DELETE SET NULL
        );
        """,

        # 14. Financial Reconciliations
        """
        CREATE TABLE IF NOT EXISTS financial_reconciliations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            reconciliation_date TEXT NOT NULL,
            bank_balance REAL NOT NULL,
            cash_book_balance REAL NOT NULL,
            difference REAL DEFAULT 0.0,
            status TEXT DEFAULT 'Balanced',
            reconciled_by INTEGER,
            notes TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """,

        # 15. Fee Refunds
        """
        CREATE TABLE IF NOT EXISTS fee_refunds (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            amount REAL NOT NULL,
            reason TEXT NOT NULL,
            status TEXT DEFAULT 'Pending Approval',
            approved_by INTEGER,
            refund_date TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE
        );
        """,

        # 16. Goods Received Notes (GRN)
        """
        CREATE TABLE IF NOT EXISTS goods_received_notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            grn_number TEXT UNIQUE NOT NULL,
            po_id INTEGER,
            vendor_name TEXT NOT NULL,
            received_date TEXT NOT NULL,
            total_items INTEGER DEFAULT 1,
            status TEXT DEFAULT 'Verified',
            received_by INTEGER,
            remarks TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """,

        # 17. Inventory Damaged Goods
        """
        CREATE TABLE IF NOT EXISTS inventory_damaged_goods (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_id INTEGER NOT NULL,
            quantity REAL NOT NULL,
            reason TEXT NOT NULL,
            estimated_loss REAL DEFAULT 0.0,
            reported_by INTEGER,
            action_taken TEXT DEFAULT 'Written Off',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """,

        # 18. Department Tasks
        """
        CREATE TABLE IF NOT EXISTS department_tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            department TEXT NOT NULL,
            priority TEXT DEFAULT 'Medium',
            due_date TEXT,
            status TEXT DEFAULT 'Pending',
            assigned_to INTEGER,
            created_by INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """,

        # 19. ERP Documents Repository
        """
        CREATE TABLE IF NOT EXISTS erp_documents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            category TEXT NOT NULL,
            department TEXT NOT NULL,
            file_path TEXT,
            uploaded_by INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """,

        # 20. Student Admission Documents
        """
        CREATE TABLE IF NOT EXISTS student_documents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            doc_type TEXT NOT NULL,
            file_name TEXT NOT NULL,
            verification_status TEXT DEFAULT 'Verified',
            verified_by INTEGER,
            uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE
        );
        """
    ]

    for sql in tables:
        cur.execute(sql)

    # Check for seed data where appropriate to provide realistic initial records
    # Sample events
    cur.execute("SELECT count(*) FROM hostel_events;")
    if cur.fetchone()[0] == 0:
        events = [
            ("Annual Hostel Cultural Night", "Inter-hostel music and cultural performances with dinner buffet.", "Cultural", "2026-12-15", "18:00", "22:00", "Hostel Quadrangle", "Hostel Council"),
            ("Campus Placement Prep Seminar", "Resume writing and interview workshops with alumni.", "Academic", "2026-12-05", "10:00", "13:00", "Seminar Hall", "Admin Desk"),
            ("Hostel Cricket Tournament", "Annual inter-floor cricket championship.", "Sports", "2026-12-20", "08:00", "17:00", "Sports Ground", "Sports Committee"),
        ]
        cur.executemany("INSERT INTO hostel_events (title, description, event_type, event_date, start_time, end_time, location, organizer) VALUES (?, ?, ?, ?, ?, ?, ?, ?);", events)

    # Sample lost & found
    cur.execute("SELECT count(*) FROM lost_and_found;")
    if cur.fetchone()[0] == 0:
        lf = [
            ("Blue Casio Scientific Calculator", "Electronics", "Found on study table in 2nd floor common room", "Floor 2 Common Room", "Found", "Staff Ramesh", "Reception Desk"),
            ("Black Titan Wristwatch", "Accessories", "Left near the dining washbasin after dinner", "Mess Dining Hall", "Found", "Mess Staff", "Reception Desk"),
            ("Boat Airdopes Earbuds Case", "Electronics", "Black case lost around lawn bench", "Lawn Area", "Reported Lost", "Student STU005", "+91 9876543210"),
        ]
        cur.executemany("INSERT INTO lost_and_found (item_name, category, description, found_location, status, reported_by, contact_info) VALUES (?, ?, ?, ?, ?, ?, ?);", lf)

    # Sample rule violations
    cur.execute("SELECT count(*) FROM hostel_violations;")
    if cur.fetchone()[0] == 0:
        cur.execute("SELECT id FROM students ORDER BY id LIMIT 2;")
        s_rows = cur.fetchall()
        s_id1 = s_rows[0][0] if len(s_rows) > 0 else 3
        s_id2 = s_rows[1][0] if len(s_rows) > 1 else s_id1
        vios = [
            (s_id1, "Late Curfew Entry", "Returned past 22:30 without approved gate pass.", 100.0, "Paid", 1, "Resolved"),
            (s_id2, "Unauthorized Electrical Appliance", "Used 1500W electric immersion rod in room.", 250.0, "Unpaid", 1, "Open"),
        ]
        cur.executemany("INSERT INTO hostel_violations (student_id, violation_type, description, fine_amount, paid_status, issued_by, status) VALUES (?, ?, ?, ?, ?, ?, ?);", vios)

    # Sample vehicle entries
    cur.execute("SELECT count(*) FROM vehicle_entries;")
    if cur.fetchone()[0] == 0:
        vehs = [
            ("DL-3C-AB-1234", "Car", "Sunil Sharma (Parent)", "9811223344", "Student Pickup", "Parent", "2026-11-29 17:30:00", "2026-11-29 18:45:00", "Gate 1", 6, "Regular entry"),
            ("HR-26-DF-5678", "Van", "Amul Milk Supply", "9899112233", "Kitchen Delivery", "Vendor", "2026-11-29 06:15:00", "2026-11-29 06:45:00", "Gate 2 (Service)", 6, "Morning mess supplies"),
        ]
        cur.executemany("INSERT INTO vehicle_entries (vehicle_number, vehicle_type, driver_name, driver_phone, purpose, student_or_visitor, entry_time, exit_time, gate_number, guard_id, remarks) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);", vehs)

    # Sample mess food wastage
    cur.execute("SELECT count(*) FROM mess_food_wastage;")
    if cur.fetchone()[0] == 0:
        waste = [
            ("2026-11-28", "Dinner", 4.2, 380.0, 7, "Excess rice and dal leftovers"),
            ("2026-11-29", "Lunch", 3.1, 290.0, 7, "Salad and roti trim"),
        ]
        cur.executemany("INSERT INTO mess_food_wastage (waste_date, meal_type, waste_quantity_kg, waste_cost, recorded_by, notes) VALUES (?, ?, ?, ?, ?, ?);", waste)

    # Sample laundry records
    cur.execute("SELECT count(*) FROM laundry_records;")
    if cur.fetchone()[0] == 0:
        laundry = [
            ("LND-2026-1101", "Bedsheets & Pillow Covers", 48, "2026-11-27", "2026-11-29", "Received Clean", "Batch received with 0 stains"),
            ("LND-2026-1102", "Curtains & Blankets", 24, "2026-11-29", "2026-12-01", "Sent to Laundry", "Routine winter laundry cycle"),
        ]
        cur.executemany("INSERT INTO laundry_records (batch_number, item_type, quantity, issued_date, return_date, status, notes) VALUES (?, ?, ?, ?, ?, ?, ?);", laundry)

    # Sample job openings & applicants
    cur.execute("SELECT count(*) FROM job_recruitment_openings;")
    if cur.fetchone()[0] == 0:
        cur.execute("INSERT INTO job_recruitment_openings (title, department, positions, status) VALUES ('Assistant Electrician', 'Maintenance', 1, 'Active');")
        cur.execute("INSERT INTO job_recruitment_openings (title, department, positions, status) VALUES ('Kitchen Cook (North Indian)', 'Mess & Dining', 2, 'Active');")
        cur.execute("INSERT INTO job_applicants (opening_id, applicant_name, phone, email, applied_position, status, interview_date, remarks) VALUES (1, 'Vikas Mehra', '9810101010', 'vikas.m@email.com', 'Assistant Electrician', 'Interview Scheduled', '2026-12-02', '5 yrs experience in commercial facility');")

    # Sample GRN
    cur.execute("SELECT count(*) FROM goods_received_notes;")
    if cur.fetchone()[0] == 0:
        cur.execute("INSERT INTO goods_received_notes (grn_number, po_id, vendor_name, received_date, total_items, status, received_by, remarks) VALUES ('GRN-2026-001', 1, 'Agarwal Grocery Mart', '2026-11-28', 12, 'Verified', 12, 'All grains and pulses intact.');")

    # Sample department tasks
    cur.execute("SELECT count(*) FROM department_tasks;")
    if cur.fetchone()[0] == 0:
        tasks = [
            ("Winter Solar Geyser Inspection", "Check solar water heating panels and thermostats on Rooftop Block A & B.", "Maintenance", "High", "2026-12-03", "Pending", 9, 2),
            ("Quarterly Water Tank Chlorination", "Deep clean overhead drinking water storage tanks and take sample tests.", "Housekeeping", "High", "2026-12-06", "Pending", 10, 2),
            ("Fire Extinguisher Refill & Drill", "Inspect all ABC type dry powder extinguishers across corridors.", "Security", "Medium", "2026-12-10", "Pending", 6, 2),
        ]
        cur.executemany("INSERT INTO department_tasks (title, description, department, priority, due_date, status, assigned_to, created_by) VALUES (?, ?, ?, ?, ?, ?, ?, ?);", tasks)

    conn.commit()

    # Integrity verification
    cur.execute("PRAGMA integrity_check;")
    res = cur.fetchone()[0]
    cur.execute("PRAGMA foreign_key_check;")
    fks = cur.fetchall()
    cur.execute("SELECT count(*) FROM sqlite_master WHERE type='table';")
    total_tables = cur.fetchone()[0]
    conn.close()

    print(f"MIGRATION COMPLETE:")
    print(f"  Integrity Check: {res}")
    print(f"  Foreign Key Violations: {len(fks)}")
    print(f"  Total Database Tables: {total_tables}")

if __name__ == "__main__":
    run_migration()
