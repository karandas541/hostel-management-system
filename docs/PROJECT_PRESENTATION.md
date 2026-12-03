# Hostel Management System (HMS)
## Final B.Tech Academic Project Presentation (PPT Outline & Visual Slide Deck)

**Department:** Department of Computer Science & Engineering  
**Degree:** Bachelor of Technology (B.Tech)  
**Project Specialization:** Full-Stack Enterprise Application Development & Total Quality Management (TQM)  
**Author:** Karan Das  
**Supervised by:** Project Evaluation Committee  
**Academic Year:** 2026-2027  

---

```
========================================================================================
                          SLIDE 1: TITLE & COVER SLIDE
========================================================================================
```

### Hostel Management System (HMS)
#### An Enterprise Full-Stack Residential Governance & Operations Platform

- **Candidate:** Karan Das
- **Degree:** Bachelor of Technology in Computer Science & Engineering
- **Technology Stack:** FastAPI (Python 3.13) + React 18 (Vite + TailwindCSS) + SQLite (WAL Mode)
- **TQM Specialization Area:** Q08 — Continuous Improvement & User Satisfaction

> **Speaker Notes:**  
> Good morning respected external examiner and faculty members. Today I am presenting my final year B.Tech capstone project: the **Hostel Management System**, a high-performance, role-based residential governance platform designed to digitize and automate hostel administration, security, finances, and student welfare.

---

```
========================================================================================
                        SLIDE 2: PROBLEM STATEMENT
========================================================================================
```

### The Crisis in Traditional Hostel Administration

Conventional hostels rely heavily on handwritten registers, uncoordinated spreadsheets, and verbal communication:

1. **Financial Leakage & Human Inaccuracies:**
   - Manual paper receipts lead to lost records, untracked partial installments, and reconciliation mismatches.
2. **Student Safety & Gate Blindspots:**
   - Handwritten outpass notebooks prevent real-time alerts when students breach campus curfews or fail to return from night leave.
3. **Parental Disconnect:**
   - Parents remain completely in the dark regarding their child's attendance, discipline, billing, or overnight leaves.
4. **Unaccountable Grievance Resolution:**
   - Maintenance complaints (plumbing, electrical, Wi-Fi) get lost in notebooks without assignment or resolution tracking.
5. **Dining & Inventory Wastage:**
   - Lack of meal headcount tracking leads to massive food wastage or acute meal shortages.

> **Speaker Notes:**  
> Our field survey of university hostels revealed five critical operational bottlenecks: financial leakage, lack of live gate tracking, parental anxiety, unresolved maintenance grievances, and food inventory wastage. Our project solves each of these systematically.

---

```
========================================================================================
                          SLIDE 3: PROJECT OBJECTIVES
========================================================================================
```

### Core Engineering Objectives

- **1. Centralize Operations:** Unify student admissions, room allocations, leave applications, complaints, gate movement, dining, and payments into a single relational database.
- **2. Role-Based Access Control (RBAC):** Provide 7 dedicated, secure portals ensuring least-privilege security.
- **3. Real-Time Safety & Gate Telemetry:** Enable security guards and wardens to monitor student whereabouts and visitor passes digitally.
- **4. Continuous Sequential Receipts:** Implement gapless, tamper-proof sequential receipt numbering (`#10001+`) for transparent fee auditing.
- **5. Closed-Loop Parent Engagement:** Allow parents to track ward attendance, approve leave requests, and inspect fee receipts remotely.
- **6. Total Quality Management (TQM Q08):** Implement mathematical satisfaction tracking across 9 operational facilities to drive data-driven administrative improvements.

> **Speaker Notes:**  
> Our primary goal was not just to build forms, but to engineer an enterprise-grade operational workflow with zero financial leakage, automated receipt generation, strict data isolation, and empirical satisfaction analytics.

---

```
========================================================================================
                  SLIDE 4: EXISTING VS. PROPOSED SYSTEM
========================================================================================
```

