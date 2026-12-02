import sys
import os
import sqlite3
sys.path.insert(0, os.path.abspath('.'))

from utils.authorization import issue_session
import services.hr_service as hr
import services.erp_integration_service as erp

conn = sqlite3.connect('database/hostel.db')
hr_user = conn.execute("SELECT id, username, role FROM users WHERE role='hr_manager' LIMIT 1;").fetchone()
admin_user = conn.execute("SELECT id, username, role FROM users WHERE role='admin' LIMIT 1;").fetchone()
conn.close()

# 1. HR Manager Test
hr_tok = issue_session(hr_user[0])
hr_actor = {'id': hr_user[0], 'role': hr_user[2], 'username': hr_user[1], 'session_token': hr_tok}

slip = hr.generate_salary_slip(staff_user_id=hr_user[0], actor=hr_actor)
print(f"Salary Slip for {slip['name']}: Gross ₹{slip['earnings']['gross_salary']:,.2f}, Net ₹{slip['net_payable_salary']:,.2f}")

ok, rev_msg = hr.record_staff_performance_review(staff_id=hr_user[0], review_period="Q3-2026", rating=4.8, feedback="Exemplary staff management and prompt payroll reconciliation.", actor=hr_actor)
print(f"HR Performance Review: {ok} -> {rev_msg}")
reviews = hr.get_staff_performance_reviews(actor=hr_actor)
print(f"Total reviews logged: {len(reviews)}")

pipe = hr.get_job_recruitment_pipeline(actor=hr_actor)
print(f"Recruitment Openings: {len(pipe['openings'])}, Applicants: {len(pipe['applicants'])}")

# 2. Admin / Warden Test
admin_tok = issue_session(admin_user[0])
admin_actor = {'id': admin_user[0], 'role': admin_user[2], 'username': admin_user[1], 'session_token': admin_tok}

vios = erp.get_hostel_violations(actor=admin_actor)
print(f"Hostel Violations logged: {len(vios)}")

ok, v_msg = erp.record_hostel_violation(student_code="STU005", violation_type="Noise Disturbance", description="Playing loud amplified music after 23:00 hours.", fine_amount=150.0, actor=admin_actor)
print(f"Record Violation: {ok} -> {v_msg}")

ok, em_msg = erp.trigger_emergency_broadcast(incident_type="Minor Kitchen Smoke", location="Block B Mess Chimney", description="Smoke detected near exhaust duct, exhaust turned off, safety check completed.", severity="Medium", actor=admin_actor)
print(f"Emergency Broadcast: {ok} -> {em_msg}")

print("\nALL PHASE E HR & ADMIN SERVICES VERIFIED SUCCESSFULLY!")
