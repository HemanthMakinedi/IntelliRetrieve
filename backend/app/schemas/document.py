from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field

class DocumentChunk(BaseModel):
    chunk_id: str
    document_id: str
    filename: str
    content: str
    page: Optional[int] = None
    chunk_index: int
    total_chunks: int
    metadata: Dict[str, Any] = Field(default_factory=dict)

class DocumentInfo(BaseModel):
    document_id: str
    filename: str
    file_type: str
    chunk_count: int
    upload_timestamp: str
    file_size_bytes: int

class DocumentUploadResponse(BaseModel):
    message: str
    document_id: str
    filename: str
    chunk_count: int
    status: str = "indexed"

class DocumentDeleteResponse(BaseModel):
    message: str
    document_id: str
    status: str = "deleted"
