import api_demo
from fastapi.testclient import TestClient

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