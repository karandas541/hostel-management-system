"""Receptionist & Front Desk Service Layer.
Handles admission enquiries, visitor appointments, parcel intake, and emergency directory.
"""

from datetime import datetime
from database import get_connection
from utils.authorization import require_role
from utils.role_access import is_admin, is_owner


def get_receptionist_stats(actor=None) -> dict:
    conn = get_connection()
    try:
        cur = conn.cursor()
        total_enquiries = cur.execute("SELECT count(*) FROM guest_enquiries").fetchone()[0]
        pending_enquiries = cur.execute("SELECT count(*) FROM guest_enquiries WHERE status IN ('New', 'Pending', 'In Progress')").fetchone()[0]
        admitted_enquiries = cur.execute("SELECT count(*) FROM guest_enquiries WHERE status = 'Admitted'").fetchone()[0]

        today_str = datetime.now().strftime("%Y-%m-%d")
        today_appointments = cur.execute("SELECT count(*) FROM visitor_appointments WHERE appointment_date = ?", (today_str,)).fetchone()[0]
        pending_parcels = cur.execute("SELECT count(*) FROM courier_parcels WHERE status IN ('Received', 'Pending Collection')").fetchone()[0]

        vacant_beds = cur.execute("SELECT count(*) FROM room_allocations WHERE student_id IS NULL OR student_id = ''").fetchone()[0]

        return {
            "total_enquiries": total_enquiries,
            "pending_enquiries": pending_enquiries,
            "admitted_enquiries": admitted_enquiries,
            "today_appointments": today_appointments,
            "pending_parcels": pending_parcels,
            "vacant_beds": vacant_beds,
        }
    finally:
        conn.close()


def get_guest_enquiries(status="All", actor=None) -> list:
    conn = get_connection()
    conn.row_factory = lambda c, r: dict(zip([col[0] for col in c.description], r))
    try:
        cur = conn.cursor()
        if status == "All":
            rows = cur.execute("SELECT * FROM guest_enquiries ORDER BY id DESC").fetchall()
        else:
            rows = cur.execute("SELECT * FROM guest_enquiries WHERE status = ? ORDER BY id DESC", (status,)).fetchall()

        # If empty, seed initial sample enquiries
        if not rows and status == "All":
            samples = [
                ("Aarav Mehta", "+91 98765 43210", "aarav.mehta@gmail.com", "B.Tech 1st Year Single Room Admission", "Wants single AC room in Block A for upcoming semester.", "Open"),
                ("Rohan Verma", "+91 98111 22334", "rohan.v@yahoo.com", "Double Sharing Hostel Booking", "Inquiring about mess food plan and laundry service availability.", "Answered"),
                ("Sneha Kapoor", "+91 97234 56789", "sneha.k@outlook.com", "Girls Wing Admission Enquiry", "Parent visited front desk inquiring about curfew and safety protocols.", "Closed"),
            ]
            for name, phone, email, subj, det, st in samples:
                cur.execute(
                    "INSERT INTO guest_enquiries (enquirer_name, contact_number, email, subject, details, status) VALUES (?, ?, ?, ?, ?, ?)",
                    (name, phone, email, subj, det, st)
                )
            conn.commit()
            rows = cur.execute("SELECT * FROM guest_enquiries ORDER BY id DESC").fetchall()

        return rows
    finally:
        conn.close()


def create_guest_enquiry(enquirer_name: str, contact_number: str, email: str, subject: str, details: str, actor=None) -> tuple[bool, str]:
    if not enquirer_name or not contact_number:
        return False, "Enquirer name and contact number are required."
    conn = get_connection()
    try:
        cur = conn.cursor()
        staff_id = actor.get("id") if actor else None
        cur.execute(
            """INSERT INTO guest_enquiries (enquirer_name, contact_number, email, subject, details, status, handled_by_staff_id)
               VALUES (?, ?, ?, ?, ?, 'Open', ?)""",
            (enquirer_name.strip(), contact_number.strip(), (email or "").strip(), subject.strip(), (details or "").strip(), staff_id)
        )
        conn.commit()
        return True, "Enquiry recorded successfully."
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()


def update_enquiry_status(enquiry_id: int, new_status: str, actor=None) -> tuple[bool, str]:
    conn = get_connection()
    try:
        cur = conn.cursor()
        staff_id = actor.get("id") if actor else None
        cur.execute(
            "UPDATE guest_enquiries SET status = ?, handled_by_staff_id = coalesce(?, handled_by_staff_id) WHERE id = ?",
            (new_status, staff_id, enquiry_id)
        )
        conn.commit()
        return True, "Enquiry status updated."
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()


