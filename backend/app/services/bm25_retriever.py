import re
from threading import RLock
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
    """Lexical keyword search engine using RankBM25.

    A single service instance is shared by request handlers. Keep index replacement
    and reads under the same lock so a search never observes mismatched corpus state.
    """

    def __init__(self):
        self.chunks: List[DocumentChunk] = []
        self.corpus_tokens: List[List[str]] = []
        self.bm25: BM25Okapi = None
        self._lock = RLock()

    def build_index(self, chunks: List[DocumentChunk]):
        """Build a complete replacement index before publishing it atomically."""
        snapshot = list(chunks)
        tokens = [tokenize_text(c.content) for c in snapshot]
        index = BM25Okapi(tokens) if tokens else None
        with self._lock:
            self.chunks = snapshot
            self.corpus_tokens = tokens
            self.bm25 = index
        logger.info(f"Built BM25 index over {len(snapshot)} chunks.")

    def search_bm25(self, query: str, top_k: int = 5) -> List[ScoredChunk]:
        """Perform BM25 keyword search over one consistent index snapshot."""
        if top_k <= 0:
            return []
        query_tokens = tokenize_text(query)
        if not query_tokens:
            return []

        with self._lock:
            index = self.bm25
            chunks = list(self.chunks)
            if index is None or not chunks:
                return []
            scores = index.get_scores(query_tokens)
            indexed_scores = [(idx, float(score)) for idx, score in enumerate(scores)]
            indexed_scores.sort(key=lambda x: x[1], reverse=True)
            positive_scores = [item for item in indexed_scores if item[1] > 0.0]
            top_candidates = positive_scores[:top_k] if positive_scores else indexed_scores[:top_k]
            return [
                ScoredChunk(
                    chunk_id=chunks[idx].chunk_id,
                    document_id=chunks[idx].document_id,
                    filename=chunks[idx].filename,
                    content=chunks[idx].content,
                    page=chunks[idx].page,
                    chunk_index=chunks[idx].chunk_index,
                    bm25_score=round(score, 4),
                    metadata=chunks[idx].metadata,
                )
                for idx, score in top_candidates
            ]

_bm25_instance = None

def get_bm25_service() -> BM25RetrieverService:
    global _bm25_instance
    if _bm25_instance is None:
        _bm25_instance = BM25RetrieverService()
    return _bm25_instance