### Paradigm Shift: Legacy vs. Modern HMS

| Feature Dimension | Legacy Traditional System | Proposed Full-Stack HMS |
| :--- | :--- | :--- |
| **Data Storage** | Physical registers & Excel sheets | ACID-compliant SQLite relational database with WAL mode |
| **Authentication** | Verbal / unauthenticated access | Cryptographic password hashing (bcrypt) + HttpOnly cookies |
| **Role Segregation** | None; physical logbooks accessible to all | 7 strictly segregated RBAC personas |
| **Fee Receipts** | Handwritten receipts, high duplication | Automated sequential receipt generator (`#10001+`) |
| **Gate Security** | Manual signatures in gate diaries | Digital outpass entry/exit logs + visitor passes |
| **Grievance Tracking**| Verbal complaints; lost tickets | Digital ticketing with status workflow (`Open` -> `Resolved`) |
| **Parent Portal** | Periodic phone calls during crises | Dedicated 24/7 web portal for ward safety and fees |
| **Multi-Device Support**| Office desktop only | Responsive SPA accessible across desktop, phone, or tablet over Wi-Fi |

> **Speaker Notes:**  
> This comparison table highlights our transition from error-prone physical notebooks to an automated, cryptographically secured digital system.

---

```
========================================================================================
                        SLIDE 5: TECHNOLOGY STACK
========================================================================================
```

### Enterprise Decoupled Technology Stack

```
+-------------------------------------------------------------------------------+
| FRONTEND TIER: React 18.3 + Vite 5.4 + TailwindCSS 3.4 + Lucide Icons         |
| - Fast component rendering with Virtual DOM & Context API                     |
| - Responsive design for desktop, tablets, and smartphones                     |
+-------------------------------------------------------------------------------+
                                      |
                     RESTful JSON API | HttpOnly Session Cookies
                                      v
+-------------------------------------------------------------------------------+
| BACKEND TIER: FastAPI 0.115 + Python 3.13 + Uvicorn ASGI + Pydantic v2        |
| - High-performance asynchronous endpoint execution                            |
| - Automatic runtime schema validation & OpenAPI Swagger documentation         |
| - Granular RBAC, CSRF origin verification, and centralized error handling    |
+-------------------------------------------------------------------------------+
                                      |
                       SQL Engine     | Write-Ahead Logging (WAL)
                                      v
+-------------------------------------------------------------------------------+
| DATA TIER: SQLite 3.45 + PRAGMA WAL Mode + 30s Busy Timeout + Foreign Keys    |
| - 46 Domain Business Tables + 1 Internal Sequence Table                       |
| - Non-locking online live hot backups (connection.backup())                   |
+-------------------------------------------------------------------------------+
```

> **Speaker Notes:**  
> We selected FastAPI for its high concurrency and asynchronous performance, paired with React 18 for seamless SPA rendering, and SQLite with WAL mode for zero-configuration, robust ACID compliance.

---

```
========================================================================================
                      SLIDE 6: SYSTEM ARCHITECTURE
========================================================================================
```

### Layered Architectural Pattern

```mermaid
flowchart TD
    subgraph ClientLayer["Presentation Tier (Client Devices)"]
        Browser["Desktop Web Browser (Chrome/Edge/Firefox)"]
        Mobile["Smartphone / Tablet (Examiner Mobile LAN)"]
    end

    subgraph ServerLayer["Application Tier (FastAPI Backend)"]
        Router["FastAPI Application Router (:8000)"]
        AuthMiddleware["Auth & RBAC Middleware (get_current_actor)"]
        CSRFMiddleware["CSRF & Origin Verification (verify_csrf)"]
        StaticServer["React SPA Static Files Fallback Server"]
        
        Router --> CSRFMiddleware --> AuthMiddleware
    end

    subgraph ServiceLayer["Business Logic Services"]
        AuthSvc["Auth Service (bcrypt)"]
        RoomSvc["Room & Bed Service"]
        FeeSvc["Fee & Receipt Engine (#10001+)"]
        LeaveSvc["Leave Approval Engine"]
        GuardSvc["Gate Control Service"]
        TQMSvc["TQM Q08 Analytics Engine"]
    end

    subgraph DataLayer["Persistence Tier (SQLite Engine)"]
        DB[(database/hostel.db)]
        WALFile[(hostel.db-wal)]
        Backups[(database/backups/)]
        DB <--> WALFile
    end

    ClientLayer <--> ServerLayer
    AuthMiddleware --> ServiceLayer
    ServiceLayer <--> DataLayer
```

