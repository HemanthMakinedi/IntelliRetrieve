import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health_check_endpoint():
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["app_name"] == "IntelliRetrieve"
    assert "vector_store_status" in data

def test_query_endpoint_empty_db():
    response = client.post("/api/query", json={"query": "What is IntelliRetrieve?"})
    assert response.status_code == 200
    data = response.json()
    assert "answer" in data
    assert len(data["answer"]) > 0

def test_upload_and_query_flow(tmp_path):
    test_content = (
        "IntelliRetrieve is an Intelligent RAG Document Assistant.\n"
        "It supports BM25 lexical search, ChromaDB vector search, hybrid retrieval fusion, "
        "and Cross-Encoder reranking for context selection."
    )
    
    # Upload document
    files = {"file": ("rag_overview.txt", test_content, "text/plain")}
    upload_res = client.post("/api/documents/upload", files=files)
    assert upload_res.status_code == 201
    upload_data = upload_res.json()
    assert upload_data["status"] == "indexed"
    doc_id = upload_data["document_id"]

    # Verify document listed
    list_res = client.get("/api/documents")
    assert list_res.status_code == 200
    docs = list_res.json()
    assert any(d["document_id"] == doc_id for d in docs)

    # Query document
    query_res = client.post(
        "/api/query",
        json={"query": "What does IntelliRetrieve support?", "top_k": 5}
    )
    assert query_res.status_code == 200
    q_data = query_res.json()
    assert len(q_data["sources"]) > 0
    assert any(s["document"] == "rag_overview.txt" for s in q_data["sources"])
    assert q_data["retrieval_metadata"]["latency"]["total_ms"] > 0

    # Cleanup: Delete document
    del_res = client.delete(f"/api/documents/{doc_id}")
    assert del_res.status_code == 200
