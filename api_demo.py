import os
import sqlite3
import datetime
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

from pydantic import BaseModel
from fastapi import FastAPI, HTTPException
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.staticfiles import StaticFiles

STATIC_DIR = Path(__file__).parent / "static" / "swagger"

DB_PATH = os.environ.get("DB_PATH", "records.db")


def get_conn():
    return sqlite3.connect(DB_PATH)


def init_db():
    conn = get_conn()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            amount_cents INTEGER NOT NULL,
            category TEXT NOT NULL,
            note TEXT
        )
    """)
    conn.commit()
    conn.close()


def to_cents(amount) -> int:
    """元 → 分。必须经 str 再进 Decimal，否则 float 的二进制误差会带进来。"""
    return int((Decimal(str(amount)) * 100).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def cents_to_yuan(cents: int) -> str:
    """分 → 元字符串，永远两位小数。"""
    return f"{cents // 100}.{cents % 100:02d}"

app = FastAPI(docs_url=None)

from fastapi.responses import FileResponse

app.mount("/swagger-static", StaticFiles(directory=STATIC_DIR), name="swagger-static")


@app.get("/",include_in_schema=False)
def index():
    return FileResponse("index.html")

@app.get("/docs", include_in_schema=False)
def custom_docs():
    return get_swagger_ui_html(
        openapi_url=app.openapi_url,
        title="记账本接口",
        swagger_js_url="/swagger-static/swagger-ui-bundle.js",
        swagger_css_url="/swagger-static/swagger-ui.css",
    )


@app.get("/records")
def get_records(month: str ="", category: str =""):
    sql = "SELECT id, date, amount_cents, category, note FROM records"
    conds = []
    params = []
    if month:
        conds.append("date LIKE ?")
        params.append(month + "-%")
    if category:
        conds.append("category = ?")
        params.append(category)
    if params:
        sql += " WHERE " + " AND ".join(conds)
    sql += " ORDER BY date DESC, id DESC"
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(sql, params)
    rows = cur.fetchall()
    conn.close()
    records = []
    for row in rows:
        records.append({
            "id": row[0],
            "date": row[1],
            "amount": cents_to_yuan(row[2]),
            "category": row[3],
            "note": row[4]
        })
    return records

@app.get("/summary")
def show_summary():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT category, SUM(amount_cents) AS total FROM records GROUP BY category ORDER BY total DESC")
    rows = cur.fetchall()
    conn.close()
    summary = []
    total_cents = 0
    for row in rows:
        summary.append({
            "category": row[0],
            "total": cents_to_yuan(row[1])
        })
        total_cents += row[1]
    return {
            "items": summary,
            "total": cents_to_yuan(total_cents)
        }

class RecordIn(BaseModel):
    amount: float
    category: str
    note:str
@app.post("/records")
def add_record(record: RecordIn):
    date_str = datetime.datetime.today().strftime("%Y-%m-%d")
    conn = get_conn()
    cur =conn.cursor()
    cur.execute("INSERT INTO records (date, amount_cents, category, note) VALUES (?, ?, ?, ?)",
                (date_str, to_cents(record.amount), record.category, record.note,)
                )
    new_id = cur.lastrowid
    conn.commit()
    conn.close()
    return {"id": new_id, "msg": "已记录", "date": date_str}

@app.delete("/records/{record_id}")
def delete_record(record_id: int):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("DELETE FROM records WHERE id = ?",
                (record_id,)
                )
    if cur.rowcount == 0:
        conn.close()
        raise HTTPException(status_code=404, detail="没有这条记录")
    conn.commit()
    conn.close()
    return {"msg": "已删除", "id": record_id}

@app.get("/daysummary")
def get_daysummary(month: str):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
    SELECT date, SUM(amount_cents), COUNT(*)
    FROM records
    WHERE date LIKE ?
    GROUP BY date
    ORDER BY date
    """,(month + "-%",))
    rows = cur.fetchall()
    conn.close()
    days = []
    total_cents = 0
    for day, money, n in rows:
        days.append({
            "date":day,
            "count":n,
            "total":cents_to_yuan(money)
        })
        total_cents += money
    return {"days": days, "total": cents_to_yuan(total_cents)}

@app.get("/records/top")
def get_top():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
    SELECT id, date, amount_cents, category, note
    FROM records
    ORDER BY amount_cents DESC
    LIMIT 1
    """)
    row = cur.fetchone()
    conn.close()
    if row is None:
        return {"msg": "还没有记录"}
    return {
        "id": row[0],
        "date": row[1],
        "amount": cents_to_yuan(row[2]),
        "category": row[3],
        "note": row[4],
    }
