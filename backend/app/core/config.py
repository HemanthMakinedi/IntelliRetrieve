import json
import os
from pathlib import Path
from typing import List, Union
from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    APP_NAME: str = "IntelliRetrieve"
    DEBUG: bool = True
    API_V1_STR: str = "/api"
    CORS_ORIGINS: Union[List[str], str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
    ]
    MAX_UPLOAD_SIZE_MB: int = 25
    API_AUTH_ENABLED: bool = False
    API_AUTH_API_KEY: str = ""
    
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

    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def parse_cors_origins(cls, v):
        if isinstance(v, str):
            raw = v.strip()
            if raw.startswith("[") and raw.endswith("]"):
                try:
                    return json.loads(raw)
                except Exception:
                    pass
            return [origin.strip() for origin in raw.split(",") if origin.strip()]
        return v

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

settings = Settings()

# Ensure directories exist
settings.DATA_DIR.mkdir(parents=True, exist_ok=True)
settings.DOCUMENTS_DIR.mkdir(parents=True, exist_ok=True)
settings.VECTOR_DB_DIR.mkdir(parents=True, exist_ok=True)
