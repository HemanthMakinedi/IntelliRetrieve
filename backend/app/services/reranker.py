from typing import List
from sentence_transformers import CrossEncoder
from app.core.config import settings
from app.core.logging import logger
from app.schemas.query import ScoredChunk

class RerankerService:
    """Optional Cross-Encoder reranker to re-score candidate retrieved chunks."""
    
    _instance = None
    _model = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(RerankerService, cls).__new__(cls)
        return cls._instance

    def _ensure_model_loaded(self):
        if self._model is None and settings.ENABLE_RERANKING:
            logger.info(f"Loading Cross-Encoder reranker model: {settings.RERANKER_MODEL}")
            try:
                self._model = CrossEncoder(settings.RERANKER_MODEL)
                logger.info("Cross-Encoder reranker model loaded successfully.")
            except Exception as e:
                logger.warning(f"Could not load reranker model '{settings.RERANKER_MODEL}': {e}")
                self._model = None

    def rerank(self, query: str, chunks: List[ScoredChunk], top_k: int = 5, enabled: bool = None) -> List[ScoredChunk]:
        """Re-rank hybrid search candidate chunks using CrossEncoder."""
        is_enabled = enabled if enabled is not None else settings.ENABLE_RERANKING
        
        if not is_enabled or not chunks:
            return chunks[:top_k]

        self._ensure_model_loaded()
        if not self._model:
            logger.warning("Reranker requested but model is unavailable. Falling back to hybrid score.")
            return chunks[:top_k]

        # Prepare (query, chunk_text) pairs
        pairs = [[query, chunk.content] for chunk in chunks]
        scores = self._model.predict(pairs)

        reranked_chunks: List[ScoredChunk] = []
        for chunk, score in zip(chunks, scores):
            chunk_copy = chunk.model_copy()
            chunk_copy.rerank_score = round(float(score), 4)
            reranked_chunks.append(chunk_copy)

        # Sort descending by rerank_score
        reranked_chunks.sort(key=lambda x: x.rerank_score, reverse=True)
        return reranked_chunks[:min(top_k, len(reranked_chunks))]

def get_reranker_service() -> RerankerService:
    return RerankerService()
