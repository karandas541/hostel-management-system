import sqlite3
from pathlib import Path
import config

# Database file location (configurable via DATABASE_PATH environment variable)
DATABASE_PATH = Path(config.DATABASE_PATH)
DATABASE_DIR = DATABASE_PATH.parent


def get_connection():
    # Ensure database directory exists before connecting
    target_path = Path(DATABASE_PATH)
    target_path.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(target_path, timeout=30.0)

    # Enable foreign keys and production concurrency pragmas
    connection.execute("PRAGMA foreign_keys = ON")
    connection.execute("PRAGMA journal_mode = WAL")
    connection.execute("PRAGMA synchronous = NORMAL")
    connection.execute("PRAGMA busy_timeout = 30000")

    return connection


def initialize_database():
    connection = get_connection()
    cursor = connection.cursor()

    # =========================
    # USERS TABLE
    # =========================
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            email TEXT UNIQUE,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL CHECK(role IN ('admin', 'student', 'owner', 'accountant', 'parent', 'guard', 'mess', 'receptionist', 'maintenance_supervisor', 'housekeeping_manager', 'hr_manager', 'inventory_manager', 'medical_officer', 'transport_manager', 'counselor', 'vendor', 'authority')),
            full_name TEXT,
            phone TEXT,
            student_id TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            is_active INTEGER DEFAULT 1
        )
    """)

    # Backward-compatible additive migration for existing installations.
    user_columns = {
        row[1] for row in cursor.execute("PRAGMA table_info(users)").fetchall()
    }
    if "full_name" not in user_columns:
        cursor.execute("ALTER TABLE users ADD COLUMN full_name TEXT")
    if "phone" not in user_columns:
        cursor.execute("ALTER TABLE users ADD COLUMN phone TEXT")
    if "student_id" not in user_columns:
        cursor.execute("ALTER TABLE users ADD COLUMN student_id TEXT")
    if "duty_shift" not in user_columns:
        cursor.execute("ALTER TABLE users ADD COLUMN duty_shift TEXT DEFAULT 'General Shift'")
    if "address" not in user_columns:
        cursor.execute("ALTER TABLE users ADD COLUMN address TEXT DEFAULT '—'")

    # Ensure role check constraint allows all system stakeholder roles on existing installations
    try:
        user_table_sql = cursor.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name='users'").fetchone()
        needed_roles = ['receptionist', 'maintenance_supervisor', 'housekeeping_manager', 'hr_manager', 'inventory_manager', 'medical_officer', 'transport_manager', 'counselor', 'vendor', 'authority']
        if user_table_sql and any(r not in user_table_sql[0] for r in needed_roles):
            cursor.execute("PRAGMA foreign_keys=OFF")
            cursor.execute("""
                CREATE TABLE users_temp (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT NOT NULL UNIQUE,
                    email TEXT UNIQUE,
                    password_hash TEXT NOT NULL,
                    role TEXT NOT NULL CHECK(role IN ('admin', 'student', 'owner', 'accountant', 'parent', 'guard', 'mess', 'receptionist', 'maintenance_supervisor', 'housekeeping_manager', 'hr_manager', 'inventory_manager', 'medical_officer', 'transport_manager', 'counselor', 'vendor', 'authority')),
                    full_name TEXT,
                    phone TEXT,
                    student_id TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    is_active INTEGER DEFAULT 1,
                    duty_shift TEXT DEFAULT 'General Shift',
                    address TEXT DEFAULT '—'
                )
            """)
            cursor.execute("INSERT INTO users_temp SELECT id, username, email, password_hash, role, full_name, phone, student_id, created_at, is_active, duty_shift, address FROM users")
            cursor.execute("DROP TABLE users")
            cursor.execute("ALTER TABLE users_temp RENAME TO users")
            cursor.execute("PRAGMA foreign_keys=ON")
    except Exception:
        pass

    # =========================
    # STUDENTS TABLE
    # =========================
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id TEXT NOT NULL UNIQUE,
            name TEXT NOT NULL,
            parent_name TEXT,
            parent_phone TEXT,
            gender TEXT,
            date_of_birth TEXT,
            phone TEXT,
            email TEXT,
            address TEXT,
            course TEXT,
            branch TEXT,
            year INTEGER,
            admission_date TEXT,
            room_number TEXT,
            bed_number INTEGER,
            status TEXT DEFAULT 'Active',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    student_columns = {
        row[1] for row in cursor.execute("PRAGMA table_info(students)").fetchall()
    }
    if "parent_phone" not in student_columns:
        cursor.execute("ALTER TABLE students ADD COLUMN parent_phone TEXT")

    # =========================
    # ROOMS TABLE
    # =========================
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS rooms (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            room_number TEXT NOT NULL UNIQUE,
            floor INTEGER NOT NULL,
            room_type TEXT,
            capacity INTEGER NOT NULL,
            occupied_beds INTEGER DEFAULT 0,
            status TEXT DEFAULT 'Available',
            block TEXT DEFAULT 'Block A'
        )
    """)

    room_columns = {
        row[1] for row in cursor.execute("PRAGMA table_info(rooms)").fetchall()
    }
    if "block" not in room_columns:
        cursor.execute("ALTER TABLE rooms ADD COLUMN block TEXT DEFAULT 'Block A'")

    # =========================
    # ROOM ALLOCATIONS TABLE
    # =========================
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS room_allocations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            room_id INTEGER NOT NULL,
            bed_number INTEGER NOT NULL,
            allocated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            vacated_at TIMESTAMP,

            FOREIGN KEY(student_id)
                REFERENCES students(id),

            FOREIGN KEY(room_id)
                REFERENCES rooms(id)
        )
    """)

    # =========================
    # FEES TABLE
    # =========================
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS fees (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            amount REAL NOT NULL,
            due_date TEXT,
            status TEXT DEFAULT 'Pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY(student_id)
                REFERENCES students(id)
        )
    """)

    # =========================
    # PAYMENTS TABLE
    # =========================
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS payments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fee_id INTEGER NOT NULL,
            amount REAL NOT NULL,
            payment_mode TEXT,
            payment_date TEXT,
            receipt_number TEXT UNIQUE,

            FOREIGN KEY(fee_id)
                REFERENCES fees(id)
        )
    """)

    # Backfill any historical payments missing receipt_number with continuous numbering starting from 10001
    missing_receipts = cursor.execute(
        "SELECT id FROM payments WHERE receipt_number IS NULL OR trim(receipt_number) = '' ORDER BY id ASC"
    ).fetchall()
    if missing_receipts:
        all_rcpts = cursor.execute(
            "SELECT receipt_number FROM payments WHERE receipt_number IS NOT NULL AND trim(receipt_number) != ''"
        ).fetchall()
        max_num = 10000
        for (r,) in all_rcpts:
            m = re.search(r"(\d+)$", str(r).strip())
            if m:
                val = int(m.group(1))
                if val > max_num:
                    max_num = val
        for (pid,) in missing_receipts:
            max_num += 1
            cursor.execute("UPDATE payments SET receipt_number = ? WHERE id = ?", (str(max_num), pid))

    # =========================
    # COMPLAINTS TABLE
    # =========================
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS complaints (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            category TEXT NOT NULL,
            description TEXT NOT NULL,
            priority TEXT DEFAULT 'Medium',
            status TEXT DEFAULT 'Submitted',
            assigned_staff TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            resolved_at TIMESTAMP,
            resolution_remarks TEXT,

            FOREIGN KEY(student_id)
                REFERENCES students(id)
        )
    """)

    # =========================
    # COMPLAINT UPDATES TABLE
    # =========================
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS complaint_updates (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            complaint_id INTEGER NOT NULL,
            status TEXT NOT NULL,
            remarks TEXT,
            updated_by INTEGER,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY(complaint_id)
                REFERENCES complaints(id),

            FOREIGN KEY(updated_by)
                REFERENCES users(id)
        )
    """)

    # =========================
    # ATTENDANCE TABLE
    # =========================
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            entry_time TEXT,
            exit_time TEXT,
            attendance_date TEXT NOT NULL,
            remarks TEXT,

            FOREIGN KEY(student_id)
                REFERENCES students(id)
        )
    """)

    # Backward-compatible additive migration for attendance remarks
    attendance_cols = {
        col[1] for col in cursor.execute("PRAGMA table_info(attendance)").fetchall()
    }
    if "remarks" not in attendance_cols:
        cursor.execute("ALTER TABLE attendance ADD COLUMN remarks TEXT")

    
    # =========================
    # STUDENT LEAVES / HOME PASS TABLE
    # =========================
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS student_leaves (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            leave_type TEXT NOT NULL DEFAULT 'Home Visit',
            start_date TEXT NOT NULL,
            end_date TEXT NOT NULL,
            total_days INTEGER DEFAULT 1,
            reason TEXT NOT NULL,
            destination_address TEXT,
            parent_contact TEXT,
            status TEXT NOT NULL DEFAULT 'Pending',
            departure_time TEXT,
            return_time TEXT,
            approved_by INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY(student_id) REFERENCES students(id),
            FOREIGN KEY(approved_by) REFERENCES users(id)
        )
    """)

    # =========================
    # FEEDBACK TABLE
    # =========================
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,

            room_quality INTEGER
                CHECK(room_quality BETWEEN 1 AND 5),

            cleanliness INTEGER
                CHECK(cleanliness BETWEEN 1 AND 5),

            food_quality INTEGER
                CHECK(food_quality BETWEEN 1 AND 5),

            maintenance INTEGER
                CHECK(maintenance BETWEEN 1 AND 5),

            wifi INTEGER
                CHECK(wifi BETWEEN 1 AND 5),

            security INTEGER
                CHECK(security BETWEEN 1 AND 5),

            hostel_staff INTEGER
                CHECK(hostel_staff BETWEEN 1 AND 5),

            common_facilities INTEGER
                CHECK(common_facilities BETWEEN 1 AND 5),

            overall_experience INTEGER
                CHECK(overall_experience BETWEEN 1 AND 5),

            comments TEXT,
            evaluation_period TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY(student_id)
                REFERENCES students(id)
        )
    """)

    # =========================
    # NOTIFICATIONS TABLE
    # =========================
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS notifications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            message TEXT NOT NULL,
            is_read INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY(user_id)
                REFERENCES users(id)
        )
    """)
    notif_cols = {col[1] for col in cursor.execute("PRAGMA table_info(notifications)").fetchall()}
    if "category" not in notif_cols:
        cursor.execute("ALTER TABLE notifications ADD COLUMN category TEXT DEFAULT 'General'")
    if "priority" not in notif_cols:
        cursor.execute("ALTER TABLE notifications ADD COLUMN priority TEXT DEFAULT 'Normal'")

    # =========================
    # ANNOUNCEMENTS TABLE
    # =========================
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS announcements (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            message TEXT NOT NULL,
            created_by INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY(created_by)
                REFERENCES users(id)
        )
    """)

    # =========================
    # USER SETTINGS TABLE
    # =========================
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS user_settings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL UNIQUE,
            theme TEXT DEFAULT 'light',
            notifications_enabled INTEGER DEFAULT 1,

            FOREIGN KEY(user_id)
                REFERENCES users(id)
        )
    """)

    # =========================
    # SYSTEM SETTINGS TABLE (Institutional Config)
    # =========================
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS system_settings (
            key TEXT PRIMARY KEY,
            value TEXT,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Seed default system settings if table is fresh
    default_system_configs = [
        ("hostel_name", "Hostel ERP Student Living"),
        ("hostel_address", "Knowledge Park Campus, Sector 62, Institutional Area"),
        ("contact_phone", "9876543210"),
        ("contact_email", "admin@hostelerp.edu"),
        ("curfew_time", "22:00"),
        ("academic_year", "2026-2027"),
        ("current_semester", "Semester 4 (Spring 2027)"),
    ]
    for key, val in default_system_configs:
        cursor.execute("INSERT OR IGNORE INTO system_settings (key, value) VALUES (?, ?)", (key, val))

    # =========================
    # AUDIT LOG TABLE
    # =========================
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS audit_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            action TEXT NOT NULL,
            module TEXT,
            record_id INTEGER,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY(user_id)
                REFERENCES users(id)
        )
    """)
    audit_cols = {col[1] for col in cursor.execute("PRAGMA table_info(audit_log)").fetchall()}
    if "details" not in audit_cols:
        cursor.execute("ALTER TABLE audit_log ADD COLUMN details TEXT DEFAULT ''")
    if "ip_address" not in audit_cols:
        cursor.execute("ALTER TABLE audit_log ADD COLUMN ip_address TEXT DEFAULT '127.0.0.1'")

    # =========================
    # VISITOR LOGS TABLE (Main Gate Security Checkpost)
    # =========================
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS visitor_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            visitor_name TEXT NOT NULL,
            visitor_phone TEXT,
            purpose TEXT NOT NULL,
            student_id INTEGER,
            student_code TEXT,
            vehicle_number TEXT,
            entry_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            exit_time TIMESTAMP,
            id_proof_type TEXT DEFAULT 'Aadhaar / ID',
            gate_number TEXT DEFAULT 'Gate 1 (Main Gate)',
            guard_id INTEGER,
            status TEXT DEFAULT 'Inside Campus',
            remarks TEXT,
            FOREIGN KEY(student_id) REFERENCES students(id),
            FOREIGN KEY(guard_id) REFERENCES users(id)
        )
    ''')

    # =========================
    # SECURITY INCIDENTS & SHIFT HANDOVERS
    # =========================
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS security_incidents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            incident_type TEXT NOT NULL,
            description TEXT NOT NULL,
            student_code TEXT,
            severity TEXT DEFAULT 'Medium',
            guard_id INTEGER,
            guard_name TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            status TEXT DEFAULT 'Open',
            resolution_notes TEXT,
            FOREIGN KEY(guard_id) REFERENCES users(id)
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS shift_handover_notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            guard_id INTEGER,
            guard_name TEXT,
            shift_name TEXT,
            note_text TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(guard_id) REFERENCES users(id)
        )
    ''')

    # =========================
    # HOSTEL EXPENSES TABLE (For Owner Financial Governance)
    # =========================
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS hostel_expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category TEXT NOT NULL,
            title TEXT NOT NULL,
            amount REAL NOT NULL,
            expense_date TEXT NOT NULL,
            paid_to TEXT,
            payment_mode TEXT DEFAULT 'Bank Transfer',
            notes TEXT,
            created_by INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY(created_by)
                REFERENCES users(id)
        )
    ''')

    # =========================
    # FACILITY MAINTENANCE TABLE (Work Orders & Asset Management)
    # =========================
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS facility_maintenance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ticket_id TEXT NOT NULL,
            facility_name TEXT NOT NULL,
            issue_description TEXT NOT NULL,
            category TEXT NOT NULL,
            priority TEXT NOT NULL DEFAULT 'Medium',
            assigned_vendor TEXT,
            estimated_cost REAL DEFAULT 0.0,
            target_date TEXT,
            status TEXT NOT NULL DEFAULT 'In Progress',
            created_by INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            resolved_at TIMESTAMP,

            FOREIGN KEY(created_by)
                REFERENCES users(id)
        )
    ''')

    # =========================
    # MESS MENU TABLE
    # =========================
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS mess_menu (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            day_of_week TEXT NOT NULL UNIQUE,
            breakfast TEXT NOT NULL,
            lunch TEXT NOT NULL,
            snacks TEXT NOT NULL,
            dinner TEXT NOT NULL,
            updated_by INTEGER,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY(updated_by)
                REFERENCES users(id)
        )
    ''')

    cursor.execute("SELECT COUNT(*) FROM mess_menu")
    if cursor.fetchone()[0] == 0:
        default_menu = [
            ("Monday", "Aloo Paratha, Curd, Pickle, Tea / Coffee", "Dal Makhani, Rice, Roti, Seasonal Veg, Salad", "Samosa, Green Chutney, Masala Chai", "Paneer Butter Masala, Roti, Jeera Rice, Gulab Jamun"),
            ("Tuesday", "Idli Sambhar, Coconut Chutney, Tea", "Rajma Masala, Steamed Rice, Roti, Boondi Raita", "Veg Sandwich, Tea", "Mix Veg Curry, Dal Tadka, Roti, Rice, Kheer"),
            ("Wednesday", "Poha, Boiled Egg / Sprouts, Tea", "Chole Bhature / Rice, Kadhi Pakora, Salad", "Biscuits, Tea / Milk", "Butter Chicken / Shahi Paneer, Naan, Rice"),
            ("Thursday", "Uttapam, Sambhar, Green Chutney", "Dal Fry, Jeera Aloo, Roti, Rice, Curd", "Patties, Hot Coffee", "Egg Curry / Malai Kofta, Roti, Rice, Halwa"),
            ("Friday", "Puri Bhaji, Banana, Tea / Coffee", "Veg Biryani, Mirchi Salan, Raita, Papad", "Bread Pakora, Tea", "Dal Tadka, Bhindi Masala, Roti, Pulao, Custard"),
            ("Saturday", "Methi Thepla, Pickle, Curd, Tea", "Khichdi, Kadhi, Aloo Chokha, Papad", "Maggi Noodles, Coffee", "Palak Paneer, Phulka, Steamed Rice, Sweet"),
            ("Sunday", "Masala Dosa, Sambhar, Chutney", "Special Veg Thali / Chicken Curry, Pulao, Roti", "Cake, Masala Tea", "Matar Paneer, Tandoori Roti, Veg Pulao, Ice Cream"),
        ]
        cursor.executemany('''
            INSERT OR IGNORE INTO mess_menu (day_of_week, breakfast, lunch, snacks, dinner)
            VALUES (?, ?, ?, ?, ?)
        ''', default_menu)

    # =========================
    # MESS INVENTORY TABLE
    # =========================
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS mess_inventory (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_name TEXT NOT NULL,
            category TEXT DEFAULT 'Groceries',
            current_stock REAL NOT NULL DEFAULT 0.0,
            unit TEXT NOT NULL DEFAULT 'kg',
            min_threshold REAL NOT NULL DEFAULT 10.0,
            cost_per_unit REAL DEFAULT 0.0,
            supplier_name TEXT DEFAULT 'Kisan Mandi Traders',
            last_restocked TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            status TEXT DEFAULT 'In Stock',
            remarks TEXT
        )
    ''')

    cursor.execute("SELECT COUNT(*) FROM mess_inventory")
    if cursor.fetchone()[0] == 0:
        default_inventory = [
            ("Basmati Rice (Rozana)", "Grains & Cereals", 120.0, "kg", 30.0, 65.0, "Kisan Mandi Traders", "High quality long-grain rice"),
            ("Sharbati Wheat Flour (Atta)", "Grains & Cereals", 150.0, "kg", 40.0, 38.0, "Kisan Mandi Traders", "Fresh chakki atta for daily phulkas"),
            ("Toor / Arhar Dal", "Pulses & Lentils", 45.0, "kg", 15.0, 140.0, "Patanjali Agro Store", "Protein rich polished pulses"),
            ("Mustard Cooking Oil", "Oils & Ghee", 35.0, "Ltr", 10.0, 135.0, "Fortune Oils Agency", "Pure cold pressed edible oil"),
            ("Fresh Cow Milk (Daily Supply)", "Dairy & Eggs", 30.0, "Ltr", 10.0, 56.0, "Aanchal Dairy Booth", "Daily morning & evening delivery"),
            ("Fresh Dairy Paneer", "Dairy & Eggs", 15.0, "kg", 5.0, 320.0, "Aanchal Dairy Booth", "Special dinner curry supply"),
            ("Seasonal Potatoes & Onions", "Vegetables", 85.0, "kg", 25.0, 24.0, "Subzi Mandi Wholesale", "Weekly bulk fresh veggies"),
            ("Commercial LPG Cylinders (19kg)", "Kitchen Fuel", 4.0, "Cylinders", 2.0, 1850.0, "Indane Gas Agency", "Continuous kitchen fuel stock"),
        ]
        cursor.executemany('''
            INSERT INTO mess_inventory (item_name, category, current_stock, unit, min_threshold, cost_per_unit, supplier_name, remarks)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', default_inventory)

    # =========================
    # MESS FEEDBACK TABLE
    # =========================
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS mess_feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id TEXT NOT NULL,
            student_name TEXT NOT NULL,
            meal_type TEXT NOT NULL,
            rating REAL NOT NULL,
            comment TEXT,
            meal_date DATE DEFAULT (date('now')),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            status TEXT DEFAULT 'Reviewed',
            action_taken TEXT
        )
    ''')

    cursor.execute("SELECT COUNT(*) FROM mess_feedback")
    if cursor.fetchone()[0] == 0:
        cursor.execute('''
            INSERT INTO mess_feedback (student_id, student_name, meal_type, rating, comment, meal_date, action_taken)
            VALUES 
            ('STU005', 'HARSHIT SINGH DOBAL', 'Dinner', 5.0, 'Paneer butter masala and gulab jamun on Monday dinner was delicious!', date('now', '-1 day'), 'Kitchen head acknowledged'),
            ('STU006', 'Karan Das', 'Breakfast', 4.5, 'Breakfast poha and sprouted salad is very fresh and light.', date('now', '-2 days'), 'Regular breakfast standard maintained'),
            ('STU009', 'Piyush Bhatt', 'Lunch', 4.5, 'Rajma chawal on Tuesday lunch is the best meal of the week.', date('now', '-3 days'), 'Chef complimented'),
            ('STU010', 'Dheeraj Khetwal', 'Lunch', 3.5, 'Please increase curd quantity in Friday lunch veg biryani.', date('now', '-4 days'), 'Curd serving size increased')
        ''')

    # =========================
    # MESS SPECIAL DIETS TABLE
    # =========================
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS mess_special_diets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id TEXT NOT NULL,
            student_name TEXT NOT NULL,
            room_number TEXT,
            diet_type TEXT NOT NULL,
            reason TEXT,
            start_date DATE NOT NULL,
            end_date DATE NOT NULL,
            status TEXT DEFAULT 'Active',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    cursor.execute("SELECT COUNT(*) FROM mess_special_diets")
    if cursor.fetchone()[0] == 0:
        cursor.execute('''
            INSERT INTO mess_special_diets (student_id, student_name, room_number, diet_type, reason, start_date, end_date)
            VALUES 
            ('STU005', 'HARSHIT SINGH DOBAL', '106', 'Vrat / Fasting Thali', 'Ekadashi ritual fast - sabudana khichdi, fruits, boiled potatoes with sendha namak', date('now', '-1 day'), date('now', '+2 days')),
            ('STU008', 'Farhan Al Ameen', '105', 'Mild Spice Diet', 'Doctor advice for mild stomach upset - boiled khichdi and curd', date('now', '-2 days'), date('now', '+3 days'))
        ''')

    # =========================
    # MESS STAFF SHIFTS TABLE
    # =========================
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS mess_staff_shifts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            staff_name TEXT NOT NULL,
            role_title TEXT NOT NULL,
            duty_shift TEXT NOT NULL,
            phone TEXT,
            status TEXT DEFAULT 'On Duty'
        )
    ''')

    # =========================
    # RECEPTION & COURIER PARCELS
    # =========================
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS courier_parcels (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tracking_number TEXT NOT NULL UNIQUE,
            recipient_student_id INTEGER,
            recipient_name TEXT NOT NULL,
            recipient_room TEXT,
            courier_company TEXT NOT NULL,
            arrival_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            collected_at TIMESTAMP,
            status TEXT DEFAULT 'Pending' CHECK(status IN ('Pending', 'Collected', 'Returned')),
            received_by_staff_id INTEGER,
            notes TEXT,
            FOREIGN KEY(recipient_student_id) REFERENCES students(id) ON DELETE SET NULL,
            FOREIGN KEY(received_by_staff_id) REFERENCES users(id) ON DELETE SET NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS visitor_appointments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            visitor_name TEXT NOT NULL,
            visitor_phone TEXT NOT NULL,
            host_staff_id INTEGER,
            host_name TEXT NOT NULL,
            appointment_date TEXT NOT NULL,
            appointment_time TEXT NOT NULL,
            purpose TEXT NOT NULL,
            status TEXT DEFAULT 'Scheduled' CHECK(status IN ('Scheduled', 'Completed', 'Cancelled')),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(host_staff_id) REFERENCES users(id) ON DELETE SET NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS guest_enquiries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            enquirer_name TEXT NOT NULL,
            contact_number TEXT NOT NULL,
            email TEXT,
            subject TEXT NOT NULL,
            details TEXT,
            status TEXT DEFAULT 'Open' CHECK(status IN ('Open', 'Answered', 'Closed')),
            handled_by_staff_id INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(handled_by_staff_id) REFERENCES users(id) ON DELETE SET NULL
        )
    """)

    # =========================
    # TECHNICIANS & MAINTENANCE EXPANSION
    # =========================
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS technicians (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            trade TEXT NOT NULL,
            phone TEXT NOT NULL,
            availability_status TEXT DEFAULT 'Available' CHECK(availability_status IN ('Available', 'Busy', 'On Leave')),
            is_active INTEGER DEFAULT 1
        )
    """)

    maint_cols = {row[1] for row in cursor.execute("PRAGMA table_info(facility_maintenance)").fetchall()}
    if "assigned_technician_id" not in maint_cols:
        cursor.execute("ALTER TABLE facility_maintenance ADD COLUMN assigned_technician_id INTEGER REFERENCES technicians(id)")
    if "actual_cost" not in maint_cols:
        cursor.execute("ALTER TABLE facility_maintenance ADD COLUMN actual_cost REAL DEFAULT 0.0")
    if "resolution_notes" not in maint_cols:
        cursor.execute("ALTER TABLE facility_maintenance ADD COLUMN resolution_notes TEXT")

    # =========================
    # HOUSEKEEPING TASKS & INSPECTIONS
    # =========================
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS housekeeping_tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            area_name TEXT NOT NULL,
            task_type TEXT NOT NULL,
            assigned_staff_id INTEGER,
            assigned_staff_name TEXT NOT NULL,
            scheduled_date TEXT NOT NULL,
            scheduled_time TEXT,
            status TEXT DEFAULT 'Scheduled' CHECK(status IN ('Scheduled', 'In Progress', 'Completed', 'Verified')),
            inspection_rating INTEGER DEFAULT 0 CHECK(inspection_rating >= 0 AND inspection_rating <= 5),
            inspector_notes TEXT,
            completed_at TIMESTAMP,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(assigned_staff_id) REFERENCES users(id) ON DELETE SET NULL
        )
    """)

    # =========================
    # HR STAFF PROFILES, LEAVES & ATTENDANCE
    # =========================
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS staff_profiles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL UNIQUE,
            employee_id TEXT NOT NULL UNIQUE,
            department TEXT NOT NULL,
            designation TEXT NOT NULL,
            salary_amount REAL DEFAULT 0.0,
            joining_date TEXT NOT NULL,
            emergency_contact TEXT,
            performance_score REAL DEFAULT 4.0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS staff_leaves (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            staff_id INTEGER NOT NULL,
            leave_type TEXT NOT NULL CHECK(leave_type IN ('Casual Leave', 'Sick Leave', 'Emergency Leave', 'Earned Leave')),
            start_date TEXT NOT NULL,
            end_date TEXT NOT NULL,
            total_days INTEGER NOT NULL DEFAULT 1,
            reason TEXT NOT NULL,
            status TEXT DEFAULT 'Pending' CHECK(status IN ('Pending', 'Approved', 'Rejected')),
            approved_by_id INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(staff_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY(approved_by_id) REFERENCES users(id) ON DELETE SET NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS staff_attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            staff_id INTEGER NOT NULL,
            attendance_date TEXT NOT NULL,
            check_in_time TEXT,
            check_out_time TEXT,
            status TEXT DEFAULT 'Present' CHECK(status IN ('Present', 'Absent', 'Half Day', 'On Leave')),
            notes TEXT,
            FOREIGN KEY(staff_id) REFERENCES users(id) ON DELETE CASCADE,
            UNIQUE(staff_id, attendance_date)
        )
    """)

    # =========================
    # INVENTORY & PURCHASING (Separated PO and PO items)
    # =========================
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS inventory_categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category_name TEXT NOT NULL UNIQUE
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS vendors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            vendor_name TEXT NOT NULL UNIQUE,
            contact_person TEXT,
            phone TEXT NOT NULL,
            email TEXT,
            address TEXT,
            tax_id TEXT,
            category TEXT,
            rating REAL DEFAULT 5.0,
            is_active INTEGER DEFAULT 1
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS inventory_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_code TEXT NOT NULL UNIQUE,
            item_name TEXT NOT NULL,
            category_id INTEGER,
            unit TEXT NOT NULL DEFAULT 'Units',
            quantity_on_hand REAL NOT NULL DEFAULT 0,
            min_threshold REAL NOT NULL DEFAULT 5,
            unit_cost REAL DEFAULT 0.0,
            preferred_vendor_id INTEGER,
            location TEXT,
            last_restocked_date TEXT,
            FOREIGN KEY(category_id) REFERENCES inventory_categories(id) ON DELETE SET NULL,
            FOREIGN KEY(preferred_vendor_id) REFERENCES vendors(id) ON DELETE SET NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS inventory_transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_id INTEGER NOT NULL,
            transaction_type TEXT NOT NULL CHECK(transaction_type IN ('Inward / Restock', 'Issued / Outward', 'Return / Replacement', 'Damaged / Write-off')),
            quantity REAL NOT NULL,
            issued_to_user_id INTEGER,
            issued_to_name TEXT,
            department TEXT,
            notes TEXT,
            transaction_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(item_id) REFERENCES inventory_items(id) ON DELETE CASCADE,
            FOREIGN KEY(issued_to_user_id) REFERENCES users(id) ON DELETE SET NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS purchase_orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            po_number TEXT NOT NULL UNIQUE,
            vendor_id INTEGER NOT NULL,
            order_date TEXT NOT NULL,
            delivery_expected_date TEXT,
            total_amount REAL DEFAULT 0.0,
            status TEXT DEFAULT 'Draft' CHECK(status IN ('Draft', 'Issued', 'Partially Received', 'Completed', 'Cancelled')),
            created_by_user_id INTEGER,
            notes TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(vendor_id) REFERENCES vendors(id) ON DELETE CASCADE,
            FOREIGN KEY(created_by_user_id) REFERENCES users(id) ON DELETE SET NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS purchase_order_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            po_id INTEGER NOT NULL,
            item_id INTEGER,
            item_description TEXT NOT NULL,
            quantity_ordered REAL NOT NULL,
            quantity_received REAL DEFAULT 0,
            unit_price REAL NOT NULL,
            subtotal REAL NOT NULL,
            FOREIGN KEY(po_id) REFERENCES purchase_orders(id) ON DELETE CASCADE,
            FOREIGN KEY(item_id) REFERENCES inventory_items(id) ON DELETE SET NULL
        )
    """)

    # =========================
    # MEDICAL OFFICER MODULE
    # =========================
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS medical_consultations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            doctor_id INTEGER NOT NULL,
            consultation_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            symptoms TEXT NOT NULL,
            diagnosis TEXT NOT NULL,
            prescription TEXT NOT NULL,
            is_emergency INTEGER DEFAULT 0,
            doctor_confidential_notes TEXT,
            follow_up_date TEXT,
            FOREIGN KEY(student_id) REFERENCES students(id) ON DELETE CASCADE,
            FOREIGN KEY(doctor_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)

    # =========================
    # TRANSPORT MANAGER MODULE
    # =========================
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS transport_vehicles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            registration_number TEXT NOT NULL UNIQUE,
            vehicle_model TEXT NOT NULL,
            capacity INTEGER NOT NULL,
            fuel_type TEXT DEFAULT 'Diesel',
            status TEXT DEFAULT 'Active' CHECK(status IN ('Active', 'Maintenance', 'Inactive'))
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS transport_drivers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            driver_name TEXT NOT NULL,
            license_number TEXT NOT NULL UNIQUE,
            phone TEXT NOT NULL,
            assigned_vehicle_id INTEGER,
            is_active INTEGER DEFAULT 1,
            FOREIGN KEY(assigned_vehicle_id) REFERENCES transport_vehicles(id) ON DELETE SET NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS transport_trips (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            vehicle_id INTEGER NOT NULL,
            driver_id INTEGER NOT NULL,
            route_name TEXT NOT NULL,
            purpose TEXT NOT NULL,
            departure_time TIMESTAMP NOT NULL,
            return_time TIMESTAMP,
            passengers_count INTEGER DEFAULT 0,
            fuel_expense REAL DEFAULT 0.0,
            status TEXT DEFAULT 'Scheduled' CHECK(status IN ('Scheduled', 'In Transit', 'Completed', 'Cancelled')),
            FOREIGN KEY(vehicle_id) REFERENCES transport_vehicles(id) ON DELETE CASCADE,
            FOREIGN KEY(driver_id) REFERENCES transport_drivers(id) ON DELETE CASCADE
        )
    """)

    # =========================
    # STUDENT COUNSELOR MODULE
    # =========================
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS counseling_sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            counselor_id INTEGER NOT NULL,
            session_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            session_type TEXT NOT NULL CHECK(session_type IN ('Academic Stress', 'Personal / Family', 'Hostel Adjustment', 'Career Guidance', 'General Wellbeing')),
            urgency_level TEXT DEFAULT 'Normal' CHECK(urgency_level IN ('Normal', 'High', 'Critical')),
            confidential_summary TEXT NOT NULL,
            action_plan TEXT,
            next_appointment TEXT,
            status TEXT DEFAULT 'Active' CHECK(status IN ('Active', 'Follow-up Required', 'Resolved', 'Closed')),
            FOREIGN KEY(student_id) REFERENCES students(id) ON DELETE CASCADE,
            FOREIGN KEY(counselor_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)

    # =========================
    # REGULATORY COMPLIANCE MODULE
    # =========================
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS regulatory_compliances (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            document_title TEXT NOT NULL,
            issuing_authority TEXT NOT NULL,
            certificate_number TEXT NOT NULL UNIQUE,
            issue_date TEXT NOT NULL,
            expiry_date TEXT NOT NULL,
            status TEXT DEFAULT 'Valid' CHECK(status IN ('Valid', 'Under Renewal', 'Expired')),
            inspection_officer TEXT,
            public_notes TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # =========================
    # EMERGENCY SERVICES DIRECTORY
    # =========================
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS emergency_directory (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            service_type TEXT NOT NULL,
            agency_name TEXT NOT NULL,
            hotline_number TEXT NOT NULL,
            alternate_number TEXT,
            officer_in_charge TEXT,
            distance_km REAL,
            priority_order INTEGER DEFAULT 1
        )
    """)

    cursor.execute("SELECT COUNT(*) FROM mess_staff_shifts")
    if cursor.fetchone()[0] == 0:
        default_staff = [
            ("Suresh Rawat", "Head Chef & Kitchen Manager", "Morning & Evening Prep", "9876543220", "On Duty"),
            ("Manoj Negi", "Curry & Roti Master Chef", "Morning Shift (06:00 - 14:00)", "9876543221", "On Duty"),
            ("Bhuwan Joshi", "Pantry & Dishwashing Supervisor", "Full Day Shift (07:00 - 21:00)", "9876543222", "On Duty"),
            ("Vinod Kumar", "Evening Snacks & Dinner Specialist", "Evening Shift (14:00 - 22:00)", "9876543223", "On Duty"),
        ]
        cursor.executemany('''
            INSERT INTO mess_staff_shifts (staff_name, role_title, duty_shift, phone, status)
            VALUES (?, ?, ?, ?, ?)
        ''', default_staff)

    if "qa-" not in str(DATABASE_PATH).lower():
        cursor.execute("SELECT COUNT(*) FROM users WHERE role = 'owner'")
        if cursor.fetchone()[0] == 0:
            from utils.security import hash_password
            cursor.execute('''
                INSERT OR IGNORE INTO users (username, email, password_hash, role, full_name, phone, is_active)
                VALUES ('owner', 'owner@hostelhub.com', ?, 'owner', 'Rajesh Sharma (Hostel Owner)', '9876543210', 1)
            ''', (hash_password('owner123'),))
        cursor.execute("SELECT COUNT(*) FROM users WHERE role = 'accountant'")
        if cursor.fetchone()[0] == 0:
            from utils.security import hash_password
            cursor.execute('''
                INSERT OR IGNORE INTO users (username, email, password_hash, role, full_name, phone, is_active)
                VALUES ('accountant', 'accountant@hostelhub.com', ?, 'accountant', 'Ramesh Verma (Hostel Accountant)', '9876543212', 1)
            ''', (hash_password('accountant123'),))
        cursor.execute("SELECT COUNT(*) FROM users WHERE role = 'parent'")
        if cursor.fetchone()[0] == 0:
            from utils.security import hash_password
            cursor.execute('''
                INSERT OR IGNORE INTO users (username, email, password_hash, role, full_name, phone, student_id, is_active)
                VALUES ('parent', 'parent@hostelhub.com', ?, 'parent', 'Bhupal Singh Dobal (Parent)', '9871234567', 'STU005', 1)
            ''', (hash_password('parent123'),))
        cursor.execute("SELECT COUNT(*) FROM users WHERE role = 'guard'")
        if cursor.fetchone()[0] < 2:
            from utils.security import hash_password
            pw = hash_password('guard123')
            cursor.execute('''
                INSERT OR IGNORE INTO users (username, email, password_hash, role, full_name, phone, duty_shift, address, is_active)
                VALUES 
                ('guard', 'guard@hostelhub.com', ?, 'guard', 'Ram Singh (Main Gate Security)', '9876543299', 'Day Shift (Gate 1)', 'Main Gate Security Checkpost', 1),
                ('guard2', 'guard2@hostelhub.com', ?, 'guard', 'Shyam Lal (Night Shift Security)', '9876543298', 'Night Shift (Gate 1)', 'Main Gate Security Checkpost', 1),
                ('guard3', 'guard3@hostelhub.com', ?, 'guard', 'Mahendra Pal (Gate 2 Security)', '9876543297', 'Rotational Shift (Gate 2)', 'Gate 2 Checkpost', 1)
            ''', (pw, pw, pw))
        cursor.execute("SELECT COUNT(*) FROM users WHERE role = 'mess'")
        if cursor.fetchone()[0] == 0:
            from utils.security import hash_password
            cursor.execute('''
                INSERT OR IGNORE INTO users (username, email, password_hash, role, full_name, phone, address, is_active)
                VALUES ('mess', 'mess@hostelhub.com', ?, 'mess', 'Suresh Rawat (Mess Manager & Head Chef)', '9876543220', 'Hostel Central Kitchen & Dining Desk', 1)
            ''', (hash_password('mess123'),))
        cursor.execute("SELECT COUNT(*) FROM visitor_logs")
        if cursor.fetchone()[0] == 0:
            cursor.execute('''
                INSERT INTO visitor_logs (visitor_name, visitor_phone, purpose, student_code, vehicle_number, entry_time, exit_time, id_proof_type, gate_number, status, remarks)
                VALUES
                ('Sunil Sharma', '9876511111', 'Parent Visit / Meeting Ward', 'STU005', 'UK-04-AB-1234', datetime('now', '-2 hours'), datetime('now', '-30 minutes'), 'Aadhaar Card', 'Gate 1 (Main Gate)', 'Exited', 'Met student in visitor lounge'),
                ('Amazon Delivery Agent', '9811122233', 'Courier & Parcel Delivery', 'STU006', 'UK-04-E-5678', datetime('now', '-45 minutes'), datetime('now', '-35 minutes'), 'Company ID', 'Gate 1 (Main Gate)', 'Exited', 'Delivered books parcel'),
                ('Mahesh Verma (Guardian)', '9822233344', 'Family Visit & Fee Discussion', 'STU007', 'DL-3C-9988', datetime('now', '-25 minutes'), NULL, 'Driving License', 'Gate 1 (Main Gate)', 'Inside Campus', 'Currently at Warden Office')
            ''')
        cursor.execute("SELECT COUNT(*) FROM hostel_expenses")
        if cursor.fetchone()[0] == 0:
            cursor.execute('''
                INSERT INTO hostel_expenses (category, title, amount, expense_date, paid_to, payment_mode, notes)
                VALUES 
                ('Mess & Dining', 'Monthly Ration & Groceries Bulk Supply', 65000, date('now', '-15 days'), 'Kisan Mandi Traders', 'Bank Transfer', 'Grains, oil, vegetables for mess'),
                ('Electricity & Water', 'State Electricity Board Commercial Bill', 32400, date('now', '-10 days'), 'Uttarakhand Power Corp', 'Online NetBanking', 'Hostel Wing A & B meter'),
                ('Staff Salaries', 'Warden & Security Staff Monthly Honorarium', 45000, date('now', '-5 days'), 'Hostel Staff Accounts', 'Direct Deposit', 'Warden, 2 Night Guards, Cleaning staff'),
                ('Maintenance & Repairs', 'Plumbing Valve Replacements & Geyser Service', 12800, date('now', '-2 days'), 'Haldwani Sanitary Works', 'UPI', 'Floor 1 & 2 bathroom plumbing fixes'),
                ('Internet & IT', 'High-Speed Commercial Fiber Leased Line (500 Mbps)', 8500, date('now', '-1 day'), 'BSNL Commercial Broadband', 'UPI', 'Wi-Fi mesh access points renewal')
            ''')

        cursor.execute("SELECT COUNT(*) FROM facility_maintenance")
        if cursor.fetchone()[0] == 0:
            cursor.execute('''
                INSERT INTO facility_maintenance (ticket_id, facility_name, issue_description, category, priority, assigned_vendor, estimated_cost, target_date, status)
                VALUES
                ('MNT-101', 'Floor 1 & 2 Solar Geysers', 'Thermostat sensor calibration and heating coil descaling', 'Plumbing & Heating', 'High', 'Haldwani Sanitary Works', 2400, date('now', '-8 days'), 'Completed'),
                ('MNT-102', 'Hostel Wing B Corridors', 'Emergency exit LED fixture replacement and motion sensor wiring', 'Electrical', 'Medium', 'Sharma Electricals', 1200, date('now', '-4 days'), 'Completed'),
                ('MNT-103', 'Commercial RO Drinking Water Plant', '500 LPH multi-stage sediment and carbon filter replacement', 'RO & Water', 'High', 'AquaPur Tech', 3800, date('now', '+2 days'), 'In Progress'),
                ('MNT-104', 'Student Room 104', 'Window latch adjustment, mosquito mesh tightening, and door lock check', 'Carpentry', 'Routine', 'City Caretaker Services', 650, date('now', '+5 days'), 'Scheduled'),
                ('MNT-105', 'Campus Corridors & Mess Hall', 'Dry powder ABC fire extinguishers annual hydrostatic inspection', 'Safety', 'Urgent', 'SafeShield India Corp', 4500, date('now', '+7 days'), 'Scheduled')
            ''')

        cursor.execute("SELECT COUNT(*) FROM student_leaves")
        if cursor.fetchone()[0] == 0:
            cursor.execute("SELECT id, student_id FROM students WHERE student_id IN ('STU005', 'STU006', 'STU007')")
            st_map = {row[1]: row[0] for row in cursor.fetchall()}
            if st_map:
                if 'STU006' in st_map:
                    cursor.execute("""
                        INSERT INTO student_leaves (student_id, leave_type, start_date, end_date, total_days, reason, destination_address, parent_contact, status, departure_time)
                        VALUES (?, 'Home Visit', date('now', '-2 days'), date('now', '+3 days'), 5, 'Family festival and hometown visit', 'Bareilly, UP', '9876500001', 'On Leave', datetime('now', '-2 days', '+10 hours'))
                    """, (st_map['STU006'],))
                if 'STU005' in st_map:
                    cursor.execute("""
                        INSERT INTO student_leaves (student_id, leave_type, start_date, end_date, total_days, reason, destination_address, parent_contact, status, departure_time, return_time)
                        VALUES (?, 'Medical Leave', date('now', '-6 days'), date('now', '-2 days'), 4, 'Viral fever recovery at home', 'Dehradun, UK', '9876500002', 'Returned', datetime('now', '-6 days'), datetime('now', '-2 days'))
                    """, (st_map['STU005'],))
                if 'STU007' in st_map:
                    cursor.execute("""
                        INSERT INTO student_leaves (student_id, leave_type, start_date, end_date, total_days, reason, destination_address, parent_contact, status)
                        VALUES (?, 'Home Visit', date('now', '+2 days'), date('now', '+6 days'), 4, 'Sister wedding ceremony', 'Haldwani, UK', '9876500003', 'Pending')
                    """, (st_map['STU007'],))

        cursor.execute("SELECT COUNT(*) FROM security_incidents")
        if cursor.fetchone()[0] == 0:
            cursor.execute("""
                INSERT INTO security_incidents (incident_type, description, student_code, severity, guard_name, status, resolution_notes)
                VALUES
                ('Late Curfew Return', 'Student returned past 21:00 hrs due to late coaching class. Warden notified.', 'STU005', 'Low', 'Shyam Lal (Night Shift)', 'Resolved', 'Permitted entry with late register sign-off.'),
                ('Unregistered Courier', 'Delivery agent attempted to enter residential wing without hostel badge. Parcel kept at checkpost desk.', 'STU006', 'Medium', 'Ram Singh (Main Gate)', 'Resolved', 'Parcel handed over to resident at reception.'),
                ('Perimeter Sensor Check', 'Routine infrared motion perimeter barrier inspection completed.', NULL, 'Routine', 'Mahendra Pal (Gate 2)', 'Closed', 'All boundary floodlights and sensors active.')
            """)

        cursor.execute("SELECT COUNT(*) FROM shift_handover_notes")
        if cursor.fetchone()[0] == 0:
            cursor.execute("""
                INSERT INTO shift_handover_notes (guard_name, shift_name, note_text)
                VALUES
                ('Ram Singh', 'Day Shift (Gate 1)', 'Main Gate boom barrier hydraulic oil topped up. Water tanker delivery expected around 17:00 hrs.'),
                ('Shyam Lal', 'Night Shift (Gate 1)', 'Curfew locked at 21:00 hrs. All 10 registered hostel students accounted inside campus.')
            """)

        # Seed new stakeholders
        from utils.security import hash_password
        new_users_seed = [
            ('receptionist', 'receptionist@hostelhub.com', 'receptionist', 'Pooja Negi (Hostel Front Desk)', '9876543230', 'Morning Front Desk (08:00 - 16:00)', 'Reception Desk'),
            ('maint_supervisor', 'maint@hostelhub.com', 'maintenance_supervisor', 'Anil Bisht (Maintenance Supervisor)', '9876543231', 'General Shift', 'Maintenance Office'),
            ('housekeeping', 'housekeeping@hostelhub.com', 'housekeeping_manager', 'Geeta Devi (Housekeeping Supervisor)', '9876543232', 'Morning Shift (07:00 - 15:00)', 'Hostel Facility Wing'),
            ('hr_manager', 'hr@hostelhub.com', 'hr_manager', 'Vikram Sethi (HR & Staff Operations)', '9876543233', 'General Shift (09:00 - 18:00)', 'Administrative Block Room 102'),
            ('inventory', 'inventory@hostelhub.com', 'inventory_manager', 'Manish Rawat (Store & Inventory Manager)', '9876543234', 'General Shift', 'Central Inventory Stores'),
            ('doctor', 'doctor@hostelhub.com', 'medical_officer', 'Dr. Neha Pant (Hostel Medical Officer)', '9876543235', 'Clinic Hours (16:00 - 19:00)', 'Campus Health Center'),
            ('transport', 'transport@hostelhub.com', 'transport_manager', 'Harish Chandra (Transport Manager)', '9876543236', 'General Shift', 'Hostel Transport Cell'),
            ('counselor', 'counselor@hostelhub.com', 'counselor', 'Sunita Joshi (Student Welfare Counselor)', '9876543237', 'Afternoon Shift (14:00 - 18:00)', 'Counseling Cabin 2'),
            ('vendor', 'vendor@hostelhub.com', 'vendor', 'Haldwani Sanitary Works (Vendor Partner)', '9876543238', 'Business Hours', 'Nainital Road, Haldwani'),
            ('inspector', 'inspector@hostelhub.com', 'authority', 'District Fire & Safety Inspectorate (Regulator)', '9876543239', 'Official Inspection Duty', 'District Administration Centre')
        ]
        for uname, uemail, urole, ufn, uph, ushift, uaddr in new_users_seed:
            cursor.execute("SELECT COUNT(*) FROM users WHERE username = ?", (uname,))
            if cursor.fetchone()[0] == 0:
                pw = hash_password(uname + '123' if uname != 'maint_supervisor' else 'maint123')
                cursor.execute("""
                    INSERT OR IGNORE INTO users (username, email, password_hash, role, full_name, phone, duty_shift, address, is_active)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, 1)
                """, (uname, uemail, pw, urole, ufn, uph, ushift, uaddr))

        # Seed Technicians
        cursor.execute("SELECT COUNT(*) FROM technicians")
        if cursor.fetchone()[0] == 0:
            cursor.executemany("""
                INSERT INTO technicians (name, trade, phone, availability_status, is_active)
                VALUES (?, ?, ?, ?, 1)
            """, [
                ('Rajesh Kumar', 'Plumbing & Heating', '9876550001', 'Available'),
                ('Mukesh Sharma', 'Electrical & Wiring', '9876550002', 'Available'),
                ('Dinesh Carpenter', 'Carpentry & Furniture', '9876550003', 'Available'),
                ('Sanjay FireTech', 'Fire & Safety Systems', '9876550004', 'Available')
            ])

        # Seed Vendors
        cursor.execute("SELECT COUNT(*) FROM vendors")
        if cursor.fetchone()[0] == 0:
            cursor.executemany("""
                INSERT INTO vendors (vendor_name, contact_person, phone, email, address, tax_id, category, rating, is_active)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, 1)
            """, [
                ('Haldwani Sanitary Works', 'Rakesh Joshi', '9876543238', 'vendor@haldwanisanitary.com', 'Nainital Road, Haldwani', '05AAAAA0000A1Z5', 'Plumbing & Hardware', 4.8),
                ('Sharma Electricals & Light House', 'Kailash Sharma', '9876550010', 'sharma.elec@gmail.com', 'Bareilly Road, Haldwani', '05BBBBB1111B2Z6', 'Electrical Spares', 4.9),
                ('Kisan Mandi Ration Traders', 'Satish Kumar', '9876550011', 'kisan.mandi@yahoo.com', 'Mandi Yard, Haldwani', '05CCCCC2222C3Z7', 'Grains & Provisions', 4.7),
                ('SafeShield India Corp', 'Arun Verma', '9876550012', 'contact@safeshield.in', 'Indrapuram, Ghaziabad', '07DDDDD3333D4Z8', 'Fire Safety & Extinguishers', 5.0)
            ])

        # Seed Inventory Categories
        cursor.execute("SELECT COUNT(*) FROM inventory_categories")
        if cursor.fetchone()[0] == 0:
            cursor.executemany("INSERT INTO inventory_categories (category_name) VALUES (?)", [
                ('Bedding & Linen',),
                ('Electrical Spares',),
                ('Plumbing & Hardware',),
                ('Housekeeping Supplies',),
                ('Furniture & Fixtures',),
                ('Safety Equipment',)
            ])

        # Seed Inventory Items
        cursor.execute("SELECT COUNT(*) FROM inventory_items")
        if cursor.fetchone()[0] == 0:
            cursor.executemany("""
                INSERT INTO inventory_items (item_code, item_name, category_id, unit, quantity_on_hand, min_threshold, unit_cost, preferred_vendor_id, location, last_restocked_date)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, date('now', '-5 days'))
            """, [
                ('BED-001', 'Hostel Cotton Bed Mattress (Single 6x3)', 1, 'Pcs', 28, 5, 2200.0, 1, 'Central Linen Store Rack 1'),
                ('BED-002', 'Pillow with Polyfill Fiber', 1, 'Pcs', 45, 10, 350.0, 1, 'Central Linen Store Rack 2'),
                ('ELE-101', 'LED Tube Light 20W (B22 Cool White)', 2, 'Pcs', 34, 10, 180.0, 2, 'Electrical Store Shelf A'),
                ('ELE-102', 'Modular Switch 6A Single Pole', 2, 'Pcs', 50, 15, 65.0, 2, 'Electrical Store Shelf B'),
                ('PLM-201', 'Brass Bib Tap 1/2 Inch Lever Handle', 3, 'Pcs', 18, 5, 420.0, 1, 'Plumbing Store Rack 1'),
                ('HSK-301', 'Disinfectant Floor Cleaner (5L Can)', 4, 'Cans', 12, 3, 480.0, 1, 'Housekeeping Chemical Bay'),
                ('SAF-401', 'ABC Dry Chemical Powder Fire Extinguisher 4kg', 6, 'Units', 8, 2, 1450.0, 4, 'Fire Safety Depot')
            ])

        # Seed Purchase Orders & Items
        cursor.execute("SELECT COUNT(*) FROM purchase_orders")
        if cursor.fetchone()[0] == 0:
            cursor.execute("""
                INSERT INTO purchase_orders (po_number, vendor_id, order_date, delivery_expected_date, total_amount, status, notes)
                VALUES ('PO-2026-001', 2, date('now', '-4 days'), date('now', '+3 days'), 5400.0, 'Issued', 'Urgent replacement stock for corridor LED lighting')
            """)
            po_id = cursor.lastrowid
            cursor.execute("""
                INSERT INTO purchase_order_items (po_id, item_id, item_description, quantity_ordered, quantity_received, unit_price, subtotal)
                VALUES (?, 3, 'LED Tube Light 20W (B22 Cool White)', 30, 0, 180.0, 5400.0)
            """, (po_id,))

        # Seed Courier Parcels
        cursor.execute("SELECT COUNT(*) FROM courier_parcels")
        if cursor.fetchone()[0] == 0:
            cursor.execute("SELECT id, student_id, name, room_number FROM students LIMIT 2")
            stu_rows = cursor.fetchall()
            if stu_rows:
                s1 = stu_rows[0]
                cursor.execute("""
                    INSERT INTO courier_parcels (tracking_number, recipient_student_id, recipient_name, recipient_room, courier_company, status, notes)
                    VALUES
                    ('TRK-BLUEDART-8821', ?, ?, ?, 'BlueDart Express', 'Pending', 'Urgent study books parcel at reception desk'),
                    ('TRK-DELHIVERY-4432', ?, ?, ?, 'Delhivery Logistics', 'Collected', 'Delivered and collected by resident')
                """, (s1[0], s1[2], str(s1[3] or '101'), s1[0], s1[2], str(s1[3] or '101')))

        # Seed Housekeeping Tasks
        cursor.execute("SELECT COUNT(*) FROM housekeeping_tasks")
        if cursor.fetchone()[0] == 0:
            cursor.execute("""
                INSERT INTO housekeeping_tasks (area_name, task_type, assigned_staff_name, scheduled_date, scheduled_time, status, inspection_rating, inspector_notes)
                VALUES
                ('1st Floor Corridor Wing A', 'Morning Dusting & Wet Mopping', 'Sunita Rawat', date('now'), '08:30 AM', 'Completed', 5, 'Spick and span. Floor sanitization completed.'),
                ('Mess Dining Hall & Basin Area', 'Deep Scrubbing & Sanitization', 'Ramu Lal', date('now'), '14:30 PM', 'Scheduled', 0, 'Post-lunch kitchen and dining deep clean'),
                ('Common Washroom 2nd Floor', 'Disinfection & Acid Wash', 'Kishan Pal', date('now'), '10:00 AM', 'Completed', 4, 'Exhaust fan and mirror wiped clean'),
                ('Hostel Main Reception & Lobby', 'Glass Door & Seating Area Cleaning', 'Sunita Rawat', date('now'), '07:30 AM', 'Completed', 5, 'Cleaned before visitor reception opens')
            """)

        # Seed Staff Profiles
        cursor.execute("SELECT COUNT(*) FROM staff_profiles")
        if cursor.fetchone()[0] == 0:
            cursor.execute("SELECT id, username, role FROM users WHERE username IN ('receptionist', 'maint_supervisor', 'housekeeping', 'hr_manager', 'inventory')")
            for uid, un, ur in cursor.fetchall():
                dept_map = {
                    'receptionist': ('EMP-REC-01', 'Front Office', 'Head Receptionist', 22000.0, '2025-04-10'),
                    'maint_supervisor': ('EMP-MNT-01', 'Facility & Assets', 'Maintenance Supervisor', 28000.0, '2024-11-01'),
                    'housekeeping': ('EMP-HSK-01', 'Sanitation & Hygiene', 'Housekeeping Lead', 20000.0, '2025-01-15'),
                    'hr_manager': ('EMP-HR-01', 'Human Resources', 'HR & Operations Manager', 38000.0, '2024-06-01'),
                    'inventory': ('EMP-INV-01', 'Logistics & Stores', 'Store & Inventory Head', 26000.0, '2024-09-15')
                }
                if un in dept_map:
                    empid, dpt, dsg, sal, jdate = dept_map[un]
                    cursor.execute("""
                        INSERT OR IGNORE INTO staff_profiles (user_id, employee_id, department, designation, salary_amount, joining_date, emergency_contact, performance_score)
                        VALUES (?, ?, ?, ?, ?, ?, '9876500099', 4.6)
                    """, (uid, empid, dpt, dsg, sal, jdate))

        # Seed Regulatory Compliance
        cursor.execute("SELECT COUNT(*) FROM regulatory_compliances")
        if cursor.fetchone()[0] == 0:
            cursor.execute("""
                INSERT INTO regulatory_compliances (document_title, issuing_authority, certificate_number, issue_date, expiry_date, status, inspection_officer, public_notes)
                VALUES
                ('Fire Safety No-Objection Certificate (NOC)', 'State Fire & Disaster Response Services', 'FOC-UK-2025-8812', date('now', '-90 days'), date('now', '+275 days'), 'Valid', 'Chief Fire Officer Haldwani', 'Fully certified fire hydrants, hose reels, and smoke alarms installed.'),
                ('Municipal Health & Sanitation Clearance', 'Nagar Nigam Haldwani Health Dept', 'MHC-HLD-2025-4190', date('now', '-60 days'), date('now', '+305 days'), 'Valid', 'Health Officer Dr. Joshi', 'Water sample bacteria test clean, kitchen hygiene approved.'),
                ('Commercial Electricity & Transformer Safety Certificate', 'Uttarakhand Power Corporation Ltd', 'UPCL-SAFE-2024-9912', date('now', '-180 days'), date('now', '+185 days'), 'Valid', 'Divisional Electrical Inspector', 'Earthing, breaker protection, and backup diesel generator certified.')
            """)

        # Seed Emergency Directory
        cursor.execute("SELECT COUNT(*) FROM emergency_directory")
        if cursor.fetchone()[0] == 0:
            cursor.execute("""
                INSERT INTO emergency_directory (service_type, agency_name, hotline_number, alternate_number, officer_in_charge, distance_km, priority_order)
                VALUES
                ('Police Station (Jurisdiction)', 'Kathgodam / Haldwani Police Post', '112', '05946-220100', 'Inspector M.S. Negi', 2.1, 1),
                ('Fire Brigade HQ', 'Haldwani Central Fire Station', '101', '05946-221101', 'Station Fire Officer S. Rawat', 3.4, 2),
                ('Nearest Multi-Speciality Trauma Hospital', 'Sushila Tiwari Government Hospital & Medical College', '05946-234100', '108 (Ambulance)', 'Emergency Medical Officer on Duty', 4.0, 3),
                ('Women Helpline & Anti-Ragging Cell', 'Uttarakhand Women & Safety Helpline', '1090', '1800-180-5522', 'State Safety Cell Coordinator', 0.0, 4),
                ('Electricity Breakdown Emergency Desk', 'UPCL Sub-station Hotline', '1912', '05946-224488', 'Junior Engineer Electrical', 1.8, 5)
            """)



    connection.commit()
    connection.close()

    print("Database initialized successfully.")


if __name__ == "__main__":
    initialize_database()
