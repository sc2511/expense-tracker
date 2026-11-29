import sqlite3

conn = sqlite3.connect("records.db")
cur = conn.cursor()
cur.execute("""
    SELECT category, SUM(amount) AS total
    FROM records
    WHERE date LIKE '2026-11%'
    GROUP BY category
    ORDER BY total DESC
""")
for row in cur.fetchall():
    print(row)

conn.close()
