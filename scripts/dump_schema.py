import sqlite3

conn = sqlite3.connect('database/hostel.db')
cur = conn.cursor()
cur.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name;")
tables = [r[0] for r in cur.fetchall()]

with open('docs/current_schema_dump.txt', 'w', encoding='utf-8') as f:
    f.write(f"TOTAL TABLES: {len(tables)}\n\n")
    for t in tables:
        cur.execute(f"PRAGMA table_info({t});")
        cols = cur.fetchall()
        f.write(f"=== {t} ({len(cols)} columns) ===\n")
        for c in cols:
            # cid, name, type, notnull, dflt_value, pk
            f.write(f"  {c[1]} {c[2]} {'NOT NULL' if c[3] else ''} {'DEFAULT ' + str(c[4]) if c[4] is not None else ''} {'PK' if c[5] else ''}\n")
        f.write("\n")

print(f"Schema dumped successfully for {len(tables)} tables to docs/current_schema_dump.txt")
conn.close()
