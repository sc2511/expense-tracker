import sqlite3

conn = sqlite3.connect("records.db")
cur = conn.cursor()

cur.execute("""
    CREATE TABLE IF NOT EXISTS records (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        date TEXT NOT NULL,
        amount REAL NOT NULL,
        category TEXT NOT NULL,
        note TEXT
    )
""")
cur.execute("SELECT COUNT(*) FROM records")
count = cur.fetchone()[0]
if count > 0:
    print(f"库里已有 {count} 条，跳过迁移")
else:
    with open("records.txt", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            parts = line.split(",", 3)
            cur.execute(
                "INSERT INTO records (date, amount, category, note) VALUES (?, ?, ?, ?)",
                (parts[0], float(parts[1]), parts[2], parts[3]),
            )
    conn.commit()
    print("重查一次再打印")
conn.close()
