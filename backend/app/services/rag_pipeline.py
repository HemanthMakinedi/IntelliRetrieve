import time
from typing import List, Dict, Any, Optional
from app.core.config import settings
from app.core.logging import logger, log_execution_time
from app.schemas.query import (
    QueryRequest, QueryResponse, SourceCitation, ScoredChunk,
    RetrievalMetadata, RetrievalLatency
)
from app.services.vector_store import get_vector_store_service
from app.services.bm25_retriever import get_bm25_service
from app.services.hybrid_retriever import get_hybrid_retriever_service
from app.services.reranker import get_reranker_service
from app.services.prompt_service import build_rag_prompt
from app.services.llm_service import get_llm_service, LLMNotConfiguredError

class RAGPipeline:
    """Orchestrator connecting all 10 explicit RAG pipeline stages."""

    def __init__(self):
        self.vector_store = get_vector_store_service()
        self.bm25_service = get_bm25_service()
        self.hybrid_retriever = get_hybrid_retriever_service()
        self.reranker_service = get_reranker_service()
        self.llm_service = get_llm_service()
        
        # Synchronize BM25 index with ChromaDB stored chunks on initialization
        self.sync_bm25_index()

    def sync_bm25_index(self):
        """Ensure BM25 index contains all current ChromaDB chunks."""
        chunks = self.vector_store.get_all_chunks()
        self.bm25_service.build_index(chunks)

    def execute_query(self, request: QueryRequest) -> QueryResponse:
        """Execute complete end-to-end RAG retrieval, context construction, and LLM generation pipeline."""
        start_total = time.perf_counter()
        
        query = request.query.strip()
        top_k = request.top_k or settings.HYBRID_TOP_K
        bm25_w = request.bm25_weight if request.bm25_weight is not None else settings.BM25_WEIGHT
        vector_w = request.vector_weight if request.vector_weight is not None else settings.VECTOR_WEIGHT
        enable_rerank = request.enable_reranking if request.enable_reranking is not None else settings.ENABLE_RERANKING

        # Check if vector store has indexed documents
        total_indexed = self.vector_store.get_chunk_count()
        if total_indexed == 0:
            return QueryResponse(
                query=query,
                answer="No documents have been uploaded to the system yet. Please upload a document first.",
                sources=[],
                retrieval_metadata=RetrievalMetadata(
                    top_k_used=top_k,
                    reranker_enabled=enable_rerank,
                    bm25_weight=bm25_w,
                    vector_weight=vector_w,
                    total_candidates=0,
                    latency=RetrievalLatency(bm25_ms=0, vector_ms=0, hybrid_ms=0, rerank_ms=0, llm_ms=0, total_ms=0)
                )
            )

        # Stage 1: BM25 Retrieval
        start_bm25 = time.perf_counter()
        bm25_results = self.bm25_service.search_bm25(query=query, top_k=top_k)
        bm25_ms = round((time.perf_counter() - start_bm25) * 1000.0, 2)

        # Stage 2: Vector Retrieval
        start_vector = time.perf_counter()
        vector_results = self.vector_store.search_vector(query=query, top_k=top_k)
        vector_ms = round((time.perf_counter() - start_vector) * 1000.0, 2)

        # Stage 3: Hybrid Retrieval (RRF + Score Normalization)
        start_hybrid = time.perf_counter()
        hybrid_candidates = self.hybrid_retriever.combine_retrievals(
            bm25_results=bm25_results,
            vector_results=vector_results,
            top_k=top_k * 2,  # Keep extra candidates for optional reranking
            bm25_weight=bm25_w,
            vector_weight=vector_w
        )
        hybrid_ms = round((time.perf_counter() - start_hybrid) * 1000.0, 2)

        # Stage 4: Optional Cross-Encoder Reranking
        start_rerank = time.perf_counter()
        final_context_chunks = self.reranker_service.rerank(
            query=query,
            chunks=hybrid_candidates,
            top_k=top_k,
            enabled=enable_rerank
        )
        rerank_ms = round((time.perf_counter() - start_rerank) * 1000.0, 2)

        # Stage 5: Context Construction & Prompt Engineering
        system_prompt, user_message = build_rag_prompt(query, final_context_chunks)

        # Stage 6: LLM Answer Generation
        start_llm = time.perf_counter()
        try:
            answer = self.llm_service.generate_answer(system_prompt, user_message)
        except LLMNotConfiguredError as e:
            logger.warning(f"LLM generation skipped: {str(e)}")
            answer = "I'm unable to generate an answer right now. Please check the AI provider configuration and try again."
        except Exception as e:
            logger.error(f"LLM generation error: {str(e)}", exc_info=True)
            answer = "I'm unable to generate an answer right now. Please check the AI provider configuration and try again."
        llm_ms = round((time.perf_counter() - start_llm) * 1000.0, 2)

        # Build Source Citations
        sources: List[SourceCitation] = []
        for chunk in final_context_chunks:
            score_used = chunk.rerank_score if (enable_rerank and chunk.rerank_score is not None) else chunk.hybrid_score
            snippet = chunk.content[:200] + "..." if len(chunk.content) > 200 else chunk.content
            sources.append(
                SourceCitation(
                    document=chunk.filename,
                    document_id=chunk.document_id,
                    page=chunk.page,
                    chunk_id=chunk.chunk_id,
                    chunk_index=chunk.chunk_index,
                    score=score_used,
                    snippet=snippet
                )
            )

        total_ms = round((time.perf_counter() - start_total) * 1000.0, 2)

        return QueryResponse(
            query=query,
            answer=answer,
            sources=sources,
            retrieval_metadata=RetrievalMetadata(
                top_k_used=top_k,
                reranker_enabled=enable_rerank,
                bm25_weight=bm25_w,
                vector_weight=vector_w,
                total_candidates=len(final_context_chunks),
                latency=RetrievalLatency(
                    bm25_ms=bm25_ms,
                    vector_ms=vector_ms,
                    hybrid_ms=hybrid_ms,
                    rerank_ms=rerank_ms,
                    llm_ms=llm_ms,
                    total_ms=total_ms
                )
            )
        )

_pipeline_instance = None

def get_rag_pipeline() -> RAGPipeline:
    global _pipeline_instance
    if _pipeline_instance is None:
        _pipeline_instance = RAGPipeline()
    return _pipeline_instance
