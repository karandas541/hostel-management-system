# Final Project Demonstration Sequence
## Live Viva Demonstration Script for Examiners

This document provides the exact, step-by-step walkthrough sequence to demonstrate the **Hostel Management System** live in front of college examiners and evaluators.

---

### Step 0: Launch Application (One-Click Start)
1. Open Windows Command Prompt or File Explorer in `C:\Users\user\HostelManagementSystem`.
2. Double-click **`start_hostel.bat`**.
3. Point out to the examiner:
   - Pre-flight dependency check runs automatically.
   - Database integrity check verifies `database/hostel.db`.
   - LAN IP discovery displays your Wi-Fi IP (e.g. `http://192.168.1.35:8000`).
   - Browser automatically opens `http://127.0.0.1:5173`.

---

### Step 1: Chief Warden Management Console (Role: `admin`)
1. **Login:** Username `karan` | Password `admin123`
2. **Key Points to Show:**
   - **Room Capacity & Bed Occupancy:** Show the 12-room inventory grid, occupied vs. available beds.
   - **Student Directory:** Show the 10 resident student profiles with room assignments and contact info.
   - **Attendance Tracking:** Show daily student attendance register.
   - **Grievance Redressal:** Show active student complaints and demonstrate resolving or assigning a ticket.
   - **Leave Management:** Show pending student leave requests awaiting administrative approval.
3. **Log Out** via Topbar.

---

### Step 2: Student Resident Portal (Role: `student`)
1. **Login:** Username `STU005` | Password `student123`
2. **Key Points to Show:**
   - **Resident Identity:** Point out the profile for **Harshit Singh Dobal** (Room 106).
   - **Fee Ledger:** Show total billed fees, payment history, and verified receipts.
   - **Attendance Log:** Show personal attendance records with present/absent dates.
   - **Dining Menu:** Show the 7-day revolving weekly meal schedule (Breakfast, Lunch, Snacks, Dinner).
   - **Submit Leave:** Apply for a sample leave (e.g., Home Visit) and demonstrate the live status change.
3. **Log Out**.

---

### Step 3: Parent / Guardian Portal (Role: `parent`)
1. **Login:** Username `parent` | Password `parent123`
2. **Key Points to Show:**
   - **Tenant Isolation:** Point out that this parent can **only** see their linked ward (`STU005 - Harshit Singh Dobal`).
   - **Safety Status Indicator:** Highlight the real-time indicator: *"Inside Hostel Campus (Safe)"*.
   - **Attendance Records:** Show the ward's complete monthly attendance percentage.
   - **Leave Consent:** Show the student's leave application and demonstrate granting parental consent.
3. **Log Out**.

---

### Step 4: Accountant Financial Ledger (Role: `accountant`)
1. **Login:** Username `accountant` | Password `accountant123`
2. **Key Points to Show:**
   - **Financial Dashboard:** Total fee collected (₹6,02,800), outstanding dues, and defaulter metrics.
   - **Defaulters List:** Filter students with overdue balances.
   - **Continuous Sequential Receipts:** Open the Receipts ledger and show the continuous, gapless receipt numbers starting from `#10001+` (e.g., `#10082`).
3. **Log Out**.

---

### Step 5: Security Guard Desk (Role: `guard`)
1. **Login:** Username `guard` | Password `guard123`
2. **Key Points to Show:**
   - **Gate Telemetry:** Show live inside campus (`10`) vs. outside campus (`0`) headcounts.
   - **Curfew Status:** Live night curfew indicator (Curfew: 9:00 PM – 6:00 AM).
   - **Gate Departure / Return:** Log a student departure on an approved outpass.
   - **Visitor Pass:** Register a new guest visitor pass (e.g., parent meeting ward) and print/view the digital pass.
3. **Log Out**.

---

### Step 6: Hostel Owner Executive Oversight (Role: `owner`)
1. **Login:** Username `owner` | Password `owner123`
2. **Key Points to Show:**
   - **Executive KPIs:** Global occupancy percentage (32.3%), total active students, total revenue, and net operating profit margin.
   - **Expense Ledger:** Breakdown of operational expenditures by category (Mess, Utilities, Maintenance).
   - **Staff Headcount:** Review active wardens and security guards on campus.
   - **Campus Notice Broadcast:** Issue an official campus-wide executive announcement.
3. **Log Out**.

---

### Step 7: Mobile Demonstration on Examiner's Smartphone
1. Invite the examiner to connect their smartphone to your mobile hotspot or college Wi-Fi.
2. Ask them to navigate to `http://<YOUR_LAN_IP>:8000`.
3. Have them log into the **Parent Portal** or **Student Portal** on their phone to verify responsive design and real-time connectivity!
