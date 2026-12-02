import sqlite3
import os

DB_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "database", "hostel.db"))
conn = sqlite3.connect(DB_PATH)

print("=" * 60)
print("DATABASE HEALTH & INTEGRITY REPORT")
print(f"File: {DB_PATH}")
print(f"Size: {os.path.getsize(DB_PATH):,} bytes")
print("=" * 60)

# Integrity Check
int_check = conn.execute("PRAGMA integrity_check").fetchone()[0]
print(f"PRAGMA integrity_check: {int_check}")

# Foreign Key Check
fk_errors = conn.execute("PRAGMA foreign_key_check").fetchall()
print(f"PRAGMA foreign_key_check violations: {len(fk_errors)}")

# Table list and row counts
tables = conn.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name").fetchall()
print(f"\nTotal Registered Tables: {len(tables)}")
for (t,) in tables:
    count = conn.execute(f"SELECT count(*) FROM {t}").fetchone()[0]
    print(f" - {t:<28}: {count:>6} rows")

# Indexes
indexes = conn.execute("SELECT name FROM sqlite_master WHERE type='index'").fetchall()
print(f"\nTotal Indexes: {len(indexes)}")

conn.close()