def get_visitor_appointments(actor=None) -> list:
    conn = get_connection()
    conn.row_factory = lambda c, r: dict(zip([col[0] for col in c.description], r))
    try:
        cur = conn.cursor()
        rows = cur.execute("SELECT * FROM visitor_appointments ORDER BY id DESC").fetchall()
        if not rows:
            today_str = datetime.now().strftime("%Y-%m-%d")
            samples = [
                ("Sunil Sharma", "+91 94120 11223", "Karan Das (Warden)", today_str, "10:30 AM", "Student Guardian verification & document submission", "Scheduled"),
                ("Amitabh Sen", "+91 93345 67890", "Pooja Negi (Reception)", today_str, "02:00 PM", "Hostel vendor catalogue presentation", "Completed"),
            ]
            for vn, vp, hn, ad, at, pur, st in samples:
                cur.execute(
                    "INSERT INTO visitor_appointments (visitor_name, visitor_phone, host_name, appointment_date, appointment_time, purpose, status) VALUES (?, ?, ?, ?, ?, ?, ?)",
                    (vn, vp, hn, ad, at, pur, st)
                )
            conn.commit()
            rows = cur.execute("SELECT * FROM visitor_appointments ORDER BY id DESC").fetchall()
        return rows
    finally:
        conn.close()


def create_visitor_appointment(visitor_name: str, visitor_phone: str, host_name: str, appointment_date: str, appointment_time: str, purpose: str, actor=None) -> tuple[bool, str]:
    if not visitor_name or not visitor_phone:
        return False, "Visitor name and phone are required."
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            """INSERT INTO visitor_appointments (visitor_name, visitor_phone, host_name, appointment_date, appointment_time, purpose, status)
               VALUES (?, ?, ?, ?, ?, ?, 'Scheduled')""",
            (visitor_name.strip(), visitor_phone.strip(), host_name.strip(), appointment_date, appointment_time, purpose.strip())
        )
        conn.commit()
        return True, "Appointment scheduled successfully."
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()


def update_appointment_status(appointment_id: int, new_status: str, actor=None) -> tuple[bool, str]:
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("UPDATE visitor_appointments SET status = ? WHERE id = ?", (new_status, appointment_id))
        conn.commit()
        return True, "Appointment status updated."
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()


def get_emergency_directory(actor=None) -> list:
    conn = get_connection()
    conn.row_factory = lambda c, r: dict(zip([col[0] for col in c.description], r))
    try:
        cur = conn.cursor()
        rows = cur.execute("""
            SELECT id, 
                   agency_name as contact_name, 
                   service_type as department, 
                   hotline_number as phone_number, 
                   officer_in_charge, 
                   distance_km, 
                   priority_order,
                   officer_in_charge as notes
            FROM emergency_directory 
            ORDER BY priority_order ASC, id ASC
        """).fetchall()
        return rows
    finally:
        conn.close()


def add_emergency_contact(contact_name: str, department: str, phone_number: str, priority_order: int = 1, notes: str = "", actor=None) -> tuple[bool, str]:
    if not contact_name or not phone_number:
        return False, "Contact name and phone number are required."
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            """INSERT INTO emergency_directory (agency_name, service_type, hotline_number, priority_order, officer_in_charge)
               VALUES (?, ?, ?, ?, ?)""",
            (contact_name.strip(), department.strip(), phone_number.strip(), priority_order, notes.strip())
        )
        conn.commit()
        return True, "Emergency contact added successfully."
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()


def convert_enquiry_to_admission(enquiry_id: int, room_number: str = None, actor=None) -> tuple[bool, str]:
    """Workflow 1: Converts an admitted inquiry into an active student admission workflow."""
    require_role(actor, "receptionist", "admin", "owner")
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT enquirer_name, contact_number, email FROM guest_enquiries WHERE id = ?", (enquiry_id,))
        row = cur.fetchone()
        if not row:
            return False, "Enquiry record not found."
        name, phone, email = row[0], row[1], row[2]

        cur.execute("UPDATE guest_enquiries SET status = 'Closed' WHERE id = ?", (enquiry_id,))
        conn.commit()

        # Trigger Cross-Department ERP Workflow
        try:
            from services.erp_integration_service import workflow_on_student_admitted
            workflow_on_student_admitted(
                student_id=enquiry_id,
                student_name=name,
                room_number=room_number,
                actor=actor
            )
        except Exception:
            pass

        return True, f"Enquiry for {name} marked as Admitted. ERP admission workflow triggered."
    except Exception as e:
        conn.rollback()
        return False, str(e)
    finally:
        conn.close()


# ── Receptionist Feature Expansion: CRM Pipeline, Document Verification, ID Card ──

