from fastapi import APIRouter, HTTPException, status
from starlette.concurrency import run_in_threadpool
from app.core.logging import logger
from app.schemas.query import QueryRequest, QueryResponse
from app.services.rag_pipeline import get_rag_pipeline

router = APIRouter(prefix="/query", tags=["Query"])

@router.post("", response_model=QueryResponse)
async def process_query(request: QueryRequest):
    """Execute hybrid retrieval RAG pipeline and generate answer with source citations."""
    if not request.query or not request.query.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Query string cannot be empty."
        )

    try:
        pipeline = get_rag_pipeline()
        response = await run_in_threadpool(pipeline.execute_query, request)
        return response
    except Exception as e:
        logger.error(f"Query processing failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An error occurred while processing the query."
        )
