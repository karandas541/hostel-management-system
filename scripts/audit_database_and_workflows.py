"""
Audit all database tables, columns, foreign keys, row counts, and departmental workflows.
"""

import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "database", "hostel.db")

def audit():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name")
    tables = [r[0] for r in cur.fetchall()]

    print(f"=== DATABASE AUDIT: {len(tables)} TABLES ===")
    for t in tables:
        cur.execute(f"PRAGMA table_info('{t}')")
        cols = [f"{c[1]} ({c[2]})" for c in cur.fetchall()]
        cur.execute(f"PRAGMA foreign_key_list('{t}')")
        fks = [f"{fk[3]} -> {fk[2]}({fk[4]})" for fk in cur.fetchall()]
        cur.execute(f"SELECT count(*) FROM '{t}'")
        cnt = cur.fetchone()[0]
        fk_str = ", ".join(fks) if fks else "None"
        print(f"Table: {t:28} | Rows: {cnt:4} | Columns: {len(cols):2} | FKs: {fk_str}")

    conn.close()

if __name__ == "__main__":
    audit()
