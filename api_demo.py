import sqlite3
import datetime

from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()


@app.get("/")
def hello():
    return {"msg": "记账本接口跑起来了"}


@app.get("/records")
def get_records(month: str =""):
    conn = sqlite3.connect("records.db")
    cur = conn.cursor()
    cur.execute("SELECT date, amount, category, note FROM records ORDER BY id")
    if month == "":
        cur.execute("SELECT date, amount, category, note FROM records ORDER BY id")
    else:
        cur.execute("SELECT date, amount, category, note FROM records WHERE date LIKE ? ORDER BY id",
                    (month + "-%",)
                    )
    rows = cur.fetchall()
    conn.close()
    records = []
    for row in rows:
        records.append({
            "date": row[0],
            "amount": row[1],
            "category": row[2],
            "note": row[3],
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