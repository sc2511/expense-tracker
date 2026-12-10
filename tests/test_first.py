

def test_empty_db_return_empty_list(client):
    r = client.get("/records")
    assert r.status_code == 200
    assert r.json() == []


def test_create_then_delete(client):

    r = client.post("/records", json={"amount": 11, "category": "吃饭", "note": "晚饭"})
    new_id = r.json()["id"]
    assert new_id > 0

    r = client.delete("/records/" + str(new_id))
    assert r.status_code == 200

    r = client.get("/records")
    assert r.json() == []


def test_delete_missing_id_returns_404(client):

    r = client.delete(f"/records/{10**9}")
    assert r.status_code == 404

def test_delete_with_bad_id_returns_422(client):
    r = client.delete("/records/abc")
    assert r.status_code == 422


def test_summary_total_matches_sum(client):
    client.post("/records", json={"amount": 0.1, "category": "吃饭", "note": "a"})
    client.post("/records", json={"amount": 0.2, "category": "吃饭", "note": "b"})
    r = client.get("/summary")
    assert r.json()["total"] == "0.30"


def test_amount_rounds_half_up_and_formats_two_decimals(client):
    client.post("/records", json = {"amount": 2.675, "category": "吃饭", "note": "四舍五入"})
    r = client.get("/records")
    assert r.status_code == 200
    assert r.json()[0]["amount"] == "2.68"

def test_category_summary_items_sum(client):
    client.post("/records", json={"amount": 20, "category": "吃饭", "note": "晚饭"})
    client.post("/records", json={"amount": 9.5, "category":"交通", "note": "打车"})
    r = client.get("/summary")
    items = r.json()["items"]
    actual = {}
    for item in items:
        actual[item["category"]] = item["total"]
    order = []
    for item in items:
        order.append(item["category"])
    assert order == ["吃饭", "交通"]
    expected = {"吃饭": "20.00", "交通": "9.50"}
    assert actual == expected
