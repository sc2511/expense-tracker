import api_demo
from fastapi.testclient import TestClient

def test_empty_db_return_empty_list(tmp_path):
    api_demo.DB_PATH = str(tmp_path / "t.db")
    api_demo.init_db()
    c = TestClient(api_demo.app)
    r = c.get("/records")
    assert r.status_code == 200
    assert r.json() == []


def test_create_then_delete(tmp_path):
    api_demo.DB_PATH = str(tmp_path / "t.db")
    api_demo.init_db()
    c = TestClient(api_demo.app)

    r = c.post("/records", json={"amount": 11, "category": "吃饭", "note": "晚饭"})
    new_id = r.json()["id"]
    assert new_id > 0

    r = c.delete("/records/" + str(new_id))
    assert r.status_code == 200

    r = c.get("/records")
    assert r.json() == []