from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field

class QueryRequest(BaseModel):
    query: str = Field(..., description="User query question", min_length=1)
    top_k: Optional[int] = Field(default=None, ge=1, le=50, description="Overrides default retrieval top_k (1-50)")
    enable_reranking: Optional[bool] = Field(default=None, description="Overrides default reranking toggle")
    bm25_weight: Optional[float] = Field(default=None, ge=0.0, le=1.0, description="Overrides BM25 fusion weight (0-1)")
    vector_weight: Optional[float] = Field(default=None, ge=0.0, le=1.0, description="Overrides vector fusion weight (0-1)")

class SourceCitation(BaseModel):
    document: str
    document_id: str
    page: Optional[int] = None
    chunk_id: str
    chunk_index: int
    score: float
    snippet: str

class ScoredChunk(BaseModel):
    chunk_id: str
    document_id: str
    filename: str
    content: str
    page: Optional[int] = None
    chunk_index: int = 1
    bm25_score: float = 0.0
    vector_score: float = 0.0
    hybrid_score: float = 0.0
    rerank_score: Optional[float] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)

class RetrievalLatency(BaseModel):
    bm25_ms: float
    vector_ms: float
    hybrid_ms: float
    rerank_ms: float
    llm_ms: float
    total_ms: float

class RetrievalMetadata(BaseModel):
    top_k_used: int
    reranker_enabled: bool
    bm25_weight: float
    vector_weight: float
    total_candidates: int
    latency: RetrievalLatency

class QueryResponse(BaseModel):
    query: str
    answer: str
    sources: List[SourceCitation]
    retrieval_metadata: RetrievalMetadata
