import os
import datetime
import sqlite3


def add_record():
    date_str = datetime.date.today().strftime("%Y-%m-%d")
    while True:
        try:
            cost = float(input("请输入花费的金额(只输入数字，比如23.5)："))
            break
        except ValueError:
            print("金额要输数字，比如23.5")
    while True:
        category = input("分类（吃饭/交通/购物）：").strip()
        if category in ("吃饭", "交通", "购物"):
            break
        print("分类只能是 吃饭 / 交通 / 购物")
    note = input("备注：")
    conn = sqlite3.connect("records.db")
    cur = conn.cursor()
    cur.execute("INSERT INTO records (date, amount, category, note) VALUES (?, ?, ?, ?)",
                (date_str, cost, category, note)
                )
    conn.commit()
    conn.close()
    print("已记录")


def load_records():
    if not os.path.exists("records.txt"):
        return []
    records = []
    with open("records.txt", "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line == "":
                continue
            parts = line.split(",", 3)
            records.append(parts)
    return records


def find_by_daysummary():
    month = input("查哪个月（格式2026-11）：").strip()
    if month =="":
        print("月份不能没空")
        return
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
    if not rows:
        print(f"没有「{month}」的记录")
        return

    total = 0
    for day, money, n in rows:
        y, m, d = day.split("-")
        print(f"{m}月{d}日  共 {n} 笔  {money:.2f} 元")
        total += money
    print(f"本月合计 {total:.2f} 元")

def find_max():
    conn = sqlite3.connect("records.db")
    cur = conn.cursor()
    cur.execute("""
        SELECT date, amount, category, note
        FROM records
        ORDER BY amount DESC
        LIMIT 1
    """)
    row = cur.fetchone()
    conn.close()
    if row is None:
        print("还没有记录")
        return
    print("最贵的一笔：")
    print_row(row)


def print_row(parts):
    y, m, d = parts[0].split("-")
    print(f"{y}年{m}月{d}日  {parts[2]}  {float(parts[1]):.2f} 元 {parts[3]}")


def show_records():
    conn = sqlite3.connect("records.db")
    cur = conn.cursor()
    cur.execute("SELECT date, amount, category, note FROM records ORDER BY id")
    rows = cur.fetchall()
    conn.close()
    if not rows:
        print("还没有记录")
        return
    for parts in rows:
        print_row(parts)


def show_summary():
    conn = sqlite3.connect("records.db")
    cur = conn.cursor()
    cur.execute("""
    SELECT category, SUM(amount) AS total
    FROM records
    GROUP BY category
    ORDER BY total DESC
""")
    total = 0
    for row in cur.fetchall():
        print(f"{row[0]}  共 {row[1]:.2f} 元")
        total += row[1]
    conn.close()
    print(f"合计 {total:.2f} 元")


def find_by_category():
    cat = input("查哪个分类：").strip()
    if cat == "":
        print("分类不能为空")
        return
    conn = sqlite3.connect("records.db")
    cur = conn.cursor()
    cur.execute("SELECT date, amount, category, note FROM records WHERE category = ?", (cat,))
    rows = cur.fetchall()
    conn.close()
    if not rows:
        print(f"没有「{cat}」的记录")
        print("分类只有 吃饭 / 交通 / 购物")
        return
    total = 0
    for parts in rows:
        total += parts[1]
        print_row(parts)
    print(f"{cat}  共 {len(rows)} 笔  {total:.2f} 元")


def find_by_month():
    month = input("查哪个月（格式2026-11）：").strip()
    if month == "":
        print("月份不能为空")
        return
    conn = sqlite3.connect("records.db")
    cur = conn.cursor()
    cur.execute("SELECT date, amount, category, note FROM records WHERE date LIKE ?",(month +"-%",))
    rows = cur.fetchall()
    conn.close()
    if not rows:
        print(f"没有「{month}」的记录")
        return
    total = 0
    for parts in rows:
            total += parts[1]
            print_row(parts)
    print(f"{month}  共 {len(rows)} 笔  {total:.2f} 元")


def delete_record():
    conn = sqlite3.connect("records.db")
    cur = conn.cursor()
    cur.execute("SELECT id, date, amount, category, note FROM records ORDER BY id")
    rows = cur.fetchall()
    if not rows:
        print("还没有记录")
        return
    for i, row in enumerate(rows, start=1):
        print(f"{i}.", end=" ")
        print_row(row[1:])
    text = input("要删第几条：").strip()
    if text =="":
        print("编号不能为空")
        return
    if not text.isdigit():
        print("请输入数字")
        return
    n = int(text)
    if n < 1 or n >len(rows):
        print(f"没有第「{n}」条")
        return
    target = rows[n-1]
    print("要删除的是：")
    print_row(target[1:])
    cur.execute("DELETE FROM records WHERE id = ?", (target[0],))
    conn.commit()
    conn.close()
    print("已删除")
    # records = load_records()
    # if not records:
    #     print("还没有记录")
    #     return
    # for i, parts in enumerate(records, start=1):
    #     print(f"{i}.", end=" ")
    #     print_row(parts)
    # text = input("要删第几条：").strip()
    # if text == "":
    #     print("编号不能为空")
    #     return
    # if not text.isdigit():
    #     print("请输入数字")
    #     return
    # n = int(text)
    # if n < 1 or n > len(records):
    #     print(f"没有第「{n}」条")
    #     return
    # target = records[n - 1]
    # print("要删除的是：")
    # print_row(target)
    # del records[n - 1]
    # with open("records.txt", "w", encoding="utf-8") as f:
    #     for parts in records:
    #         f.write(",".join(parts) + "\n")
    # print("已删除")

while True:
    print()
    print("=== 记账本 ===")
    print("1. 记一笔")
    print("2. 看记录")
    print("3. 看汇总")
    print("4. 按分类查")
    print("5. 按月查")
    print("6. 按天汇总")
    print("7. 看最贵的一笔")
    print("8. 删除一笔")
    print("9. 退出")
    try:
        x = int(input("请选择："))
    except ValueError:
        print("请输入数字")
        continue

    if x == 1:
        add_record()
    elif x == 2:
        show_records()
    elif x == 3:
        show_summary()
    elif x == 4:
        find_by_category()
    elif x == 5:
        find_by_month()
    elif x == 6:
        find_by_daysummary()
    elif x == 7:
        find_max()
    elif x == 8:
        delete_record()
    elif x == 9:
        print("退出")
        break
    else:
        print("没有这个选项")
