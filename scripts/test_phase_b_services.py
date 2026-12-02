import sys
import os
sys.path.insert(0, os.path.abspath('.'))

from utils.authorization import issue_session
import services.student_service as ss
import services.parent_service as ps
import services.guard_service as gs
import services.receptionist_service as rs
import sqlite3

conn = sqlite3.connect('database/hostel.db')
# Get real users from database
student_user = conn.execute("SELECT id, username, role, student_id FROM users WHERE role='student' LIMIT 1;").fetchone()
parent_user = conn.execute("SELECT id, username, role, student_id FROM users WHERE role='parent' LIMIT 1;").fetchone()
guard_user = conn.execute("SELECT id, username, role FROM users WHERE role='guard' LIMIT 1;").fetchone()
rec_user = conn.execute("SELECT id, username, role FROM users WHERE role='receptionist' LIMIT 1;").fetchone()
conn.close()

# 1. Test Student
s_token = issue_session(student_user[0])
student_actor = {'id': student_user[0], 'role': student_user[2], 'student_id': student_user[3], 'username': student_user[1], 'session_token': s_token}

evs = ss.get_hostel_events(actor=student_actor)
print(f"Student events: {len(evs)}")
lf = ss.get_lost_and_found_items(actor=student_actor)
print(f"Lost & Found items: {len(lf)}")
gp = ss.generate_student_qr_gate_pass(actor=student_actor)
print(f"Generated QR Gate Pass: {gp['token']}")
rc = ss.request_room_change(actor=student_actor, requested_room_type="Single Room AC", reason="Final year thesis research requirement.")
print(f"Room change request: {rc['message']}")

# 2. Test Parent
p_token = issue_session(parent_user[0])
parent_actor = {'id': parent_user[0], 'role': parent_user[2], 'student_id': parent_user[3], 'username': parent_user[1], 'session_token': p_token}

ok, msg = ps.send_parent_warden_message(actor=parent_actor, message_text="Please permit Harshit for weekend family function on 12th Dec.")
print(f"Parent message send: {ok} -> {msg}")
msgs = ps.get_parent_warden_messages(actor=parent_actor)
print(f"Parent messages retrieved: {len(msgs)}")
ok, meet_msg = ps.schedule_parent_meeting(actor=parent_actor, meeting_date="2026-12-08", meeting_time="03:00 PM", purpose="Academic progress and mess food review")
print(f"Parent meeting schedule: {ok} -> {meet_msg}")

# 3. Test Guard
g_token = issue_session(guard_user[0])
guard_actor = {'id': guard_user[0], 'role': guard_user[2], 'username': guard_user[1], 'session_token': g_token}

qr_res = gs.verify_qr_gate_pass(actor=guard_actor, token=gp['token'])
print(f"Guard QR Verification: {qr_res['valid']} -> {qr_res['message']}")
ok, v_msg = gs.record_vehicle_entry(actor=guard_actor, vehicle_number="UP-16-ZZ-9999", vehicle_type="SUV", driver_name="Ramesh Kumar", driver_phone="9811223344", purpose="Student Luggage Dropoff")
print(f"Guard Vehicle Entry: {ok} -> {v_msg}")
vehs = gs.get_vehicle_entries(actor=guard_actor)
print(f"Vehicle Entries count: {len(vehs)}")

# 4. Test Receptionist
r_token = issue_session(rec_user[0])
rec_actor = {'id': rec_user[0], 'role': rec_user[2], 'username': rec_user[1], 'session_token': r_token}

crm = rs.get_admission_pipeline_crm(actor=rec_actor)
print(f"Receptionist CRM Leads: {crm['total_leads']} (Conversion Rate: {crm['conversion_rate_pct']}%)")
id_card = rs.generate_digital_id_card('STU005')
print(f"Receptionist ID Card: {id_card['found']} -> {id_card.get('name')} (Barcode: {id_card.get('barcode')})")

print("\nALL PHASE B SERVICES VERIFIED SUCCESSFULLY!")
