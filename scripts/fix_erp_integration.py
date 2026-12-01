"""
Script to fix housekeeping_tasks insert in erp_integration_service.py.
"""

with open("services/erp_integration_service.py", "r", encoding="utf-8") as f:
    text = f.read()

old_insert = """        # Schedule inspection task for Housekeeping
        cur.execute(\"\"\"
            INSERT INTO housekeeping_tasks (area_name, task_type, scheduled_date, scheduled_time, status, inspector_notes)
            VALUES (?, 'Room Readiness Inspection', ?, '10:00 AM', 'Scheduled', 'Verify bed setup, linen, and fixtures for new resident.')
        \"\"\", (f"Room {room_number}", today_str))"""

new_insert = """        # Schedule inspection task for Housekeeping
        cur.execute(\"\"\"
            INSERT INTO housekeeping_tasks (area_name, task_type, assigned_staff_name, scheduled_date, scheduled_time, status, inspector_notes)
            VALUES (?, 'Room Readiness Inspection', 'Housekeeping Custodian', ?, '10:00 AM', 'Scheduled', 'Verify bed setup, linen, and fixtures for new resident.')
        \"\"\", (f"Room {room_number}", today_str))"""

if old_insert in text:
    text = text.replace(old_insert, new_insert, 1)
    with open("services/erp_integration_service.py", "w", encoding="utf-8") as f:
        f.write(text)
    print("Replaced successfully!")
else:
    print("old_insert not found, trying normalized newlines...")
    text = text.replace("\r\n", "\n")
    old_insert = old_insert.replace("\r\n", "\n")
    new_insert = new_insert.replace("\r\n", "\n")
    if old_insert in text:
        text = text.replace(old_insert, new_insert, 1)
        with open("services/erp_integration_service.py", "w", encoding="utf-8") as f:
            f.write(text)
        print("Replaced successfully after newline normalization!")
    else:
        print("Still not found!")
