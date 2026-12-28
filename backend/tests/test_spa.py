from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import FRONTEND_INDEX, app

DIST_EXISTS = FRONTEND_INDEX.is_file()


@pytest.mark.skipif(not DIST_EXISTS, reason="前端未构建（frontend/dist 不存在）")
def test_index_no_cache():
    client = TestClient(app)
    resp = client.get("/")
    assert resp.status_code == 200
    assert "no-cache" in resp.headers.get("cache-control", "")


@pytest.mark.skipif(not DIST_EXISTS, reason="前端未构建（frontend/dist 不存在）")
def test_spa_deep_link_serves_index_with_no_cache():
    client = TestClient(app)
    resp = client.get("/p/some-token-123")
    assert resp.status_code == 200
    assert "no-cache" in resp.headers.get("cache-control", "")
    assert 'id="app"' in resp.text


def test_unknown_api_path_is_404():
    client = TestClient(app)
    resp = client.get("/api/definitely-not-here")
    assert resp.status_code == 404


def test_health_still_ok():
    client = TestClient(app)
    assert client.get("/api/health").json() == {"status": "ok"}
