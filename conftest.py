import pytest
from fastapi.testclient import TestClient

import api_demo


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(api_demo, "DB_PATH", str(tmp_path / "test.db"))
    api_demo.init_db()
    with TestClient(api_demo.app) as c:
        yield c
