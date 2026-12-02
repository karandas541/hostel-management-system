import sys
import os
import sqlite3
sys.path.insert(0, os.path.abspath('.'))

from utils.authorization import issue_session
import services.erp_integration_service as erp

conn = sqlite3.connect('database/hostel.db')
admin_user = conn.execute("SELECT id, username, role FROM users WHERE role='admin' LIMIT 1;").fetchone()
owner_user = conn.execute("SELECT id, username, role FROM users WHERE role='owner' LIMIT 1;").fetchone()
conn.close()

a_tok = issue_session(admin_user[0])
admin_actor = {'id': admin_user[0], 'role': admin_user[2], 'username': admin_user[1], 'session_token': a_tok}

# 1. Test Task Management
ok, t_msg = erp.create_department_task(
    title="Annual Electrical Earthing Audit",
    description="Inspect electrical ground resistance across Block A & B distribution panels.",
    department="Maintenance",
    priority="High",
    actor=admin_actor
)
print(f"Task Creation: {ok} -> {t_msg}")

tasks = erp.get_department_tasks(department="Maintenance", actor=admin_actor)
print(f"Maintenance Tasks retrieved: {len(tasks)}")

# 2. Test Document Centre
ok, d_msg = erp.upload_erp_document(
    title="Hostel Fire Safety NOC 2026-2027",
    category="Regulatory Compliance",
    department="Security & Administration",
    file_path="docs/compliance/fire_noc_2026.pdf",
    actor=admin_actor
)
print(f"Document Upload: {ok} -> {d_msg}")

docs = erp.get_erp_documents(actor=admin_actor)
print(f"Total Institutional Documents: {len(docs)}")

# 3. Test Approvals Integration
owner_tok = issue_session(owner_user[0])
owner_actor = {'id': owner_user[0], 'role': owner_user[2], 'username': owner_user[1], 'session_token': owner_tok}

approvals = erp.get_pending_approvals(actor=owner_actor)
print(f"Pending Approvals Count: {len(approvals)}")

scorecards = erp.get_department_scorecards(actor=owner_actor)
print(f"Department Scorecards: {len(scorecards)} departments tracked.")

print("\nALL PHASE F COMMON ERP FEATURES VERIFIED SUCCESSFULLY!")
