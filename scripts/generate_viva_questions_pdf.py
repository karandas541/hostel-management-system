"""
Generate Comprehensive Academic Viva Voce Guide PDF for Hostel Management System.
Contains 66 detailed questions and answers across 6 core technical domains:
1. Python 3.13 Core & Language Internals
2. Flet Desktop 1.0.5 & Flutter Canvas Architecture
3. SQLite 3 Database & WAL Concurrency
4. Role-Based Access Control (RBAC) & Security
5. Software Engineering, SDLC & Testing
6. Standalone Windows Packaging & ERP Deployment
"""

import os
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUT_PDF = os.path.join(BASE_DIR, "Hostel_Management_System_Viva_Questions.pdf")

PRIMARY_COLOR = colors.HexColor("#1E3E62")
SECONDARY_COLOR = colors.HexColor("#006A67")
ACCENT_COLOR = colors.HexColor("#D97706")
TEXT_COLOR = colors.HexColor("#1E293B")
MUTED_COLOR = colors.HexColor("#64748B")
BG_LIGHT = colors.HexColor("#F8FAFC")
BORDER_COLOR = colors.HexColor("#CBD5E1")

class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_page_decorations(self, page_count):
        if self._pageNumber == 1:
            return

        self.saveState()
        self.setFont("Helvetica-Bold", 8)
        self.setFillColor(PRIMARY_COLOR)

        # Header
        self.drawString(54, 11 * inch - 36, "HOSTEL MANAGEMENT SYSTEM | VIVA VOCE EXAMINATION GUIDE")
        self.setFont("Helvetica", 8)
        self.setFillColor(MUTED_COLOR)
        self.drawRightString(8.5 * inch - 54, 11 * inch - 36, "66 Technical Questions & Model Answers")

        self.setStrokeColor(BORDER_COLOR)
        self.setLineWidth(0.5)
        self.line(54, 11 * inch - 42, 8.5 * inch - 54, 11 * inch - 42)

        # Footer
        self.line(54, 46, 8.5 * inch - 54, 46)
        self.setFont("Helvetica", 8)
        self.drawString(54, 32, "B.Tech Computer Science & Engineering | Major Capstone Examination")
        page_str = f"Page {self._pageNumber} of {page_count}"
        self.drawRightString(8.5 * inch - 54, 32, page_str)
        self.restoreState()

