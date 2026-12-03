import sqlite3

conn = sqlite3.connect("records.db")
cur = conn.cursor()
cur.execute("SELECT date, amount FROM records WHERE date LIKE ?", ("2026-1%",))
for row in cur.fetchall():
    print(row)
conn.close()
