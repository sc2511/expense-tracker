import sqlite3

conn = sqlite3.connect("records.db")
cur = conn.cursor()
cur.execute("""
     SELECT date, amount, category, note
     FROM records
     ORDER BY amount DESC
     LIMIT 1
""")
for row in cur:
    print(row)


conn.close()