VIVA_SECTIONS = [
    {
        "domain": "Section 1: Python 3.13 Core & Language Internals",
        "description": "Questions on Python programming features, memory architecture, execution model, and standard library components.",
        "questions": [
            ("What is the primary role of Python 3.13 in this Hostel Management System?",
             "Python 3.13 serves as the core backend and business logic engine (Tier 2). It coordinates database communication with SQLite, enforces role authorization logic, executes mathematical billing and mess attendance calculations, handles file I/O for reports, and powers the event-driven controller interfacing with the Flet desktop UI."),

            ("How does Python handle memory management and object lifecycle in this ERP application?",
             "Python utilizes automatic reference counting combined with a generational cyclic garbage collector (gc). Objects such as UI controls, database query results, and service instances are automatically deallocated when their reference count reaches zero. For transient report generation and database cursors, context managers ('with' blocks) are enforced to release resources immediately."),

            ("Why was Python 3.13 chosen over older Python releases like 3.10 or 3.11?",
             "Python 3.13 introduces significant runtime performance enhancements including a specialized tiered interpreter, reduced memory overhead for object dictionaries, clearer tracebacks, and enhanced standard library modules. This delivers faster startup times and lower CPU consumption during continuous desktop execution."),

            ("What are Python Context Managers and how are they used in this project?",
             "Context managers define runtime context using the '__enter__' and '__exit__' protocol, invoked via the 'with' statement. In this system, context managers ensure that database connections and file handles are safely closed and committed—even if unhandled runtime exceptions occur within the execution block."),

            ("Explain the concept and usage of Python Decorators in the application's architecture.",
             "Decorators are higher-order functions that modify or extend the behavior of existing functions without altering their source code. In this project, decorators such as '@require_role' and '@audit_event' are applied to service methods to automatically verify active user privileges and log audit trail records prior to execution."),

            ("How are Python exceptions managed to prevent desktop application crashes?",
             "The application uses multi-level exception handling. Service functions wrap critical operations in 'try-except-finally' blocks returning structured boolean status tuples (success, message, data). At the UI tier, top-level event handlers trap unexpected errors and display Material SnackBar alerts, while writing the full stack trace to 'crash_debug.log'."),

            ("What is the difference between shallow copy and deep copy in Python, and where is it relevant?",
             "A shallow copy creates a new compound object and inserts references to the original child objects, whereas a deep copy recursively duplicates all child objects. In our ERP, deep copy ('copy.deepcopy') is utilized when duplicating fee schedule templates or default role permissions to prevent unintentional mutation of the master system configuration."),

            ("What are *args and **kwargs in Python function definitions?",
             "*args allows a function to accept an arbitrary number of positional arguments as a tuple, while **kwargs accepts arbitrary keyword arguments as a dictionary. In Flet UI helper methods, **kwargs is used extensively to forward layout properties (margins, paddings, alignments) to underlying Flet container components cleanly."),

            ("How does Python 3.13 maintain thread safety during concurrent operations?",
             "CPython uses the Global Interpreter Lock (GIL) to synchronize bytecode execution across native threads. Because SQLite operates in Write-Ahead Logging (WAL) mode and intensive UI rendering is offloaded to the C++ Flutter canvas engine, thread contention is avoided, allowing smooth 60 FPS desktop responsiveness."),

            ("What is the purpose of '__init__.py' files in the project directory structure?",
             "The '__init__.py' file designates a directory as a regular Python package, enabling hierarchical module imports such as 'from services.auth_service import login'. It also controls exposed package symbols via '__all__' and initializes package-level singletons."),

            ("How does the project enforce code quality, linting, and type consistency?",
             "The codebase uses Python type hints ('typing' module) across service function signatures, automated Pytest test suites covering 126 test cases, and modular architecture adhering to PEP 8 standards for naming conventions, docstrings, and modularity."),

            ("Explain the mechanism of Python's 'sys.path' and dynamic module discovery.",
             "'sys.path' is an initialized list of directory strings where the Python interpreter searches for imported modules. In this project, 'sys.path.insert(0, BASE_DIR)' is explicitly invoked at startup to guarantee that local packages ('flet_views', 'services', 'database') resolve reliably regardless of the working directory.")
        ]
    },
    {
        "domain": "Section 2: Flet Desktop 1.0.5 & Flutter Canvas Architecture",
        "description": "Questions on the GUI framework, reactive event loop, Material Design components, and desktop rendering.",
        "questions": [
            ("What is Flet and how does it render UI without a web browser or Node.js?",
             "Flet is a native UI framework that enables developers to build interactive desktop applications in Python. Instead of relying on Chromium, Electron, or Node.js, Flet communicates over an internal high-speed IPC channel with a native C++ Flutter desktop client. The Flutter client renders widgets directly onto the GPU canvas using the Skia/Impeller graphics engine at 60 FPS."),

            ("Compare Flet Desktop with traditional desktop GUI toolkits like Tkinter and PyQt.",
             "Tkinter relies on legacy Tcl/Tk wrapper widgets with dated aesthetics and limited modern styling. PyQt provides powerful native widgets but involves complex licensing (GPL) and steep learning curves. Flet provides modern Material Design 3 components, built-in animations, responsive flex layouts, and reactive Pythonic state management with zero commercial licensing fees."),

            ("What is the role of 'page.update()' in Flet application lifecycle?",
             "'page.update()' serializes the modified Python UI control tree and transmits state diffs across the local socket to the Flutter rendering process. It triggers an immediate repaint of the updated widgets on screen, ensuring changes such as newly added table rows or dialog dismissals reflect instantly."),

            ("How are modal dialogs, date pickers, and alerts implemented in Flet?",
             "Modal dialogs ('ft.AlertDialog') and date pickers ('ft.DatePicker') are attached to the 'page.overlay' collection. When opened ('dlg.open = True; page.update()'), they render on top of the active dashboard canvas, capturing focus and user input while dimming background controls."),

            ("Explain the difference between 'ft.Page' and 'ft.View' in Flet routing.",
             "'ft.Page' represents the primary desktop window instance and its global properties (title, window size, theme, overlay). 'ft.View' represents a logical screen or page view pushed onto or popped from the application's navigation stack ('page.views') to support multi-view transitions such as navigating between Login, Dashboard, and Reports."),

            ("How is responsive layout achieved across various screen resolutions (e.g. 1366x768 vs 1920x1080)?",
             "Responsive layout is achieved using 'ft.ResponsiveRow', flex factors ('expand=True'), scrollable containers ('scroll=ft.ScrollMode.AUTO'), and dynamic column spanning (e.g., 'col={'sm': 12, 'md': 6, 'lg': 4}'). This ensures widgets scale fluidly across small laptop displays and wide monitors."),

            ("How does Flet manage asynchronous events without blocking the user interface?",
             "Flet integrates with Python's 'asyncio' event loop. Long-running tasks such as generating large PDF reports or database backups can be delegated to background threads or async coroutines, keeping the main Flutter rendering thread unblocked and preventing 'Not Responding' OS freezes."),

            ("What are Flet UserControls / reusable component classes?",
             "In Flet, custom reusable UI components are built by subclassing 'ft.Container' or defining component factory functions. In this project, navigation sidebars, statistics summary cards, search-and-filter bars, and data tables are constructed as reusable modules across all 12 dashboards."),

            ("How does the application implement Dark Mode and Light Mode switching?",
             "The application modifies 'page.theme_mode = ft.ThemeMode.DARK' or 'ft.ThemeMode.LIGHT' and updates 'page.theme' with customized Material 3 color palettes. Flet automatically propagates the color scheme to all active text, buttons, dialogs, and background surfaces upon calling 'page.update()'."),

            ("How are forms validated in Flet before submitting data to backend services?",
             "Input fields ('ft.TextField', 'ft.Dropdown') expose an 'error_text' property. Form submission handlers validate inputs (e.g., checking for non-empty fields, email regex, positive numbers); if invalid, 'error_text' is assigned and 'update()' is invoked, displaying immediate red validation hints below the control."),

            ("How does the application display tabular data (e.g. students, fee ledgers, room lists)?",
             "Tabular data is rendered using 'ft.DataTable' containing 'ft.DataColumn' and 'ft.DataRow' objects, enclosed within a horizontally and vertically scrollable 'ft.Container'. For large datasets, pagination or search-filtering is applied to keep rendering times minimal."),

            ("What happens during application shutdown in Flet?",
             "When the user closes the desktop window, Flet triggers the window disconnect event. The application executes cleanup hooks—closing active SQLite database connections, canceling background workers, and safely terminating the child Flutter runtime process.")
        ]
    },
    {
        "domain": "Section 3: SQLite 3 Database & WAL Concurrency",
        "description": "Questions on relational schema design, ACID transactions, WAL mode, foreign keys, and query optimization.",
        "questions": [
            ("Why is SQLite 3 chosen instead of client-server databases like PostgreSQL or MySQL?",
             "SQLite is a serverless, zero-configuration, self-contained embedded relational engine. For an institutional desktop ERP deployed on on-premise admin workstations, SQLite eliminates the need to install, configure, secure, and maintain external database server daemons, network ports, or credentials, providing 100% data locality."),

            ("What is Write-Ahead Logging (WAL) and how does it benefit this application?",
             "In default rollback journal mode, SQLite locks the entire database file during writes, blocking readers. In WAL mode ('PRAGMA journal_mode = WAL;'), changes are appended sequentially to a separate '-wal' log file. This allows multiple concurrent readers to read committed data while a writer writes to the log, eliminating lock contention."),

            ("What does ACID compliance mean, and how does SQLite guarantee it?",
             "ACID stands for Atomicity (all-or-nothing transactions), Consistency (data validity rules preserved), Isolation (concurrent transactions execute without interference), and Durability (committed data survives crashes). SQLite guarantees ACID through transactional journaling, WAL checkpoints, and POSIX/Win32 file flushing ('fsync')."),

            ("Why must 'PRAGMA foreign_keys = ON;' be explicitly executed on every SQLite connection?",
             "SQLite maintains foreign key constraint enforcement disabled by default for legacy backward compatibility. In this system, every database connection initialization explicitly executes 'PRAGMA foreign_keys = ON;' to ensure relational constraints, cascades, and parent-child dependencies are strictly validated."),

            ("What is the difference between a clustered and non-clustered index in database design?",
             "In SQLite, the 'INTEGER PRIMARY KEY' serves as the primary clustered index (rowid), determining the physical B-Tree organization of the table. Non-clustered secondary indices ('CREATE INDEX idx_name ON table(col)') construct separate B-Tree lookup tables mapping column values to rowids, accelerating search queries."),

            ("How are SQL injection vulnerabilities completely prevented in this application?",
             "100% of database queries across all 11 service modules use parameterized SQL statements with '?' binding placeholders. User input values are passed as separate argument tuples to 'cursor.execute(sql, params)', ensuring the SQL query structure is pre-compiled and user input is treated strictly as literal data."),

            ("What is Database Normalization and to what normal form is this schema normalized?",
             "Normalization organizes database tables to minimize data redundancy and prevent insertion, update, and deletion anomalies. The 47 tables in HMS ERP are normalized to Third Normal Form (3NF)—ensuring every non-key attribute is non-transitively dependent on the primary key."),

            ("How does SQLite handle date and time values since it lacks a dedicated DATETIME storage class?",
             "SQLite stores dates and timestamps using TEXT in ISO-8601 format ('YYYY-MM-DD HH:MM:SS'). Built-in date/time functions (such as 'datetime()', 'date()', 'strftime()') are utilized for date arithmetic, interval filtering, and sorting."),

            ("Explain how the on-demand database backup mechanism works.",
             "The system utilizes SQLite's native Online Backup API ('conn.backup(target_conn)'). This executes an atomic page-by-page copy of the live production database to a destination file without acquiring an exclusive lock, enabling live backups during active application usage with zero downtime."),

            ("What is a Database Transaction and how is rollback handled upon error?",
             "A transaction is a logical unit of work. In Python SQLite, executing 'conn.commit()' persists changes. If an exception occurs during a multi-step operation (e.g. allocating a room and deducting a fee), 'conn.rollback()' is executed in the 'except' block, returning the database to its exact pre-transaction state."),

            ("What is the purpose of 'PRAGMA integrity_check' and 'PRAGMA foreign_key_check'?",
             "'PRAGMA integrity_check' inspects the entire B-Tree structure, free lists, and data pages for byte-level corruption. 'PRAGMA foreign_key_check' scans all tables to identify any foreign key references that do not exist in their corresponding parent tables."),

            ("How does SQLite perform compared to client-server databases in a desktop environment?",
             "For single-system desktop applications, SQLite outperforms client-server databases because queries execute via direct in-memory function calls and local disk I/O, eliminating network protocol overhead, socket serialization, and IPC context switching.")
        ]
    },
    {
        "domain": "Section 4: Role-Based Access Control (RBAC) & Security",
        "description": "Questions on authentication, password salting/hashing, privilege matrices, and security event logging.",
        "questions": [
            ("What is Role-Based Access Control (RBAC) and why is it essential in an ERP?",
             "RBAC restricts system access based on user roles within an organization. In a hostel ERP, operational responsibilities differ widely—a student should never modify fee structures, and an accountant should not alter gate passes. RBAC enforces the principle of least privilege, ensuring each actor can only perform their designated functions."),

            ("List all 12 operational roles implemented in the Hostel Management System.",
             "1. Administrator, 2. Hostel Owner, 3. Student, 4. Accountant, 5. Parent, 6. Security Guard, 7. Mess Manager, 8. Receptionist, 9. Maintenance Supervisor, 10. Housekeeping Manager, 11. HR Manager, 12. Inventory Manager."),

            ("How are user passwords stored securely in the database?",
             "Passwords are encrypted using the BCrypt adaptive cryptographic hashing algorithm with unique per-user salts. Plaintext passwords are never stored or logged. When a user logs in, BCrypt hashes the entered password using the stored salt and compares the resulting hash in constant time."),

            ("What is Horizontal Privilege Escalation and how is it prevented in this system?",
             "Horizontal privilege escalation occurs when a user accesses data belonging to another user of the same role (e.g., Student A viewing Student B's personal disciplinary record). In this system, services verify that the requested resource ID matches the authenticated session's user ID before returning data."),

            ("What is Vertical Privilege Escalation and how is it prevented?",
             "Vertical privilege escalation occurs when a lower-privileged user executes actions reserved for higher-privileged roles (e.g., a Guard approving staff payroll). This is prevented by enforcing backend role verification gates on every service method ('@require_role') in addition to UI menu restrictions."),

            ("What is an Audit Trail and what information does each audit record capture?",
             "An audit trail is an immutable chronological record of system activities. Each entry in the 'audit_logs' table captures: log ID, timestamp (ISO-8601), actor user ID, role name, action type (CREATE/UPDATE/DELETE/LOGIN), affected entity/table, and record description."),

            ("How are session tokens or user states maintained in the desktop application?",
             "Upon successful login, a session context dictionary is created in memory containing user ID, username, role, and permissions. This context is attached to the active Flet session page and passed to service invocations, ensuring stateless backend functions can verify caller identity."),

            ("What happens if a user enters incorrect credentials multiple times?",
             "The authentication service logs failed login attempts in the audit log. The system displays informative error notifications without revealing whether the username or password specifically was incorrect, mitigating user enumeration attacks."),

            ("How does the application protect against unauthorized database file tampering?",
             "In production deployment, the database file is placed within the user's protected local AppData directory ('%APPDATA%/HostelERP/database/'). On multi-user Windows operating systems, Windows NTFS access control lists (ACLs) prevent other non-administrator user accounts from accessing the file."),

            ("Why is client-side validation alone insufficient for enterprise security?",
             "Client-side validation improves user experience by providing immediate feedback, but it can be bypassed. Enterprise security requires defense-in-depth: all validation rules (nullability, formats, role authorization, business constraints) are enforced independently in Tier 2 backend services.")
        ]
    },
    {
        "domain": "Section 5: Software Engineering, SDLC & Testing",
        "description": "Questions on development methodologies, architectural modeling, automated testing, and verification.",
        "questions": [
            ("Which Software Development Life Cycle (SDLC) model was adopted for this project?",
             "An iterative and incremental Agile methodology was adopted. The project progressed across distinct phased sprints: Phase 1 Core Foundations, Phase 2 Multi-Role Expansion, Phase 3 ERP Integration, Phase 4 Quality Assurance, Phase 5 Packaging & Verification, and Phase 6 Academic Documentation."),

            ("Explain the 3-Tier Architectural Pattern implemented in the system.",
             "Tier 1 (Presentation): Flet UI views and components handling rendering and user interaction. Tier 2 (Business Logic): 11 Python service modules implementing business rules, validation, and workflows. Tier 3 (Data Persistence): Relational SQLite 3 database handling ACID storage."),

            ("What is the purpose of a Data Flow Diagram (DFD)? Explain Levels 0, 1, and 2.",
             "A DFD visualizes the flow of data through an information system. DFD Level 0 (Context Level) shows the entire system as a single bubble with external entities. DFD Level 1 decomposes the system into major operational subsystems (Admissions, Billing, Mess). DFD Level 2 zooms into specific processes (e.g. Room Allocation Lifecycle)."),

            ("What is an Entity-Relationship (ER) Diagram and what are its key components?",
             "An ER diagram represents the conceptual database schema. Key components include Entities (e.g. Student, Room, Fee), Attributes (e.g. student_id, capacity), Relationships (e.g. Allocates, Pays), and Cardinalities (1:1, 1:N, M:N)."),

            ("What testing framework was utilized for automated quality assurance in this project?",
             "Pytest was used as the automated testing framework. It discovered and executed test suites located in the 'tests/' directory, verifying service layer logic, database operations, and role access permissions."),

            ("What is the difference between Unit Testing and Integration Testing?",
             "Unit Testing verifies individual functions in isolation (e.g., verifying that a fee calculation function computes discounts correctly). Integration Testing validates interactions between multiple connected components (e.g., testing that admission of a student creates a user account, assigns a room, and updates bed occupancy)."),

            ("How many automated test cases are implemented and what is the pass rate?",
             "The project includes 126 automated test cases covering authentication, role authorization, billing, mess tracking, maintenance ticketing, and database integrity. The test suite achieves a 100% pass rate with zero failures or errors."),

            ("What is Regression Testing and why was it conducted after bug fixes?",
             "Regression testing re-executes existing test suites following code modifications to confirm that bug fixes or new features have not inadvertently broken previously working functionality. After fixing the 4 dashboard issues in Phase 5D, running all 126 tests confirmed zero regressions."),

            ("How do you test UI components in an automated environment without launching a physical window?",
             "A mock or headless page object mimicking Flet's 'page' interface is injected into UI view functions. This verifies that controls, event handlers, and data bindings initialize without throwing exceptions, enabling automated verification in headless CI/CD environments."),

            ("What is the significance of the Feasibility Study in software project planning?",
             "The feasibility study evaluates whether the project is viable across three primary dimensions: Technical Feasibility (suitability of Python, Flet, SQLite), Operational Feasibility (ease of adoption for 12 user roles), and Economic Feasibility (zero recurring licensing fees using open-source tools).")
        ]
    },
    {
        "domain": "Section 6: Standalone Windows Packaging & ERP Deployment",
        "description": "Questions on PyInstaller compilation, runtime resource resolution, frozen execution, and distribution.",
        "questions": [
            ("What is PyInstaller and how does it package a Python application into an EXE?",
             "PyInstaller inspects Python source scripts recursively to identify all imported modules, packages, and C-extensions. It bundles the Python interpreter, runtime DLLs, and application bytecode into a distribution folder ('--onedir') or single executable ('--onefile'), along with an executable C bootloader that launches the application without requiring Python on the host machine."),

            ("What is the difference between PyInstaller's '--onefile' and '--onedir' modes?",
             "'--onefile' packages everything into a single compressed EXE that unpacks into a temporary directory ('_MEIxxxx') upon every launch, resulting in slower startup times and risk of data loss if writing to local files. '--onedir' produces a standalone folder containing the executable and pre-extracted binaries, providing near-instant startup and straightforward data persistence."),

            ("Why should a writable SQLite database NEVER be stored inside PyInstaller's temporary directory?",
             "In frozen applications, temporary directories ('_MEIxxxx' created in %TEMP%) are wiped automatically when the application terminates. Storing a writable database inside that directory causes all user additions, fee payments, and records to be permanently deleted upon application exit."),

            ("How does the application resolve asset and database paths when running as a compiled EXE vs Python source?",
             "The application checks 'getattr(sys, 'frozen', False)'. When running as source, 'BASE_DIR' points to the project root. When running as a compiled executable, read-only assets are resolved from 'sys._MEIPASS' (or 'sys.executable' folder), while the writable database and backups are dynamically mapped to '%APPDATA%/HostelERP/database/hostel.db'."),

            ("What was the root cause of the startup crash '[Errno 2] No such file or directory' encountered during Phase 5B packaging?",
             "The crash occurred because the Flutter desktop client binary ('flet' runtime) and icon asset directories were missing from the PyInstaller bundling specification, and the application attempted to open a relative database path that did not exist in the working directory. This was resolved by bundling the Flutter client and configuring AppData directory bootstrapping."),

            ("What is 'crash_debug.log' and how does it assist in end-user support?",
             "Top-level unhandled exception hooks ('sys.excepthook') intercept any fatal error before process termination and write the complete timestamped traceback to 'crash_debug.log' in the application directory. This allows administrators to diagnose crashes without needing a terminal."),

            ("What files and folders are included in the final clean distribution package ('HostelERP_v2.0.0_Windows_x64.zip')?",
             "The distribution package contains: 1. 'HostelERP.exe' (main executable), 2. Flutter runtime binaries and client DLLs, 3. 'python313.dll' and standard library extensions, 4. 'assets/' folder (logos, icons, themes), 5. 'database/' folder (initial schema template), 6. 'README.txt' with setup instructions."),

            ("How does the standalone executable run on a Windows machine that has never installed Python?",
             "The PyInstaller executable bundles its own complete Python 3.13.1 embedded runtime environment, including bytecode interpreter, C runtime DLLs (MSVCP140, VCRUNTIME140), and pre-compiled Flet wheels. It is completely decoupled from the host operating system's software environment."),

            ("How can institutional administrators migrate the application to a new PC without losing data?",
             "The administrator launches HostelERP, logs in as Admin, and clicks 'Backup Database' to export an atomic backup file. On the new PC, they install the application and click 'Restore Database' from the backup file, restoring all 47 tables, residents, and financial records within seconds."),

            ("What are the minimum hardware specifications required to run this desktop ERP?",
             "Processor: Dual-core 1.8 GHz Intel/AMD 64-bit CPU; RAM: 2 GB minimum (4 GB recommended); Storage: 500 MB free hard drive space; Operating System: Windows 10 or Windows 11 (64-bit); Display: 1280x800 resolution or higher.")
        ]
    }
]

