import os
from pathlib import Path
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    APP_NAME: str = "IntelliRetrieve"
    DEBUG: bool = True
    API_V1_STR: str = "/api"
    
    # Root & Storage directories
    BASE_DIR: Path = Path(__file__).resolve().parent.parent.parent
    DATA_DIR: Path = BASE_DIR / "data"
    DOCUMENTS_DIR: Path = BASE_DIR / "data" / "documents"
    VECTOR_DB_DIR: Path = BASE_DIR / "data" / "vector_store"
    BM25_INDEX_PATH: Path = BASE_DIR / "data" / "bm25_index.json"
    
    # LLM Settings
    LLM_PROVIDER: str = "openai"
    LLM_MODEL: str = "gpt-4o-mini"
    OPENAI_API_KEY: str = ""
    GEMINI_API_KEY: str = ""
    OPENAI_BASE_URL: str = ""
    
    # Embeddings
    EMBEDDING_MODEL: str = "sentence-transformers/all-MiniLM-L6-v2"
    
    # Chunking strategy
    CHUNK_SIZE: int = 800
    CHUNK_OVERLAP: int = 150
    
    # Retrieval parameters
    VECTOR_TOP_K: int = 5
    BM25_TOP_K: int = 5
    HYBRID_TOP_K: int = 5
    
    # Fusion weights
    BM25_WEIGHT: float = 0.4
    VECTOR_WEIGHT: float = 0.6
    
    # Reranking
    ENABLE_RERANKING: bool = False
    RERANKER_MODEL: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"

settings = Settings()

# Ensure directories exist
settings.DATA_DIR.mkdir(parents=True, exist_ok=True)
settings.DOCUMENTS_DIR.mkdir(parents=True, exist_ok=True)
settings.VECTOR_DB_DIR.mkdir(parents=True, exist_ok=True)
