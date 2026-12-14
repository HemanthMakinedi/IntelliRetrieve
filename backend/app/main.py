import os
from pathlib import Path
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import secrets
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from app.core.config import settings
from app.core.logging import logger
from app.api.routes_documents import router as documents_router
from app.api.routes_query import router as query_router
from app.api.routes_health import router as health_router
from app.services.embeddings import get_embedding_service
from app.services.rag_pipeline import get_rag_pipeline

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup & shutdown events."""
    logger.info("=" * 60)
    logger.info(f"Starting {settings.APP_NAME} Backend Engine")
    logger.info("Pre-warming Embedding Model and initializing RAG Pipeline...")
    get_embedding_service()
    get_rag_pipeline()
    logger.info("Initialization complete. System ready for requests.")
    logger.info("=" * 60)
    yield
    logger.info(f"Shutting down {settings.APP_NAME} Backend Engine.")

app = FastAPI(
    title=settings.APP_NAME,
    description="Intelligent RAG Document Assistant with BM25, ChromaDB Vector Search, Cross-Encoder Reranking & RAGAS Evaluation.",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Optional shared API-key protection for API endpoints.
@app.middleware("http")
async def api_key_auth_middleware(request, call_next):
    if not settings.API_AUTH_ENABLED or request.method == "OPTIONS" or request.url.path.rstrip("/") in {"/api/health", "/health"}:
        return await call_next(request)
    key = settings.API_AUTH_API_KEY
    supplied = request.headers.get("X-API-Key", "")
    if not key:
        return JSONResponse(status_code=503, content={"detail": "API authentication is enabled but no key is configured."})
    if not supplied or not secrets.compare_digest(supplied, key):
        return JSONResponse(status_code=401, headers={"WWW-Authenticate": "ApiKey"}, content={"detail": "A valid API key is required."})
    return await call_next(request)

# Mount API Routers
app.include_router(health_router, prefix=settings.API_V1_STR)
app.include_router(documents_router, prefix=settings.API_V1_STR)
app.include_router(query_router, prefix=settings.API_V1_STR)

# Serve Frontend static assets if dist folder exists
frontend_dist = settings.BASE_DIR / "frontend" / "dist"
if frontend_dist.exists():
    app.mount("/assets", StaticFiles(directory=frontend_dist / "assets"), name="assets")

    @app.get("/{full_path:path}")
    async def serve_frontend(full_path: str):
        if full_path.startswith("api"):
            return None
        dist_root = frontend_dist.resolve()
        file_path = (frontend_dist / full_path).resolve()
        if file_path.is_relative_to(dist_root) and file_path.exists() and file_path.is_file():
            return FileResponse(file_path)
        return FileResponse(frontend_dist / "index.html")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=settings.DEBUG)
