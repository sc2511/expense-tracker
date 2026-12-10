"""一次性迁移：record.amount(REAL, 元) -> record.amount_cents(INTEGER, 分)。

可以重复执行：检测到 amount_cents 已存在就直接退出。
运行前自动备份 records.db -> records.db.bak
"""
import shutil
import sqlite3
from decimal import Decimal, ROUND_HALF_UP

DB = "records.db"


def to_cents(amount) -> int:
    return int((Decimal(str(amount)) * 100).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


conn = sqlite3.connect(DB)
cur = conn.cursor()

cols = [row[1] for row in cur.execute("PRAGMA table_info(records)")]
if "amount_cents" in cols:
    print("已经迁移过，跳过")
    conn.close()
    raise SystemExit

shutil.copy(DB, DB + ".bak")
print("已备份 ->", DB + ".bak")

rows = cur.execute("SELECT id, amount FROM records").fetchall()
print("待迁移记录:", len(rows), "条")

cur.execute("ALTER TABLE records RENAME TO records_old")
cur.execute("""
    CREATE TABLE records (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        date TEXT NOT NULL,
        amount_cents INTEGER NOT NULL,
        category TEXT NOT NULL,
        note TEXT
    )
""")
for rid, amount in rows:
    cur.execute("""
        INSERT INTO records (id, date, amount_cents, category, note)
        SELECT id, date, ?, category, note FROM records_old WHERE id = ?
    """, (to_cents(amount), rid))
cur.execute("DROP TABLE records_old")
conn.commit()

print("迁移后记录:", cur.execute("SELECT COUNT(*) FROM records").fetchone()[0], "条")
print("迁移后合计:", cur.execute("SELECT SUM(amount_cents) FROM records").fetchone()[0], "分")
conn.close()
