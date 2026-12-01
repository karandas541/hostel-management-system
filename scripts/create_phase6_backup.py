import sqlite3
import shutil
import datetime
import os
from pathlib import Path

# Verify db
db_file = Path('database/hostel.db')
assert db_file.exists(), 'database/hostel.db does not exist!'
conn = sqlite3.connect(db_file)
cur = conn.cursor()
integrity = cur.execute('PRAGMA integrity_check').fetchone()[0]
fk_check = cur.execute('PRAGMA foreign_key_check').fetchall()
tables = [r[0] for r in cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'").fetchall()]
user_count = cur.execute("SELECT count(*) FROM users").fetchone()[0]
conn.close()

print(f"Database file: {db_file} ({db_file.stat().st_size} bytes)")
print(f"Integrity check: {integrity}")
print(f"Foreign key check violations count: {len(fk_check)}")
print(f"Table count: {len(tables)}")
print(f"User count: {user_count}")

# Create safety backup
os.makedirs('database/backups', exist_ok=True)
timestamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
backup_path = f'database/backups/hostel_backup_{timestamp}_pre_phase6.db'
shutil.copy2(db_file, backup_path)

# Verify backup
backup_conn = sqlite3.connect(backup_path)
backup_cur = backup_conn.cursor()
backup_integrity = backup_cur.execute('PRAGMA integrity_check').fetchone()[0]
backup_tables = len(backup_cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'").fetchall())
backup_conn.close()

print(f"Created verified backup: {backup_path}")
print(f"Backup integrity check: {backup_integrity}")
print(f"Backup table count: {backup_tables}")
assert backup_integrity == 'ok', "Backup integrity check failed!"
assert backup_tables == len(tables), "Backup table count mismatch!"
print("[SUCCESS] Pre-Phase 6 safety backup is verified and valid.")
