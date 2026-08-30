import re
from typing import List, Dict, Any
from rank_bm25 import BM25Okapi
from app.core.config import settings
from app.core.logging import logger
from app.schemas.document import DocumentChunk
from app.schemas.query import ScoredChunk

def tokenize_text(text: str) -> List[str]:
    """Tokenize text into lowercase alphanumeric tokens for BM25 indexing."""
    if not text:
        return []
    return re.findall(r'\w+', text.lower())

class BM25RetrieverService:
    """Lexical keyword search engine using RankBM25."""

    def __init__(self):
        self.chunks: List[DocumentChunk] = []
        self.corpus_tokens: List[List[str]] = []
        self.bm25: BM25Okapi = None

    def build_index(self, chunks: List[DocumentChunk]):
        """Build or refresh BM25 index from document chunks."""
        self.chunks = chunks
        if not chunks:
            self.corpus_tokens = []
            self.bm25 = None
            logger.info("BM25 index cleared (0 chunks).")
            return

        self.corpus_tokens = [tokenize_text(c.content) for c in chunks]
        self.bm25 = BM25Okapi(self.corpus_tokens)
        logger.info(f"Built BM25 index over {len(chunks)} chunks.")

    def search_bm25(self, query: str, top_k: int = 5) -> List[ScoredChunk]:
        """Perform BM25 keyword search over indexed chunks."""
        if not self.bm25 or not self.chunks:
            return []

        query_tokens = tokenize_text(query)
        if not query_tokens:
            return []

        scores = self.bm25.get_scores(query_tokens)
        
        # Pair chunk with score
        indexed_scores = [(idx, float(score)) for idx, score in enumerate(scores)]
        # Sort descending by BM25 score
        indexed_scores.sort(key=lambda x: x[1], reverse=True)

        # Filter out 0.0 scores if higher positive scores exist, else keep top candidates
        positive_scores = [item for item in indexed_scores if item[1] > 0.0]
        top_candidates = positive_scores[:top_k] if positive_scores else indexed_scores[:top_k]
        
        scored_chunks: List[ScoredChunk] = []
        for idx, score in top_candidates:
            chunk = self.chunks[idx]
            scored_chunks.append(
                ScoredChunk(
                    chunk_id=chunk.chunk_id,
                    document_id=chunk.document_id,
                    filename=chunk.filename,
                    content=chunk.content,
                    page=chunk.page,
                    chunk_index=chunk.chunk_index,
                    bm25_score=round(score, 4),
                    metadata=chunk.metadata
                )
            )

        return scored_chunks

_bm25_instance = None

def get_bm25_service() -> BM25RetrieverService:
    global _bm25_instance
    if _bm25_instance is None:
        _bm25_instance = BM25RetrieverService()
    return _bm25_instance
