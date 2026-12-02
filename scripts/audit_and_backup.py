import sqlite3
import shutil
import os
from datetime import datetime

timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
src = 'database/hostel.db'
dst = f'database/backups/hostel_backup_{timestamp}_pre_feature_expansion.db'
shutil.copy2(src, dst)

conn = sqlite3.connect(dst)
cur = conn.cursor()
cur.execute('PRAGMA integrity_check;')
res = cur.fetchone()[0]
cur.execute('PRAGMA foreign_key_check;')
fks = cur.fetchall()
cur.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name;")
tables = [r[0] for r in cur.fetchall()]

# Get table row counts
counts = {}
for t in tables:
    try:
        cur.execute(f"SELECT count(*) FROM {t};")
        counts[t] = cur.fetchone()[0]
    except Exception as e:
        counts[t] = str(e)

conn.close()

print(f"BACKUP CREATED: {dst}")
print(f"Integrity: {res}, FK Violations: {len(fks)}, Total Tables: {len(tables)}")
print("\n--- TABLE ROW COUNTS ---")
for t in sorted(tables):
    print(f"  {t}: {counts[t]}")