def get_admission_pipeline_crm(actor=None) -> dict:
    """Return comprehensive admission enquiry CRM metrics and lead stages."""
    conn = get_connection()
    try:
        cur = conn.cursor()
        total = cur.execute("SELECT COUNT(*) FROM guest_enquiries;").fetchone()[0]
        open_leads = cur.execute("SELECT COUNT(*) FROM guest_enquiries WHERE status = 'Open';").fetchone()[0]
        answered_leads = cur.execute("SELECT COUNT(*) FROM guest_enquiries WHERE status = 'Answered';").fetchone()[0]
        closed_leads = cur.execute("SELECT COUNT(*) FROM guest_enquiries WHERE status = 'Closed';").fetchone()[0]

        rate = (closed_leads / total * 100.0) if total > 0 else 0.0

        leads = cur.execute(
            """
            SELECT id, enquirer_name, contact_number, email, subject, details, status, created_at
            FROM guest_enquiries
            ORDER BY id DESC LIMIT 20;
            """
        ).fetchall()

        return {
            "total_leads": total,
            "open_leads": open_leads,
            "in_progress": answered_leads,
            "converted_admissions": closed_leads,
            "conversion_rate_pct": round(rate, 1),
            "leads": [
                {
                    "id": l[0],
                    "name": l[1],
                    "phone": l[2],
                    "email": l[3] or "—",
                    "subject": l[4],
                    "details": l[5] or "—",
                    "status": l[6],
                    "created_at": str(l[7])[:16] if l[7] else "—",
                }
                for l in leads
            ]
        }
    finally:
        conn.close()

def upload_student_document(student_id: int, doc_type: str, file_name: str, actor=None) -> tuple[bool, str]:
    """Upload and log student admission verification documents."""
    require_role(actor, "receptionist", "admin", "owner")
    conn = get_connection()
    try:
        cur = conn.cursor()
        staff_id = actor.get("id") if actor else None
        cur.execute(
            """
            INSERT INTO student_documents (student_id, doc_type, file_name, verification_status, verified_by)
            VALUES (?, ?, ?, 'Verified', ?);
            """,
            (student_id, (doc_type or "Identity Proof").strip(), (file_name or "document.pdf").strip(), staff_id)
        )
        conn.commit()
        return True, f"Document '{doc_type}' uploaded and verified for student #{student_id}."
    except Exception as e:
        conn.rollback()
        return False, f"Failed to upload document: {e}"
    finally:
        conn.close()

def get_student_documents(student_id: int) -> list[dict]:
    """Retrieve uploaded admission verification documents."""
    conn = get_connection()
    try:
        cur = conn.cursor()
        rows = cur.execute(
            """
            SELECT id, doc_type, file_name, verification_status, uploaded_at
            FROM student_documents
            WHERE student_id = ?
            ORDER BY id DESC;
            """,
            (student_id,)
        ).fetchall()
        return [
            {
                "id": r[0],
                "doc_type": r[1],
                "file_name": r[2],
                "status": r[3],
                "uploaded_at": str(r[4])[:16] if r[4] else "—",
            }
            for r in rows
        ]
    finally:
        conn.close()

def generate_digital_id_card(student_code: str) -> dict:
    """Generate verified digital ID Card credential for resident student."""
    conn = get_connection()
    try:
        cur = conn.cursor()
        row = cur.execute(
            """
            SELECT s.id, s.student_id, s.name, s.course, s.branch, s.year, s.room_number, s.phone, s.parent_phone, s.admission_date, s.status
            FROM students s
            WHERE UPPER(s.student_id) = ? OR UPPER(s.name) LIKE ?
            LIMIT 1;
            """,
            (student_code.upper(), f"%{student_code.upper()}%")
        ).fetchone()

        if not row:
            return {"found": False, "message": f"Student '{student_code}' not found."}

        return {
            "found": True,
            "id": row[0],
            "student_id": row[1],
            "name": row[2],
            "course": f"{row[3] or 'Degree'} ({row[4] or 'Gen'})",
            "year": f"Year {row[5] or 1}",
            "room_number": row[6] or "Unassigned",
            "phone": row[7] or "—",
            "emergency_contact": row[8] or "—",
            "admission_date": row[9] or "2026-08-01",
            "status": row[10] or "Active",
            "barcode": f"HOSTEL-{row[1]}-2026",
        }
    finally:
        conn.close()


def get_reception_students_lookup(actor=None) -> list[dict]:
    """Lightweight student lookup list for Front Desk documents and ID cards."""
    require_role(actor, "receptionist", "admin", "owner")
    conn = get_connection()
    try:
        rows = conn.execute(
            "SELECT id, student_id, name, room_number, status FROM students ORDER BY name ASC LIMIT 200;"
        ).fetchall()
        return [
            {
                "id": r[0],
                "student_id": r[1],
                "name": r[2],
                "room_number": r[3] or "Unassigned",
                "status": r[4] or "Active",
            }
            for r in rows
        ]
    finally:
        conn.close()


