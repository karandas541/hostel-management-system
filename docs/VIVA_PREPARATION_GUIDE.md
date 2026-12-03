# B.Tech Viva Defense & Technical Examination Guide
## Hostel Management System (FastAPI + React 18 + SQLite WAL)

This guide contains the most critical, anticipated technical viva questions and concise answers designed for oral evaluation by external university examiners.

---

## 1. Python, FastAPI & React (15 Questions)

### Q1: Why did you choose FastAPI over Flask or Django?
**Answer:** FastAPI offers native asynchronous (`async`/`await`) request handling, automatic interactive API documentation via OpenAPI/Swagger (`/docs`), and automatic request validation using Pydantic models. Unlike Django, it is lightweight with zero monolithic bloat, and unlike Flask, it provides built-in data validation and much higher concurrency performance comparable to Node.js and Go.

### Q2: How does Pydantic benefit the application?
**Answer:** Pydantic enforces strict type hinting and data validation at runtime. If a client sends an invalid payload (e.g., negative fee amount or empty username), Pydantic catches it before it reaches our business logic and automatically returns a standardized HTTP 422 Unprocessable Entity with descriptive error details.

### Q3: What is ASGI, and how does Uvicorn fit in?
**Answer:** ASGI (Asynchronous Server Gateway Interface) is the asynchronous successor to WSGI, allowing Python web applications to handle asynchronous protocols and long-lived connections. Uvicorn is a lightning-fast ASGI web server implementation for Python powered by `uvloop` and `httptools` that serves our FastAPI application.

### Q4: Explain the architectural benefits of decoupling the frontend (React) and backend (FastAPI).
**Answer:** Decoupling ensures separation of concerns. The backend functions strictly as a stateless RESTful JSON API, while the frontend is an independent Single-Page Application (SPA) handling UI state and client-side rendering. This enables independent scaling, easier unit testing, and future migration to mobile apps (e.g., React Native) without altering backend code.

### Q5: What is Vite and why was it preferred over Create React App (CRA)?
**Answer:** Vite uses native ES modules (ESM) in modern browsers and esbuild (written in Go) for pre-bundling. It provides near-instantaneous Hot Module Replacement (HMR) and cold server starts (<300ms) compared to Webpack-based CRA, which takes several seconds to re-bundle on every file change.

### Q6: How does client-side routing work in React Router v6?
**Answer:** React Router intercepts browser URL changes and renders the corresponding component hierarchy dynamically in the DOM without triggering a full page refresh from the server. For bookmarks or direct URL access, the backend server implements an SPA fallback route serving `index.html`.

### Q7: What are React Hooks, and which ones did you use?
**Answer:** React Hooks allow functional components to manage state and side effects. In HMS, we extensively use:
- `useState`: For local UI state (form inputs, modal toggles).
- `useEffect`: For fetching API data and subscribing to events.
- `useContext`: For consuming the global `AuthContext` (current user, role, login/logout).
- `useNavigate`: For programmatic client-side redirects.

### Q8: What is React Context API, and how is it used for authentication?
**Answer:** The Context API provides a way to pass data through the component tree without prop-drilling. Our `AuthContext` stores the authenticated user profile, active role, and authentication status globally, allowing any component (e.g., Topbar, Sidebar, ProtectedRoute) to access the current session.

### Q9: How do Protected Routes work in your React SPA?
**Answer:** `ProtectedRoute.jsx` wraps private route elements. It inspects the `AuthContext`: if the user is unauthenticated, it redirects to `/login`. If the authenticated user's role is not included in `allowedRoles`, it redirects to `/unauthorized` (HTTP 403 state), preventing unauthorized navigation.

### Q10: How does your FastAPI backend serve both the REST API and the React production build?
**Answer:** In `api/main.py`, FastAPI mounts compiled static assets under `/assets` via `StaticFiles`. A catch-all route `/{full_path:path}` serves `frontend/dist/index.html` for client-side navigation. Crucially, non-existent `/api/*` and `/assets/*` paths return HTTP 404 JSON rather than leaking `index.html`.

### Q11: What is Dependency Injection (DI) in FastAPI, and how is it used?
**Answer:** FastAPI has a built-in DI system using `Depends()`. We use DI to inject authentication (`get_current_actor`), enforce role-based access (`require_roles("admin", "owner")`), and perform CSRF origin validation (`verify_csrf`) on every incoming request.