def generate_viva_pdf():
    print(f"Generating Viva Guide PDF: {OUTPUT_PDF} ...")

    doc = SimpleDocTemplate(
        OUTPUT_PDF,
        pagesize=letter,
        leftMargin=54,
        rightMargin=54,
        topMargin=54,
        bottomMargin=54
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        'CoverTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=24,
        leading=28,
        textColor=PRIMARY_COLOR,
        alignment=1,
        spaceAfter=10
    )

    subtitle_style = ParagraphStyle(
        'CoverSub',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=13,
        leading=16,
        textColor=SECONDARY_COLOR,
        alignment=1,
        spaceAfter=15
    )

    h1_style = ParagraphStyle(
        'H1',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=15,
        leading=19,
        textColor=PRIMARY_COLOR,
        spaceBefore=14,
        spaceAfter=6,
        keepWithNext=True
    )

    body_style = ParagraphStyle(
        'Body',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9.5,
        leading=13.5,
        textColor=TEXT_COLOR,
        spaceAfter=6
    )

    q_style = ParagraphStyle(
        'Question',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=10,
        leading=14,
        textColor=PRIMARY_COLOR,
        spaceBefore=8,
        spaceAfter=3,
        keepWithNext=True
    )

    ans_style = ParagraphStyle(
        'Answer',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=13,
        textColor=TEXT_COLOR,
        spaceAfter=8
    )

    th_bold = ParagraphStyle(
        'THBold',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=8.5,
        leading=11,
        textColor=colors.white
    )

    td_style = ParagraphStyle(
        'TD',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8.5,
        leading=11,
        textColor=TEXT_COLOR
    )

    story = []

    # ---------------------------------------------------------
    # COVER PAGE
    # ---------------------------------------------------------
    story.append(Spacer(1, 40))
    story.append(Paragraph("HOSTEL MANAGEMENT SYSTEM", title_style))
    story.append(Paragraph("Comprehensive Viva Voce Examination Guide & Technical Q&A", subtitle_style))
    story.append(Paragraph("66 Core Technical Questions & Model Answers | B.Tech Major Capstone Examination", ParagraphStyle('SubSub', parent=subtitle_style, fontSize=10, textColor=MUTED_COLOR)))

    story.append(Spacer(1, 15))
    story.append(HRFlowable(width="100%", thickness=1.5, color=ACCENT_COLOR, spaceAfter=20))

    meta_data = [
        [Paragraph("<b>Degree Program</b>", td_style), Paragraph("Bachelor of Technology (B.Tech) - Computer Science & Engineering", td_style)],
        [Paragraph("<b>Course Examination</b>", td_style), Paragraph("Major Capstone Project Viva Voce & Technical Defense", td_style)],
        [Paragraph("<b>Total Questions</b>", td_style), Paragraph("66 In-Depth Technical Questions Across 6 Knowledge Domains", td_style)],
        [Paragraph("<b>System Architecture</b>", td_style), Paragraph("3-Tier Desktop ERP (Python 3.13 + Flet 1.0.5 + SQLite 3 WAL)", td_style)],
        [Paragraph("<b>Operational Scope</b>", td_style), Paragraph("12 Role-Based Dashboards, 47 Database Tables, 126 Passing Tests", td_style)],
        [Paragraph("<b>Deployment Model</b>", td_style), Paragraph("Standalone Windows x64 Executable (HostelERP.exe)", td_style)],
        [Paragraph("<b>Academic Year</b>", td_style), Paragraph("2025 - 2026", td_style)]
    ]
    meta_table = Table(meta_data, colWidths=[150, 354])
    meta_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), BG_LIGHT),
        ('BOX', (0,0), (-1,-1), 1, BORDER_COLOR),
        ('INNERGRID', (0,0), (-1,-1), 0.5, BORDER_COLOR),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('LEFTPADDING', (0,0), (-1,-1), 8),
        ('RIGHTPADDING', (0,0), (-1,-1), 8),
    ]))
    story.append(meta_table)

    story.append(Spacer(1, 25))
    story.append(Paragraph("<b>Table of Viva Examination Domains</b>", ParagraphStyle('H2', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=12, textColor=PRIMARY_COLOR, spaceAfter=8)))

    dom_summary = [
        [Paragraph("Domain / Section Title", th_bold), Paragraph("Focus Areas", th_bold), Paragraph("Q#", th_bold)],
        [Paragraph("1. Python 3.13 Core & Internals", td_style), Paragraph("Memory, GIL, decorators, context managers, async, type hints", td_style), Paragraph("12", td_style)],
        [Paragraph("2. Flet Desktop & Flutter Canvas", td_style), Paragraph("Engine architecture, reactive event loop, Material 3, dialogs", td_style), Paragraph("12", td_style)],
        [Paragraph("3. SQLite 3 & WAL Concurrency", td_style), Paragraph("ACID properties, WAL mode, foreign keys, query optimization", td_style), Paragraph("12", td_style)],
        [Paragraph("4. RBAC & Security Architecture", td_style), Paragraph("12-role matrix, bcrypt salting, horizontal privilege escalation", td_style), Paragraph("10", td_style)],
        [Paragraph("5. Software Engineering & Testing", td_style), Paragraph("Agile SDLC, 3-tier pattern, DFD/ER diagrams, 126 unit tests", td_style), Paragraph("10", td_style)],
        [Paragraph("6. Packaging & Deployment", td_style), Paragraph("PyInstaller frozen execution, AppData paths, zero-Python install", td_style), Paragraph("10", td_style)]
    ]
    dom_table = Table(dom_summary, colWidths=[170, 290, 44])
    dom_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), PRIMARY_COLOR),
        ('BOX', (0,0), (-1,-1), 1, BORDER_COLOR),
        ('INNERGRID', (0,0), (-1,-1), 0.5, BORDER_COLOR),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, BG_LIGHT]),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('LEFTPADDING', (0,0), (-1,-1), 6),
        ('RIGHTPADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(dom_table)

    story.append(PageBreak())

    # ---------------------------------------------------------
    # QUESTIONS & ANSWERS BY SECTION
    # ---------------------------------------------------------
    q_counter = 1

    for s_idx, sec in enumerate(VIVA_SECTIONS):
        sec_flowables = []
        sec_flowables.append(Paragraph(sec["domain"], h1_style))
        sec_flowables.append(Paragraph(f"<i>{sec['description']}</i>", body_style))
        sec_flowables.append(HRFlowable(width="100%", thickness=0.8, color=SECONDARY_COLOR, spaceAfter=12))

        for q_text, ans_text in sec["questions"]:
            item_flowables = []
            item_flowables.append(Paragraph(f"<b>Q{q_counter}. {q_text}</b>", q_style))
            item_flowables.append(Paragraph(f"<b>Answer:</b> {ans_text}", ans_style))
            item_flowables.append(Spacer(1, 4))
            sec_flowables.append(KeepTogether(item_flowables))
            q_counter += 1

        story.extend(sec_flowables)
        if s_idx < len(VIVA_SECTIONS) - 1:
            story.append(PageBreak())

    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"[SUCCESS] Saved Viva Voce Guide: {OUTPUT_PDF}")
    print(f"Total Questions Generated: {q_counter - 1}")
    print(f"File Size: {os.path.getsize(OUTPUT_PDF) / 1024:.1f} KB")

if __name__ == "__main__":
    generate_viva_pdf()
