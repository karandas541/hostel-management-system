# Academic Deployment & Evaluation Architecture Guide

This guide documents the **₹0 budget deployment architecture** for the **Hostel Management System (HMS)** designed for academic evaluations, college project vivas, and remote reviewer inspections.

---

## 1. Architectural Strategy: ₹0 Budget & Zero Data Loss

In accordance with academic submission guidelines and a strict **₹0 hosting budget**, the deployment avoids ephemeral cloud free tiers (such as Render Free or Vercel) which wipe SQLite databases on restart. Instead, the project implements a **Dual-Layer Evaluation Architecture**:

```mermaid
flowchart TD
    subgraph Host["Student Machine (Localhost)"]
        DB[(database/hostel.db)]
        FastAPI["FastAPI Backend (:8000)"]
        React["React Production Build"]
        DB <--> FastAPI
        FastAPI <--> React
    end

    subgraph Layer1["Primary: College Lab & Viva (LAN / Hotspot)"]
        Laptop["Student Laptop (Projector / Viva)"]
        WiFi["College Wi-Fi / Mobile Hotspot"]
        Phone["Examiner Smartphone / Tablet"]
        FastAPI --> Laptop
        FastAPI --> WiFi --> Phone
    end

    subgraph Layer2["Secondary: Temporary Remote Review (Cloudflare Tunnel)"]
        Tunnel["Cloudflare Quick Tunnel (cloudflared)"]
        PublicURL["Temporary Public HTTPS URL (trycloudflare.com)"]
        ExternalProf["External Evaluator (At Home)"]
        FastAPI --> Tunnel --> PublicURL --> ExternalProf
    end
```

### Key Benefits:
- **100% Free Forever:** Zero credit cards, zero trial conversions, and zero unexpected charges.
- **Permanent SQLite Persistence:** All admissions, complaints, leaves, and fee payments are saved directly to your local SSD.
- **Zero Cold Starts:** Instant sub-millisecond query responses in front of examiners.
- **Offline Capable:** Works without internet over local Wi-Fi or mobile hotspot.

---

## 2. Layer 1: College Viva & Lab Demonstration (Primary)

The primary evaluation mode uses the one-click local production launcher:

```cmd
start_hostel.bat
```

### Multi-Device Testing:
1. Connect the host laptop and the examiner's device to the **same Wi-Fi network** or **personal mobile hotspot**.
2. The launcher automatically displays the LAN IP:
   ```text
   * College LAN/Wi-Fi: http://192.168.1.35:8000
   ```
3. Examiners can open `http://<LAN_IP>:8000` in their mobile browsers to test role portals (e.g. Student, Parent, Security Guard) in real-time.

---

## 3. Layer 2: Optional Remote Review via Cloudflare Quick Tunnel (Secondary)

If an external examiner requires remote online access:

> [!NOTE]
> Cloudflare Quick Tunnel is **strictly optional and temporary**. It is activated only on-demand during live review sessions and does not constitute permanent production hosting.

### How it works:
1. Ensure the local server is running (`start_hostel.bat`).
2. Run the temporary quick tunnel:
   ```cmd
   cloudflared tunnel --url http://localhost:8000
   ```
3. Cloudflare generates a temporary public HTTPS URL (e.g., `https://random-word.trycloudflare.com`).
4. Share the URL with the reviewer. All database writes commit to your local `database/hostel.db`.
5. Press `Ctrl + C` in the tunnel window to close external access immediately when the review ends.

---

## 4. Disaster Recovery & Backup Strategy

### Local Hot Backups (`scripts/backup_db.py`)
- Takes non-locking live SQLite snapshots using the native `connection.backup()` API.
- Automatically verifies database integrity (`PRAGMA integrity_check`).
- Stored locally at `database/backups/`.
- Maintains a rolling 7-backup retention policy.

```powershell
.\.venv\Scripts\python.exe scripts/backup_db.py
```

### Compressed Off-Site Archive (`scripts/offsite_backup.py`)
- Compresses the latest hot backup using `gzip` (achieving ~88.7% size reduction).
- Stages archives in `database/backups/offsite_exports/`.
- Supports optional automated upload to S3 or Cloudflare R2 if credentials are provided in `.env`.
