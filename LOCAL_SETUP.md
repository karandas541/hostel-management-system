# Local Setup & Demonstration Guide

This guide describes how to run and demonstrate the **Hostel Management System** locally on Windows, macOS, or Linux, as well as sharing it across college Wi-Fi / LAN for mobile and tablet evaluation.

---

## 1. System Prerequisites

Before starting, ensure your evaluation machine has:
1. **Python 3.10+** (Python 3.13 recommended)
2. **Node.js 18+** & **npm** (for the React 18 + Vite frontend)
3. **Web Browser** (Chrome, Firefox, Edge, or Safari)

---

## 2. First-Time Setup (One-Time Execution)

Open PowerShell or Command Prompt in the project root directory:

```powershell
# 1. Create and activate the Python virtual environment
python -m venv .venv
.\.venv\Scripts\activate

# 2. Upgrade pip and install Python backend dependencies
python -m pip install --upgrade pip
pip install -r requirements.txt

# 3. Install React frontend dependencies
cd frontend
npm install
cd ..
```

---

## 3. One-Click Startup

### On Windows:
Double-click **`start_hostel.bat`** (or run `.\start_hostel.bat` from terminal).

### On Linux / macOS:
```bash
chmod +x start_hostel.sh
./start_hostel.sh
```

### What the Launcher Does Automatically:
1. Runs pre-flight checks on Python, FastAPI, and React dependencies.
2. Verifies that the SQLite database (`database/hostel.db`) is present and intact.
3. Detects if the service is already running to avoid opening duplicate instances.
4. Discovers your local LAN / Wi-Fi IP address so examiners can connect their phones.
5. Starts the FastAPI backend service on port `8000`.
6. Starts the React 18 / Vite frontend on port `5173`.
7. Automatically opens the application in your default web browser.

---

## 4. Application URLs & Endpoints

| Service / Interface | Local URL | Network / LAN Access |
| :--- | :--- | :--- |
| **React Web App (Dev / HMR)** | `http://127.0.0.1:5173` | — |
| **Unified Production Server** | `http://127.0.0.1:8000` | `http://<YOUR_LAN_IP>:8000` |
| **Interactive API Docs (Swagger)** | `http://127.0.0.1:8000/docs` | `http://<YOUR_LAN_IP>:8000/docs` |
| **Backend Health Check** | `http://127.0.0.1:8000/api/health` | `http://<YOUR_LAN_IP>:8000/api/health` |

---

## 5. College LAN / Wi-Fi / Mobile Hotspot Demonstration

To allow professors or examiners to test the application on their own smartphones, laptops, or tablets during a viva:

1. Connect your laptop and the examiner's device to the **same Wi-Fi network** (or your phone's **Mobile Hotspot**).
2. The launcher displays your LAN IP upon startup, for example:
   ```text
   * College LAN/Wi-Fi: http://192.168.1.35:8000
   ```
3. Open `http://<YOUR_LAN_IP>:8000` in the browser on the examiner's phone or tablet.
4. The examiner can immediately log into the **Student**, **Parent**, or **Guard** portals directly from their mobile device!

---

## 6. How to Stop the Application

In the launcher terminal window, press:
```text
Ctrl + C
```
The launcher will intercept the signal, cleanly terminate both the Vite dev server and the Uvicorn FastAPI backend, release all network ports, and preserve the SQLite database.

---

## 7. Troubleshooting

### Port 8000 or 5173 Already in Use:
- The launcher detects running instances automatically. If an old process was left behind in the background, open PowerShell and run:
  ```powershell
  # Find and kill process on port 8000
  Stop-Process -Id (Get-NetTCPConnection -LocalPort 8000).OwningProcess -Force
  ```

### Vite `node_modules` Missing:
- Run:
  ```powershell
  cd frontend
  npm install
  cd ..
  ```

### Database Integrity:
- The production database is located at `database/hostel.db`.
- Hot backups can be created at any time using:
  ```powershell
  .\.venv\Scripts\python.exe scripts/backup_db.py
  ```
