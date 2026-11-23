# Cloudflare Tunnel Setup & Security Guide
## Optional Remote Demonstration Guide for Hostel Management System (HMS)

> [!IMPORTANT]
> **Cloudflare Tunnel is STRICTLY OPTIONAL and TEMPORARY.**
> The primary, standard, and recommended demonstration mode is **Localhost & College LAN/Wi-Fi** (`http://127.0.0.1:8000` via `start_hostel.bat`).
> **The tunnel is OFF by default** and must never be started automatically. Do not activate a public tunnel unless an external evaluator explicitly requests remote online inspection.

---

## 1. What is Cloudflare Tunnel?

Cloudflare Tunnel provides an outbound-only encrypted connection between your local computer and the Cloudflare Edge network. It creates a temporary public HTTPS URL that proxies traffic to your local server without:
- Requiring a public static IP address.
- Opening inbound router ports (no port forwarding required).
- Configuring firewall routing rules.
- Buying a domain or paying for hosting services (100% free forever).

---

## 2. Quick Tunnel vs. Named Tunnel

| Feature | Quick Tunnel (Recommended for Viva) | Named Tunnel |
| :--- | :--- | :--- |
| **Cost** | **₹0 (Free forever)** | ₹0 (Free forever) |
| **Setup Time** | **Instant (Under 30 seconds)** | Requires domain setup and DNS configuration |
| **Cloudflare Account** | **Not Required** (No login / No credit card) | Cloudflare account + Custom domain required |
| **URL Pattern** | Temporary random subdomain:<br>`https://<random-word>.trycloudflare.com` | Permanent custom subdomain:<br>`https://hostel.yourdomain.com` |
| **Session Lifetime**| Active only while terminal process runs.<br>Terminates instantly on `Ctrl + C`. | Permanent background daemon service |
| **Academic Purpose**| **Ideal for 15-minute viva demo / evaluator review.** | For permanent institutional production deployments |

---

## 3. Prerequisites & Installation

To run an optional quick tunnel on your machine:

### Windows:
#### Option A: Via Windows Package Manager (winget - Recommended)
Open PowerShell and run:
```powershell
winget install --id Cloudflare.cloudflared
```

#### Option B: Direct Official Executable
1. Download `cloudflared-windows-amd64.exe` from the official Cloudflare repository:
   https://github.com/cloudflare/cloudflared/releases/latest
2. Rename the file to `cloudflared.exe` and place it in a folder in your system PATH (or directly in your project root).

### macOS:
```bash
brew install cloudflared
```

### Linux (Ubuntu / Debian):
```bash
curl -fsSL https://pkg.cloudflare.com/cloudflare-main.gpg | sudo tee /usr/share/keyrings/cloudflare-main.gpg >/dev/null
echo 'deb [signed-by=/usr/share/keyrings/cloudflare-main.gpg] https://pkg.cloudflare.com/cloudflared any main' | sudo tee /etc/apt/sources.list.d/cloudflared.list
sudo apt-get update && sudo apt-get install cloudflared
```

---

## 4. Step-by-Step Remote Demonstration Procedure

Follow this exact sequence to demonstrate the application to an external reviewer:

```mermaid
sequenceDiagram
    autonumber
    actor User as You (Local Host)
    participant HMS as Local HMS Server (:8000)
    participant CF as Cloudflare Edge
    actor Eval as Remote Examiner

    User->>HMS: Double-click start_hostel.bat
    HMS-->>User: Server Ready on http://127.0.0.1:8000
    User->>CF: Execute cloudflared tunnel --url http://localhost:8000
    CF-->>User: Generated URL: https://random.trycloudflare.com
    User->>Eval: Share temporary HTTPS URL
    Eval->>CF: Access https://random.trycloudflare.com
    CF->>HMS: Forward encrypted HTTP traffic
    HMS-->>Eval: Respond with React SPA & FastAPI JSON
    User->>CF: Press Ctrl + C in tunnel terminal
    CF-->>Eval: Connection Terminated (URL permanently invalidated)
```

