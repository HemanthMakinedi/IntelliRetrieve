import pytest
from app.schemas.document import DocumentChunk
from app.schemas.query import ScoredChunk
from app.services.bm25_retriever import BM25RetrieverService
from app.services.hybrid_retriever import HybridRetrieverService

def test_bm25_retrieval():
    chunks = [
        DocumentChunk(
            chunk_id="c1", document_id="d1", filename="a.txt",
            content="FastAPI is a modern web framework for Python.",
            page=1, chunk_index=1, total_chunks=2
        ),
        DocumentChunk(
            chunk_id="c2", document_id="d1", filename="a.txt",
            content="ChromaDB provides vector similarity search for embeddings.",
            page=1, chunk_index=2, total_chunks=2
        )
    ]

    retriever = BM25RetrieverService()
    retriever.build_index(chunks)

    results = retriever.search_bm25("FastAPI framework", top_k=2)
    assert len(results) >= 1
    assert results[0].chunk_id == "c1"
    assert results[0].bm25_score >= 0.0

def test_hybrid_fusion():
    bm25_res = [
        ScoredChunk(chunk_id="c1", document_id="d1", filename="a.txt", content="Text 1", bm25_score=3.5),
        ScoredChunk(chunk_id="c2", document_id="d1", filename="a.txt", content="Text 2", bm25_score=1.2)
    ]
    vector_res = [
        ScoredChunk(chunk_id="c2", document_id="d1", filename="a.txt", content="Text 2", vector_score=0.85),
        ScoredChunk(chunk_id="c3", document_id="d1", filename="a.txt", content="Text 3", vector_score=0.40)
    ]

    hybrid = HybridRetrieverService()
    combined = hybrid.combine_retrievals(
        bm25_results=bm25_res,
        vector_results=vector_res,
        top_k=3,
        bm25_weight=0.4,
        vector_weight=0.6
    )

    assert len(combined) == 3
    # c2 appears in both BM25 and Vector search results, so it should rank highest in hybrid fusion
    assert combined[0].chunk_id == "c2"
    assert combined[0].hybrid_score > 0.0



def test_vector_search_converts_cosine_distance_to_similarity():
    from app.services.vector_store import VectorStoreService

    class FakeEmbeddingService:
        def embed_query(self, query):
            return [0.1, 0.2]

    class FakeCollection:
        def count(self):
            return 3

        def query(self, **kwargs):
            return {
                "ids": [["c1", "c2", "c3"]],
                "documents": [["identical", "orthogonal", "opposite"]],
                "metadatas": [[
                    {"document_id": "d1", "filename": "a.txt"},
                    {"document_id": "d1", "filename": "a.txt"},
                    {"document_id": "d1", "filename": "a.txt"},
                ]],
                "distances": [[0.0, 1.0, 2.0]],
            }

    service = VectorStoreService.__new__(VectorStoreService)
    service.embedding_service = FakeEmbeddingService()
    service.collection = FakeCollection()

    results = service.search_vector("query", top_k=3)

    assert [item.vector_score for item in results] == [1.0, 0.0, 0.0]


def test_bm25_search_handles_empty_queries_and_non_positive_limits():
    retriever = BM25RetrieverService()
    retriever.build_index([
        DocumentChunk(
            chunk_id="c1", document_id="d1", filename="a.txt",
            content="FastAPI retrieval", page=1, chunk_index=1, total_chunks=1
        )
    ])
    assert retriever.search_bm25("   ") == []
    assert retriever.search_bm25("FastAPI", top_k=0) == []
    assert retriever.search_bm25("FastAPI", top_k=-1) == []


def test_bm25_index_replacement_keeps_search_results_consistent():
    from concurrent.futures import ThreadPoolExecutor

    retriever = BM25RetrieverService()
    first = DocumentChunk(
        chunk_id="first", document_id="d1", filename="a.txt",
        content="alpha searchable text", page=1, chunk_index=1, total_chunks=1
    )
    second = DocumentChunk(
        chunk_id="second", document_id="d2", filename="b.txt",
        content="beta searchable text", page=1, chunk_index=1, total_chunks=1
    )
    retriever.build_index([first])

    def replace_repeatedly():
        for index in range(100):
            retriever.build_index([first if index % 2 else second])

    def search_repeatedly():
        for _ in range(100):
            results = retriever.search_bm25("searchable")
            assert len(results) == 1
            assert results[0].chunk_id in {"first", "second"}

    with ThreadPoolExecutor(max_workers=4) as pool:
        futures = [pool.submit(replace_repeatedly)] + [
            pool.submit(search_repeatedly) for _ in range(3)
        ]
        for future in futures:
            future.result()
