from fastapi import APIRouter
from app.core.config import settings
from app.schemas.health import HealthResponse
from app.services.vector_store import get_vector_store_service
from app.services.bm25_retriever import get_bm25_service
from app.services.llm_service import get_llm_service

router = APIRouter(prefix="/health", tags=["Health"])

@router.get("", response_model=HealthResponse)
async def health_check():
    """Check health status of vector database, BM25 retriever, and LLM configuration."""
    vector_store = get_vector_store_service()
    bm25_service = get_bm25_service()
    llm_service = get_llm_service()

    chunks_count = vector_store.get_chunk_count()
    all_chunks = vector_store.get_all_chunks()
    unique_docs = len(set(c.document_id for c in all_chunks))

    return HealthResponse(
        status="healthy",
        app_name=settings.APP_NAME,
        version="1.0.0",
        documents_indexed=unique_docs,
        chunks_indexed=chunks_count,
        vector_store_status="online",
        bm25_status="online" if bm25_service.bm25 else "ready",
        llm_configured=llm_service.is_configured(),
        embedding_model=settings.EMBEDDING_MODEL
    )

@router.get("/evaluation")
async def get_evaluation_results():
    """Retrieve RAGAS evaluation results if available."""
    import json
    eval_path = settings.BASE_DIR / "evaluation" / "results" / "results.json"
    if not eval_path.exists():
        return {
            "status": "unavailable",
            "message": "Evaluation results not found. Run evaluation/evaluate_ragas.py to generate benchmarks.",
            "llm_configured": get_llm_service().is_configured()
        }
    try:
        with open(eval_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        data["status"] = "available"
        data["llm_configured"] = get_llm_service().is_configured()
        return data
    except Exception as e:
        return {
            "status": "error",
            "message": f"Error reading evaluation results: {str(e)}",
            "llm_configured": get_llm_service().is_configured()
        }