> **Speaker Notes:**  
> The system follows a clean 3-tier architectural pattern. Client requests pass through CSRF and RBAC verification before reaching business domain services, which interface with SQLite in WAL mode.

---

```
========================================================================================
                  SLIDE 7: DATABASE DESIGN & ER DIAGRAM
========================================================================================
```

### Relational Entity-Relationship (ER) Schema

```mermaid
erDiagram
    USERS ||--o{ ROOM_ALLOCATIONS : oversees
    USERS {
        int id PK
        string username
        string password_hash
        string role
        string student_id FK
        boolean is_active
    }

    STUDENTS ||--o{ ROOM_ALLOCATIONS : occupies
    STUDENTS ||--o{ FEES : billed_to
    STUDENTS ||--o{ ATTENDANCE : logs
    STUDENTS ||--o{ STUDENT_LEAVES : applies
    STUDENTS ||--o{ COMPLAINTS : lodges
    STUDENTS {
        int id PK
        string student_id UK
        string name
        string course
        string room_number
        string bed_number
        string parent_phone
        string status
    }

    ROOMS ||--o{ ROOM_ALLOCATIONS : contains
    ROOMS {
        int id PK
        string room_number UK
        int floor
        int capacity
        string room_type
    }

    FEES ||--o{ PAYMENTS : settles
    FEES {
        int id PK
        int student_id FK
        float amount
        string due_date
        string status
    }

    PAYMENTS {
        int id PK
        int fee_id FK
        float amount
        string payment_mode
        string receipt_number UK
        datetime payment_date
    }

    STUDENT_LEAVES {
        int id PK
        int student_id FK
        string leave_type
        date start_date
        date end_date
        string status
        boolean parent_consent
    }
```

> **Speaker Notes:**  
> The database schema enforces strict referential integrity. Notice the many-to-many relationship between Students and Rooms resolved via `room_allocations`, and the 1-to-many relationship between Fees and Payments supporting partial installments with unique receipt numbers.

---

```
========================================================================================
                       SLIDE 8: MODULE DESCRIPTION
========================================================================================
```

### Seven Core Functional Modules

1. **Student Administration:** Admissions, student directory, room assignment, bed tracking, vacating records.
2. **Room & Asset Inventory:** Block-wise room capacity, floor management, occupied vs. vacant bed visualization.
3. **Financial Accounting:** Fee generation, partial installment collection, defaulters list, sequential receipt numbers (`#10001+`).
4. **Attendance & Gate Security:** Daily biometric/gate attendance, student outpass departure/return logging, visitor pass tracking.
5. **Leave & Outpass Redressal:** 3-tier leave workflow (Student applies -> Parent consents -> Warden approves).
6. **Grievance Redressal (Helpdesk):** Category-wise maintenance ticketing (Electrical, Plumbing, Wi-Fi), staff assignment, resolution tracking.
7. **Mess & Dietary Operations:** 7-day revolving menu planner, special medical diet logs, and ration stock inventory.

> **Speaker Notes:**  
> The platform is organized into seven modular services that mirror the actual day-to-day operational requirements of university hostel facilities.

---

```
========================================================================================
                    SLIDE 9: ROLE-BASED DASHBOARDS
========================================================================================
```

### Specialized Portals for 7 Stakeholders

