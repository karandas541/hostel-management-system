import sqlite3
import os

db_path = 'database/backups/hostel_backup_20261129_221527_phase11_freeze.db'
conn = sqlite3.connect(db_path)
integrity = conn.execute("PRAGMA integrity_check;").fetchone()[0]
fks = conn.execute("PRAGMA foreign_key_check;").fetchall()
table_count = conn.execute("SELECT count(*) FROM sqlite_master WHERE type='table';").fetchone()[0]
conn.close()

zip_path = 'backups_source/HostelManagementSystem_Source_Phase11_Freeze_20261129_221527.zip'
zip_size_mb = os.path.getsize(zip_path) / (1024 * 1024)

print(f"DATABASE FREEZE CHECK:")
print(f"  Path: {db_path}")
print(f"  Integrity Check: {integrity}")
print(f"  Foreign Key Violations: {len(fks)}")
print(f"  Total Tables: {table_count}")
print(f"SOURCE ARCHIVE CHECK:")
print(f"  Path: {zip_path}")
print(f"  Size: {zip_size_mb:.2f} MB")
