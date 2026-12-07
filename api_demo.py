import sqlite3
import datetime
from pathlib import Path

from pydantic import BaseModel
from fastapi import FastAPI, HTTPException
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.staticfiles import StaticFiles

STATIC_DIR = Path(__file__).parent / "static" / "swagger"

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
    sql = "SELECT id, date, amount, category, note FROM records"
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
    conn = sqlite3.connect("records.db")
    cur = conn.cursor()
    cur.execute(sql, params)
    rows = cur.fetchall()
    conn.close()
    records = []
    for row in rows:
        records.append({
            "id": row[0],
            "date": row[1],
            "amount": row[2],
            "category": row[3],
            "note": row[4]
        })
    return records

@app.get("/summary")
def show_summary():
    conn = sqlite3.connect("records.db")
    cur = conn.cursor()
    cur.execute("SELECT category, SUM(amount) AS total FROM records GROUP BY category ORDER BY total DESC")
    rows = cur.fetchall()
    conn.close()
    summary = []
    total = 0
    for row in rows:
        summary.append({
            "category": row[0],
            "total": row[1]
        })
        total +=row[1]
    return {
            "items": summary,
            "total": round(total, 2)
        }

class RecordIn(BaseModel):
    amount: float
    category: str
    note:str
@app.post("/records")
def add_record(record: RecordIn):
    date_str = datetime.datetime.today().strftime("%Y-%m-%d")
    conn = sqlite3.connect("records.db")
    cur =conn.cursor()
    cur.execute("INSERT INTO records (date, amount, category, note) VALUES (?, ?, ?, ?)",
                (date_str, record.amount, record.category, record.note,)
                )
    conn.commit()
    conn.close()
    return {"msg": "已记录"}

@app.delete("/records/{record_id}")
def delete_record(record_id: int):
    conn = sqlite3.connect("records.db")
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
    conn = sqlite3.connect("records.db")
    cur = conn.cursor()
    cur.execute("""
    SELECT date, SUM(amount), COUNT(*)
    FROM records
    WHERE date LIKE ?
    GROUP BY date
    ORDER BY date
    """,(month + "-%",))
    rows = cur.fetchall()
    conn.close()
    days = []
    total = 0
    for day, money, n in rows:
        days.append({
            "date":day,
            "count":n,
            "total":money
        })
        total += money
    return {"days": days, "total": round(total,2)}

@app.get("/records/top")
def get_top():
    conn = sqlite3.connect("records.db")
    cur = conn.cursor()
    cur.execute("""
    SELECT id, date, amount, category, note
    FROM records
    ORDER BY amount DESC
    LIMIT 1
    """)
    row = cur.fetchone()
    conn.close()
    if row is None:
        return {"msg": "还没有记录"}
    return {
        "id": row[0],
        "date": row[1],
        "amount": row[2],
        "category": row[3],
        "note": row[4],
    }