- **👑 Owner / Executive Director:** Institutional financial health, total collections, pending dues, operational expense ledger, staff headcount.
- **🛡️ Warden / Administrator:** Admissions directory, bed occupancy, daily attendance logs, leave reviews, complaint resolutions.
- **🎓 Student Resident:** Room status, billing invoices, personal attendance history, leave applications, maintenance complaints, mess menu.
- **👨‍👩‍👦 Parent / Guardian:** Ward safety indicator ("Inside Campus" vs. "On Leave"), attendance logs, fee balance, and leave consent.
- **💼 Accountant:** Fee assignment, partial payments, defaulters tracking, continuous receipt ledger.
- **🚪 Security Guard:** Real-time in/out gate status, outpass validation, visitor pass check-in/checkout, night curfew tracking.
- **🍽️ Mess Manager:** Weekly menu scheduler, special meal requests, grocery inventory stock levels.

> **Speaker Notes:**  
> Every user persona sees a customized dashboard with dedicated KPIs and navigation menus, completely preventing unauthorized clutter or access.

---

```
========================================================================================
                  SLIDE 10: SECURITY & AUTHENTICATION
========================================================================================
```

### Defense-in-Depth Security Framework

1. **Cryptographic Password Hashing:**
   - User passwords salted and hashed with **bcrypt (cost factor 12)**; zero plain-text storage.
2. **HttpOnly Cookie Architecture:**
   - Session tokens stored with `HttpOnly=True`, `SameSite=Lax`, and `Path=/`, preventing client-side XSS token theft.
3. **Cross-Site Request Forgery (CSRF) Defense:**
   - Custom `verify_csrf` dependency inspects `Origin` / `Referer` headers on all state-altering requests (`POST`, `PATCH`, `DELETE`).
4. **Granular RBAC Enforced on Backend:**
   - Role checks executed inside FastAPI dependencies via `require_roles()`.
5. **Strict Tenant Isolation:**
   - Students restricted to their own ID; parents restricted strictly to their registered ward (`STU005`).
6. **Parametric SQL Queries:**
   - 100% parameterized queries (`?` placeholders) preventing SQL injection attacks.

> **Speaker Notes:**  
> Security is implemented with defense-in-depth: XSS protection via HttpOnly cookies, CSRF protection via Origin verification, and strict tenant isolation at the service layer.

---

```
========================================================================================
                SLIDE 11: MAJOR FUNCTIONAL WORKFLOWS
========================================================================================
```

### Key Automated Institutional Workflows

#### A. 3-Tier Leave Redressal Lifecycle
```
[Student Submits Leave Request] 
            │
            ▼
[Parent Reviews & Submits Formal Consent via Parent Portal]
            │
            ▼
[Warden Inspects Consent & Marks Status "Approved"]
            │
            ▼
[Security Guard Scans & Logs Gate Exit via Guard Desk]
```

#### B. Continuous Fee Collection & Receipts
```
[Accountant Selects Student & Fee Invoice]
            │
            ▼
[Enters Amount (Full/Partial) & Payment Mode (UPI/Cash/Card)]
            │
            ▼
[System Locks Table in IMMEDIATE Transaction & Increments Receipt #10001+]
            │
            ▼
[Generates Digital Receipt & Reconciles Pending Balance]
```

> **Speaker Notes:**  
> These workflows represent the real-world operational strength of our system: multi-stakeholder collaboration with automated business rule enforcement.

---

```
========================================================================================
                     SLIDE 12: TESTING RESULTS
========================================================================================
```

### Comprehensive Testing & Verification Evidence

- **Unit & Integration Test Suite:** **104 / 104 Tests PASSED** (`pytest tests/`)
- **Final Full-Stack Acceptance Test Suite:** **45 / 45 Tests PASSED** (`scratch/run_full_acceptance_test.py`)

