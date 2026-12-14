from fastapi.testclient import TestClient
from app.core.config import settings
from app.main import app

client = TestClient(app)


def test_cors_origins_not_wildcard():
    assert "*" not in settings.CORS_ORIGINS
    assert any("localhost" in origin or "127.0.0.1" in origin for origin in settings.CORS_ORIGINS)


def test_empty_query_returns_400():
    res = client.post("/api/query", json={"query": "   "})
    assert res.status_code == 400


def test_upload_unsupported_extension_rejected():
    res = client.post(
        "/api/documents/upload",
        files={"file": ("payload.exe", b"MZ...", "application/octet-stream")},
    )
    assert res.status_code == 400


def test_upload_exceeding_max_size_returns_413(monkeypatch):
    monkeypatch.setattr(settings, "MAX_UPLOAD_SIZE_MB", 0)
    res = client.post(
        "/api/documents/upload",
        files={"file": ("oversized.txt", b"hello world", "text/plain")},
    )
    assert res.status_code == 413


def test_query_rejects_out_of_range_retrieval_parameters():
    for payload in (
        {"query": "hello", "top_k": 0},
        {"query": "hello", "top_k": 51},
        {"query": "hello", "bm25_weight": -0.1},
        {"query": "hello", "vector_weight": 1.1},
    ):
        response = client.post("/api/query", json=payload)
        assert response.status_code == 422
