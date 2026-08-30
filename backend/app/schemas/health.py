from typing import Dict, Any
from pydantic import BaseModel

class HealthResponse(BaseModel):
    status: str
    app_name: str
    version: str = "1.0.0"
    documents_indexed: int
    chunks_indexed: int
    vector_store_status: str
    bm25_status: str
    llm_configured: bool
    embedding_model: str