| Test Category | Executed | Passed | Success Rate |
| :--- | :---: | :---: | :---: |
| **Role Dashboard Verification (5 Personas)** | 21 | 21 | **100%** |
| **Functional Workflows (Fees, Leaves, Complaints, Gate)** | 14 | 14 | **100%** |
| **Security, RBAC & Tenant Isolation (401, 403, CSRF)** | 7 | 7 | **100%** |
| **Client SPA Routing & 404 Error Integrity** | 3 | 3 | **100%** |
| **Total Full-Stack Acceptance Tests** | **45** | **45** | **100%** |

- **Database Post-Test Safety:** 46/46 tables matched pre-test baseline with 0 modifications. `PRAGMA integrity_check` = `ok`.

> **Speaker Notes:**  
> Across all automated test executions, our system achieved a 100% pass rate. Every test was isolated in a temporary sandbox database, preserving our production data completely intact.

---

```
========================================================================================
            SLIDE 13: SCREENSHOTS OF ACTUAL APPLICATION
========================================================================================
```

### Actual User Interface Evidence

The application was thoroughly verified across multiple desktop and mobile viewports:

1. **Hostel Owner Executive Dashboard:**
   - Real-time financial telemetry: Total Revenue ₹6,02,800, Net Operating Margin, Bed Occupancy (32.3%), and Category Expense Ledger.
2. **Warden Management Console:**
   - 12-room capacity grid, student directory of 10 active residents, and complaint resolution queue.
3. **Student Resident Portal:**
   - Personal room details (Room 106), attendance record (100%), fee statements, and weekly meal schedule.
4. **Parent Tracking Portal:**
   - Ward live whereabouts indicator ("Inside Campus"), attendance log, and digital leave consent form.
5. **Security Guard Desk:**
   - Curfew monitoring, real-time in/out headcounts, and visitor pass registration.

> *(All screenshots captured directly during live automated browser verification in `browser_evidence/`)*

> **Speaker Notes:**  
> Here we showcase the actual user interface running in modern web browsers, demonstrating our responsive design, clean typographic hierarchy, and intuitive information architecture.

---

```
========================================================================================
                SLIDE 14: LIMITATIONS & FUTURE SCOPE
========================================================================================
```

### Current Limitations & Roadmap

#### Current Limitations:
- Manual fee collection entry by accountants rather than integrated online payment gateways.
- Gate tracking logged by guards rather than automated RFID/biometric turnstile hardware.
- Notifications displayed in-app rather than sent via external SMS/WhatsApp gateways.

#### Future Engineering Roadmap:
- **1. Payment Gateway Integration:** Razorpay/UPI webhook integration for instant fee receipts.
- **2. Hardware Biometric Integration:** Direct integration with RFID turnstiles and biometric scanners.
- **3. Real-Time WebSockets:** Instant push alerts for overdue students and emergency campus broadcasts.
- **4. Mobile Applications:** Native iOS & Android applications built with React Native.

> **Speaker Notes:**  
> While the current software foundation is rock-solid and complete, future versions can easily integrate with external hardware scanners and payment gateways using our decoupled API.

---

```
========================================================================================
                        SLIDE 15: CONCLUSION
========================================================================================
```

### Conclusion & Project Summary

- Successfully engineered a full-stack, decoupled **Hostel Management System** with **FastAPI**, **React 18**, and **SQLite WAL**.
- Replaced error-prone manual paper registers with secure, automated, role-based digital governance.
- Achieved **100% test passing rate (104 unit tests + 45 acceptance tests)** with zero production database corruption.
- Built-in **Total Quality Management (TQM Q08)** framework to drive continuous student satisfaction.
- Fully configured for ₹0 budget offline/LAN evaluation and one-click double-click demonstration.

#### Thank You!
**Open for Questions & Viva Examination**

> **Speaker Notes:**  
> Thank you, examiners and faculty members. The system is currently running live on our demonstration server and I would now be delighted to answer your technical questions or demonstrate any specific workflow.
