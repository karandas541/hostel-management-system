import sqlite3
import os

db_path = 'database/hostel.db'
conn = sqlite3.connect(db_path)
cur = conn.cursor()
cur.execute("PRAGMA integrity_check;")
integrity = cur.fetchone()[0]
cur.execute("PRAGMA foreign_key_check;")
fks = cur.fetchall()
cur.execute("SELECT count(*) FROM sqlite_master WHERE type='table';")
table_count = cur.fetchone()[0]
conn.close()

print(f"DATABASE FINAL QA CHECK:")
print(f"  Path: {db_path}")
print(f"  Integrity Check: {integrity}")
print(f"  Foreign Key Violations: {len(fks)}")
print(f"  Total Tables: {table_count}")
