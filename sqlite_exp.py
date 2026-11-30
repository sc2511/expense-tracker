import sqlite3
conn = sqlite3.connect("records.db")
cur = conn.cursor()
cur.execute("SELECT date, amount, category, note FROM records ORDER BY id")
rows = cur.fetchall()
conn.close()

print("整体类型：", type(rows))
print("条数：", len(rows))
print("第一条：", rows[0])
print("单条类型：", type(rows[0]))
print("金额类型：", type(rows[0][1]), "值：", rows[0][1])