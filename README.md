# Hostel Management System (HMS)

[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688.svg?style=flat&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-18.3+-61DAFB.svg?style=flat&logo=react&logoColor=black)](https://react.dev)
[![Vite](https://img.shields.io/badge/Vite-5.4+-646CFF.svg?style=flat&logo=vite&logoColor=white)](https://vitejs.dev)
[![TailwindCSS](https://img.shields.io/badge/TailwindCSS-3.4+-38B2AC.svg?style=flat&logo=tailwind-css&logoColor=white)](https://tailwindcss.com)
[![Python](https://img.shields.io/badge/Python-3.13+-3776AB.svg?style=flat&logo=python&logoColor=white)](https://www.python.org)
[![SQLite](https://img.shields.io/badge/SQLite-WAL%20Mode-003B57.svg?style=flat&logo=sqlite&logoColor=white)](https://www.sqlite.org)
[![Tests](https://img.shields.io/badge/Tests-104%20Passed-brightgreen.svg?style=flat)]()

An enterprise-grade, role-based residential management platform designed for educational institutions. Built with a decoupled **FastAPI REST API** backend, a responsive **React 18 + Vite** single-page application (SPA) frontend, and a high-concurrency **SQLite Write-Ahead Logging (WAL)** engine.

---

## 🌟 Key Features

### 1. Seven Dedicated Role Dashboards
- **👑 Hostel Owner:** Institutional KPIs, total fees collected, pending balances, monthly expenditures, and staff allocation.
- **🛡️ Warden / Admin:** Room assignments, bed capacity, leave approvals, complaint redressal, and daily student attendance.
- **🎓 Resident Student:** Personal profile, room details, fee invoices, digital leave submission, complaint tracking, and dining menus.
- **👨‍👩‍👦 Parent / Guardian:** Ward's attendance history, fee status, past payments, and parental leave consent.
- **💼 Accountant:** Fee management, overdue payment tracking, partial installments, and continuous sequential receipts (#10001+).
- **🚪 Security Guard:** Real-time gate activity, student check-in/outpass tracking, visitor pass generation, and curfew logs.
- **🍽️ Mess Manager:** 7-day weekly menu management, special dietary records, dining inventory, and meal feedback.

### 2. Total Quality Management (TQM Q08)
- Closed-loop student feedback mechanism rating 9 operational areas on a 1–5 scale.
- Automated satisfaction analytics and empirical recommendations to drive service improvements.

### 3. Enterprise Security & Architecture
- **Cryptographic Password Hashing:** bcrypt with salt; zero plain-text passwords.
- **HttpOnly Cookie Authentication:** Protection against XSS session hijacking.
- **CSRF & Origin Verification:** Granular validation on all state-altering endpoints.
- **High Concurrency SQLite Engine:** Write-Ahead Logging (`WAL`), `PRAGMA synchronous = NORMAL;`, and 30-second busy timeout.
- **Non-Locking Online Hot Backups:** Native `connection.backup()` snapshots with automated integrity verification.

---

## 🚀 One-Click Quick Start (Windows)

To start both the FastAPI backend and the React frontend simultaneously:

```cmd
start_hostel.bat
```

> **Linux / macOS:** Run `./start_hostel.sh`

### What the Launcher Does:
1. Runs pre-flight verification on Python and React dependencies.
2. Preserves and verifies the SQLite database (`database/hostel.db`).
3. Checks for port conflicts and prevents duplicate server instances.
4. Detects your local LAN / Wi-Fi IP address for multi-device evaluation.
5. Launches the backend on port `8000` and frontend on port `5173`.
6. Automatically opens the application in your default web browser.

---

## 📋 Application URLs & Endpoints

| Interface | URL | Scope |
| :--- | :--- | :--- |
| **React Web App** | `http://127.0.0.1:5173` | Local Browser (Dev / HMR) |
| **Unified Production Server** | `http://127.0.0.1:8000` | Local Browser & College Wi-Fi / LAN |
| **Interactive API Docs (Swagger)** | `http://127.0.0.1:8000/docs` | Live API Testing & Schema Inspection |
| **Backend Health Check** | `http://127.0.0.1:8000/api/health` | Real-time Database Connectivity Status |

---

## 📱 College Wi-Fi / Hotspot Mobile Testing

To demonstrate the application on a smartphone or tablet during a college viva:
1. Connect your laptop and phone to the **same Wi-Fi network** or **Mobile Hotspot**.
2. Note the LAN URL displayed by `start_hostel.bat` (e.g., `http://192.168.1.35:8000`).
3. Open this URL in the browser on your phone.
4. Log into the Student, Parent, or Security Guard portal directly from your mobile device!

---

## 🛠️ Manual Installation & Setup

If you prefer to configure and run the services manually:

### 1. Prerequisites
- **Python 3.10+** (Python 3.13 recommended)
- **Node.js 18+** & **npm**

### 2. Backend Setup
```powershell
# Create and activate virtual environment
python -m venv .venv
.\.venv\Scripts\activate

# Install backend dependencies
pip install -r requirements.txt

# Run backend server
python -m uvicorn api.main:app --host 127.0.0.1 --port 8000 --workers 1
```

### 3. Frontend Setup
```powershell
cd frontend
npm install
npm run dev
```

---

## 🧪 Automated Testing & Verification

The project includes an automated test suite with **104 tests** covering all roles, API endpoints, and database workflows:

```powershell
.\.venv\Scripts\python -m pytest tests/ -v
```

> **Database Safety:** All tests run inside an isolated temporary sandbox (`tests/conftest.py`), ensuring that test executions never modify the live production database (`database/hostel.db`).

---

## 📚 Project Documentation

- [**Academic Project Report & SRS**](docs/ACADEMIC_PROJECT_REPORT.md): Complete requirements, architecture, DFDs, use cases, and ER diagrams.
- [**Local Setup & Demonstration Guide**](LOCAL_SETUP.md): Step-by-step setup, LAN configuration, and troubleshooting.
- [**TQM Continuous Improvement Document**](docs/TQM_Q08_Continuous_Improvement.md): Methodology for Q08 user satisfaction tracking.

---

## 🔒 Security & Privacy Notice

- No actual user passwords, private API keys, or production secrets are tracked in this repository.
- Environment variables are managed locally via `.env` (template provided in `.env.example`).
- Live database records and backups are strictly excluded by `.gitignore`.