### Q12: How are CORS (Cross-Origin Resource Sharing) policies configured?
**Answer:** FastAPI's `CORSMiddleware` explicitly permits requests from trusted origins (`http://localhost:5173`, `http://127.0.0.1:8000`, and temporary trycloudflare tunnels). `allow_credentials=True` is set to allow secure HttpOnly cookie transmission across ports.

### Q13: What happens when an unhandled exception occurs in FastAPI?
**Answer:** Custom exception handlers intercept specific exceptions:
- `AuthorizationError` returns HTTP 403 Forbidden.
- `ValueError` returns HTTP 400 Bad Request.
- `sqlite3.IntegrityError` returns HTTP 409 Conflict.
All exceptions return consistent, machine-readable JSON: `{"status": "error", "detail": "..."}`.

### Q14: How does TailwindCSS improve frontend maintainability?
**Answer:** Tailwind is a utility-first CSS framework. It avoids bloated custom CSS stylesheets by applying pre-compiled utility classes directly in JSX, ensuring a consistent design system, responsive breakpoints (`sm:`, `md:`, `lg:`), and tiny production CSS bundles via tree-shaking.

### Q15: Why are passwords never hashed on the frontend?
**Answer:** Frontend hashing provides no real security; if an attacker intercepts the network traffic, the hash effectively acts as the password (a "pass-the-hash" attack). Authentication security relies on HTTPS/TLS encryption in transit and secure salted hashing (bcrypt) strictly on the server backend.

---

## 2. SQLite & Database Design (10 Questions)

### Q16: Why did you choose SQLite over PostgreSQL or MySQL for this project?
**Answer:** SQLite is serverless, zero-configuration, and self-contained in a single file (`database/hostel.db`). It eliminates complex database server setup for evaluators. With Write-Ahead Logging (WAL) enabled, it easily handles concurrent reads and sequential writes at over 10,000 queries per second, which exceeds the throughput requirements of a college hostel.

### Q17: What is SQLite Write-Ahead Logging (WAL) mode, and why is it critical?
**Answer:** In standard rollback journal mode, writers block readers and readers block writers. In WAL mode (`PRAGMA journal_mode=WAL;`), changes are written sequentially to a separate `-wal` file. This allows readers to read concurrently without blocking writers, dramatically increasing concurrent throughput.

### Q18: What is the `PRAGMA busy_timeout` setting?
**Answer:** When multiple concurrent requests attempt to write to SQLite simultaneously, one may encounter a temporary database lock. `PRAGMA busy_timeout = 30000;` tells SQLite to sleep and retry for up to 30 seconds before throwing an `OperationalError: database is locked`, ensuring zero transaction failures during peak write bursts.

### Q19: Why are there 46 user tables and 47 total tables in `sqlite_master`?
**Answer:** The database has 46 domain business tables (e.g., `students`, `rooms`, `fees`, `payments`, `complaints`). The 47th table is `sqlite_sequence`, an internal SQLite system table automatically created to track the highest assigned sequence IDs for tables using `AUTOINCREMENT` primary keys.

### Q20: How are foreign keys enforced in SQLite?
**Answer:** By default, SQLite disables foreign key enforcement for backwards compatibility. Every time our connection factory (`database.py:get_connection()`) establishes a connection, it explicitly executes `PRAGMA foreign_keys = ON;`. This guarantees referential integrity (e.g., cannot allocate a bed to a non-existent student).

### Q21: Explain the relational schema between Students, Rooms, and Allocations.
**Answer:** `students` and `rooms` have a Many-to-Many historical relationship resolved via the `room_allocations` associative entity. `room_allocations` stores `student_id`, `room_id`, `bed_number`, `allocated_at`, and `vacated_at`. When a student vacates, `vacated_at` is timestamped, preserving historical residency records while freeing bed capacity.

### Q22: How is financial data stored without floating-point rounding errors?
**Answer:** While displayed as rupees (`₹`), currency amounts in calculations and invoices are validated and converted to integer cents/paise internally, or computed using precise rounding. This prevents floating-point inaccuracies (e.g., `0.1 + 0.2 = 0.30000000000000004`).

### Q23: How are database backups performed without locking active users?
**Answer:** In `scripts/backup_db.py`, we utilize SQLite's native online backup API: `source_conn.backup(dest_conn)`. This performs a live, non-blocking page-by-page copy of the database while the application is running, followed by an immediate `PRAGMA integrity_check;` on the backup file.

