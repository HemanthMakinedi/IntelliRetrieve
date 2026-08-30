from typing import List, Dict, Tuple
from app.schemas.query import ScoredChunk
from app.core.config import settings
from app.core.logging import logger

class HybridRetrieverService:
    """
    Hybrid Retriever integrating Lexical BM25 Search and Dense Vector Semantic Search.
    
    Hybrid Fusion Mechanism (RRF + Normalized Score Weighting):
    ---------------------------------------------------------
    1. Reciprocal Rank Fusion (RRF):
       For each chunk candidate 'c' appearing in rank list 'r':
       RRF_Score(c) = sum( w_r / (k + rank_r(c)) )
       where k = 60 (standard RRF smoothing constant) and w_r is the retriever weight (BM25 or Vector).
       
    2. Min-Max Score Normalization:
       Scores from BM25 and Vector models exist on different scales.
       Norm(score) = (score - min_score) / (max_score - min_score + 1e-6)
       Hybrid_Score(c) = (w_bm25 * Norm(bm25_score)) + (w_vector * Norm(vector_score)) + RRF_Score(c)
    """

    def combine_retrievals(
        self,
        bm25_results: List[ScoredChunk],
        vector_results: List[ScoredChunk],
        top_k: int = 5,
        bm25_weight: float = 0.4,
        vector_weight: float = 0.6,
        rrf_k: int = 60
    ) -> List[ScoredChunk]:
        """Combine BM25 and Vector search results using Reciprocal Rank Fusion & Normalized Score Fusion."""
        
        chunk_map: Dict[str, ScoredChunk] = {}
        bm25_ranks: Dict[str, int] = {}
        vector_ranks: Dict[str, int] = {}

        # 1. Collect BM25 results & ranks
        bm25_max = max([c.bm25_score for c in bm25_results], default=1.0)
        bm25_min = min([c.bm25_score for c in bm25_results], default=0.0)
        bm25_range = (bm25_max - bm25_min) if (bm25_max - bm25_min) > 1e-6 else 1.0

        for rank, chunk in enumerate(bm25_results, start=1):
            chunk_map[chunk.chunk_id] = chunk
            bm25_ranks[chunk.chunk_id] = rank

        # 2. Collect Vector results & ranks
        vector_max = max([c.vector_score for c in vector_results], default=1.0)
        vector_min = min([c.vector_score for c in vector_results], default=0.0)
        vector_range = (vector_max - vector_min) if (vector_max - vector_min) > 1e-6 else 1.0

        for rank, chunk in enumerate(vector_results, start=1):
            if chunk.chunk_id not in chunk_map:
                chunk_map[chunk.chunk_id] = chunk
            else:
                chunk_map[chunk.chunk_id].vector_score = chunk.vector_score
            vector_ranks[chunk.chunk_id] = rank

        # 3. Calculate Hybrid Score for each candidate chunk
        hybrid_candidates: List[ScoredChunk] = []
        for chunk_id, chunk in chunk_map.items():
            # RRF score components
            bm25_rrf = (1.0 / (rrf_k + bm25_ranks[chunk_id])) if chunk_id in bm25_ranks else 0.0
            vector_rrf = (1.0 / (rrf_k + vector_ranks[chunk_id])) if chunk_id in vector_ranks else 0.0
            rrf_score = (bm25_weight * bm25_rrf) + (vector_weight * vector_rrf)

            # Normalized linear score components
            bm25_norm = (chunk.bm25_score - bm25_min) / bm25_range if chunk.bm25_score > 0 else 0.0
            vector_norm = (chunk.vector_score - vector_min) / vector_range if chunk.vector_score > 0 else 0.0
            linear_norm_score = (bm25_weight * bm25_norm) + (vector_weight * vector_norm)

            # Combined hybrid score (weighted combination of RRF and linear normalized scores)
            final_hybrid_score = round((0.5 * linear_norm_score) + (0.5 * (rrf_score * 50.0)), 4)
            
            chunk_copy = chunk.model_copy()
            chunk_copy.hybrid_score = final_hybrid_score
            hybrid_candidates.append(chunk_copy)

        # 4. Sort descending by hybrid_score
        hybrid_candidates.sort(key=lambda x: x.hybrid_score, reverse=True)
        return hybrid_candidates[:min(top_k, len(hybrid_candidates))]

_hybrid_retriever_instance = None

def get_hybrid_retriever_service() -> HybridRetrieverService:
    global _hybrid_retriever_instance
    if _hybrid_retriever_instance is None:
        _hybrid_retriever_instance = HybridRetrieverService()
    return _hybrid_retriever_instance