### Step 1: Start the Local Application
Launch the local unified production server:
```cmd
start_hostel.bat
```
Verify that the application is running locally at `http://127.0.0.1:8000` and the health check responds at `http://127.0.0.1:8000/api/health`.

### Step 2: Start the Temporary Quick Tunnel
Open a **new, separate terminal window** and run:
```powershell
cloudflared tunnel --url http://localhost:8000
```

### Step 3: Identify the Generated Public URL
Within 5 to 10 seconds, `cloudflared` will print a table in the terminal:
```text
2026-11-23T16:20:00Z INF +--------------------------------------------------------------------------------------------+
2026-11-23T16:20:00Z INF |  Your quick Tunnel has been created! Visit it at (it may take some time to be reachable):  |
2026-11-23T16:20:00Z INF |  https://temporary-subdomain-1234.trycloudflare.com                                        |
2026-11-23T16:20:00Z INF +--------------------------------------------------------------------------------------------+
```

### Step 4: Share with the Examiner
Copy the HTTPS URL (`https://temporary-subdomain-1234.trycloudflare.com`) and send it to your project guide or external examiner.
- The examiner can open this link from their home computer, smartphone, or tablet.
- All requests are securely forwarded to your local laptop.
- The compiled React SPA and FastAPI backend respond over SSL/TLS.

### Step 5: Immediately Stop and Invalidate the Tunnel
As soon as the examination or review session concludes:
1. Switch to the `cloudflared` terminal window.
2. Press:
   ```text
   Ctrl + C
   ```
3. The tunnel process exits immediately. The temporary public URL is **instantly destroyed and permanently deactivated**. Anyone attempting to visit the URL will receive an error page.

---

## 5. Security Principles & Limitations

> [!WARNING]
> Please review and understand the following security constraints before exposing any service publicly:

### 1. Public Accessibility of Quick Tunnels
- Any person who obtains the `.trycloudflare.com` URL can reach the login screen of your application while the tunnel is active.
- **Rule:** Never share the link publicly on social media or group chats. Share it solely with designated examiners.

### 2. HTTPS Does Not Replace Authentication
- While Cloudflare provides modern SSL/TLS encryption for traffic in transit, **HTTPS does not replace authentication**.
- All role boundaries (Owner, Warden, Student, Parent, Accountant, Guard, Mess) remain strictly enforced by the backend's bcrypt hashing and session token verification.

### 3. Database & Filesystem Isolation
- The FastAPI server serves **only** compiled static frontend assets (`frontend/dist`) and registered `/api/*` endpoints.
- Neither `database/hostel.db`, database backups, `.env` files, nor root project files can be downloaded or accessed over the tunnel.
- Missing `/api/*` requests return HTTP 404 JSON (preventing file leakage).

### 4. Use Seed / Academic Demonstration Data Only
- Do not store real personal documents, actual government IDs, or sensitive financial bank details in the database during public testing.
- The database is pre-seeded with standardized academic demo personas (`STU001` - `STU010`).

---

## 6. Troubleshooting Common Issues

### Issue 1: "Unable to reach the origin service" (HTTP 502 Bad Gateway)
- **Cause:** The local application is not running or is running on a different port.
- **Solution:** Verify that `start_hostel.bat` is running and that `http://localhost:8000/api/health` opens in your local browser before starting the tunnel.

### Issue 2: CSRF Validation Warning on State-Changing Actions
- **Cause:** A state-modifying action (POST/PUT/DELETE) was initiated from a domain not recognized by the backend.
- **Solution:** The HMS backend automatically allows `*.trycloudflare.com` origins when running in development mode. Ensure `ENVIRONMENT=development` in your local launcher.

### Issue 3: Port 8000 Blocked by Local Windows Firewall
- **Cause:** Windows Defender Firewall prompts for local access on first launch.
- **Solution:** If prompted, allow private network access for Python. Cloudflare Tunnel connects via outbound traffic (ports 7844 / 443), so no inbound router ports ever need to be opened.