### Q24: What indexes were implemented to optimize query performance?
**Answer:** Indexes are created on frequently queried search and foreign key columns:
- `students(student_id)`
- `users(username)`
- `room_allocations(student_id, room_id, vacated_at)`
- `payments(fee_id, receipt_number)`
- `attendance(student_id, attendance_date)`

### Q25: How do you prevent data corruption during power loss or server crashes?
**Answer:** SQLite is fully ACID compliant. By setting `PRAGMA synchronous = NORMAL;` combined with WAL mode, committed transactions are flushed to disk safely before returning success, guaranteeing zero database corruption during sudden termination.

---

## 3. Authentication, RBAC & Security (10 Questions)

### Q26: How are passwords stored securely in the database?
**Answer:** Passwords are never stored in plain text. We use `bcrypt` with a work factor of 12 and unique per-user cryptographic salts. Even if the database file is leaked, passwords cannot be recovered via rainbow tables.

### Q27: Why did you use HttpOnly cookies instead of storing JWT in `localStorage`?
**Answer:** Tokens stored in browser `localStorage` or `sessionStorage` are completely accessible to JavaScript. Any Cross-Site Scripting (XSS) vulnerability in any third-party library could steal the token. HttpOnly cookies cannot be read or modified by JavaScript, mitigating XSS session hijacking.

### Q28: What is CSRF, and how does your application defend against it?
**Answer:** Cross-Site Request Forgery (CSRF) occurs when a malicious third-party site tricks a user's browser into submitting unauthorized requests using their stored cookies. HMS defends against CSRF through:
1. `SameSite=Lax` cookie configuration.
2. Custom `verify_csrf` dependency verifying that the `Origin` or `Referer` header matches our whitelist of permitted domains on all state-altering requests (`POST`, `PATCH`, `DELETE`).

### Q29: What is the difference between Authentication and Authorization?
**Answer:**
- **Authentication (AuthN):** "Who are you?" Verified at `/api/auth/login` by validating username and bcrypt password, issuing an HttpOnly session cookie.
- **Authorization (AuthZ):** "What are you allowed to do?" Enforced by `require_roles()` checking the authenticated user's role against endpoint permissions before executing business logic.

### Q30: How does the system enforce multi-tenant isolation for Parents and Students?
**Answer:** Role checks are not enough; users must also be restricted to their own data. In `utils/authorization.py:resolve_student()`, student queries strictly filter by the authenticated user's student code. For Parents, the system queries the `student_id` linked to the parent account in the `users` table, preventing parents from inspecting any other student's grades, fees, or leaves.

### Q31: What is the difference between HTTP 401 Unauthorized and HTTP 403 Forbidden?
**Answer:**
- **401 Unauthorized:** The user lacks valid credentials or their session has expired. The client redirects to `/login`.
- **403 Forbidden:** The user is authenticated, but lacks sufficient permissions to access the requested resource (e.g., a Student attempting to delete an Expense). The session remains valid, but access is denied.

### Q32: How is session revocation handled on logout?
**Answer:** When the user calls `/api/auth/logout`:
1. The server deletes the session token from active server memory/database.
2. The response header clears the cookie: `response.delete_cookie("session_token")`.
3. Subsequent requests with that token return HTTP 401.

### Q33: How does the system defend against SQL Injection?
**Answer:** All SQL queries in services use parameterized queries with `?` placeholders (e.g., `cur.execute("SELECT * FROM users WHERE username = ?", (username,))`). User input is treated strictly as literal data, never evaluated as SQL commands.

### Q34: What role does the Warden have in the database?
**Answer:** In the database `users` table, the Chief Warden account (`karan`) has the role `'admin'`. In the frontend UI and academic documentation, this is presented as "Hostel Warden / Administrator" to reflect real-world hostel hierarchy.

### Q35: How are brute-force login attacks prevented?
**Answer:** Input validation rejects empty/malformed credentials immediately. Furthermore, bcrypt's deliberate computational cost (~100ms per hash) naturally throttles brute-force attempts.

---

## 4. Project Architecture & Design Decisions (10 Questions)

### Q36: Walk through the request-response lifecycle when a student applies for leave.
**Answer:**
1. Student submits form in React UI (`StudentDashboard.jsx`).
2. Axios client sends `POST /api/student/leaves` with JSON payload and HttpOnly session cookie.
3. FastAPI invokes `verify_csrf` checking the request `Origin`.
4. `get_current_actor` validates session token and retrieves student identity.
5. `require_roles("student")` confirms authorization.
6. `leave_service.apply_leave()` inserts record into `student_leaves` table with status `'Pending'`.
7. Response `{"status": "success", "message": "..."}` returns HTTP 200 to frontend.
8. React updates UI state and displays success toast.

### Q37: How does the continuous sequential receipt numbering workflow work?
**Answer:**
1. When an accountant records a fee payment (`POST /api/accountant/collect-payment`), `get_next_receipt_number()` locks the payments table in an immediate transaction (`BEGIN IMMEDIATE`).
2. It queries `MAX(CAST(receipt_number AS INTEGER))` where receipt number >= 10000.
3. It increments the highest number by 1 (e.g., `10001`, `10002`, `10082`).
4. This guarantees gapless, strictly sequential receipt IDs even during concurrent fee collections.

### Q38: How does the One-Click Launcher (`start_hostel.bat`) coordinate services?
**Answer:**
1. `start_hostel.bat` verifies `.venv` exists and invokes `scripts/launcher.py`.
2. `launcher.py` performs pre-flight dependency checks and verifies `hostel.db` integrity.
3. It detects local LAN IP (e.g., `192.168.1.35`) for multi-device testing.
4. It spawns the Uvicorn FastAPI backend (port 8000) and Vite frontend (port 5173).
5. It monitors port health until both are responsive, then launches the default browser.
6. On `Ctrl+C`, it cleanly terminates both child processes without orphaned ports.

### Q39: What is the TQM Q08 framework implemented in this project?
**Answer:** Total Quality Management (TQM) principle **Q08 focuses on User Satisfaction**. The system collects student feedback across 9 operational dimensions (dining, cleanliness, security, Wi-Fi, etc.) on a 1–5 scale. An analytics engine calculates satisfaction scores, identifies lowest-rated facilities, and automatically generates corrective action recommendations for the Warden.

### Q40: How does the application support multi-device testing on college Wi-Fi?
**Answer:** The FastAPI backend binds to `0.0.0.0:8000`. When a laptop and an examiner's smartphone connect to the same Wi-Fi network or mobile hotspot, the examiner accesses `http://<LAN_IP>:8000`. The backend serves the compiled React SPA directly to mobile devices without needing external internet access.

### Q41: Why did you avoid deploying on Render, Heroku, or Vercel free tiers?
**Answer:** Free cloud platforms use ephemeral filesystems (dynos/containers restart every 15 minutes, completely erasing the SQLite database). Furthermore, free tiers suffer from 50-second cold starts. Running locally with optional Cloudflare Quick Tunnel provides ₹0 cost, zero data loss, sub-millisecond query responses, and works offline.

### Q42: How does the Cloudflare Quick Tunnel work?
**Answer:** `cloudflared tunnel --url http://localhost:8000` establishes an outbound encrypted tunnel to Cloudflare's nearest edge data center. Cloudflare assigns a temporary public HTTPS URL (e.g., `https://random.trycloudflare.com`) routing traffic back to our local machine. It requires no port-forwarding, no public IP, and tunnel access can be revoked instantly via `Ctrl+C`.

### Q43: How were unit tests isolated from the production database?
**Answer:** In `tests/conftest.py` and our acceptance runner `run_full_acceptance_test.py`, tests create a temporary copy of `database/hostel.db` in `tempfile.mkdtemp()`. Database connections are redirected to the temporary sandbox. At test teardown, the sandbox is deleted, guaranteeing zero test data contaminates the production database.

### Q44: What are the main limitations of the current implementation?
**Answer:**
1. Payments are recorded manually by accountants rather than integrated with automated payment gateways (Razorpay/UPI).
2. Gate entries are recorded by security guards rather than automated RFID/biometric hardware turnstiles.
3. Notifications are in-app rather than real-time SMS/WhatsApp push alerts.

### Q45: If you had 3 more months, what architectural improvements would you make?
**Answer:**
1. Integrate Razorpay webhooks for instant online fee payment and receipt generation.
2. Implement WebSocket connections for real-time guard outpass notifications and chat.
3. Build a React Native mobile application for Android and iOS using the same backend API.
4. Add automated facial recognition attendance via OpenCV at the hostel entrance.
