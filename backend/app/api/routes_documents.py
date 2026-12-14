import os
import time
from typing import List
from pathlib import Path
from fastapi import APIRouter, UploadFile, File, HTTPException, status
from starlette.concurrency import run_in_threadpool
from app.core.config import settings
from app.core.logging import logger
from app.schemas.document import (
    DocumentUploadResponse, DocumentInfo, DocumentDeleteResponse
)
from app.services.document_loader import parse_document, DocumentLoaderError
from app.services.chunking import AdvancedChunker, generate_document_id
from app.services.vector_store import get_vector_store_service
from app.services.bm25_retriever import get_bm25_service

router = APIRouter(prefix="/documents", tags=["Documents"])

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt", ".md", ".markdown"}

def sanitize_filename(filename: str) -> str:
    """Sanitize uploaded filename to prevent directory traversal attacks."""
    basename = os.path.basename(filename)
    clean_name = "".join(c for c in basename if c.isalnum() or c in "._- ")
    return clean_name or "uploaded_document"

def _process_and_index_document(
    dest_path: Path,
    clean_name: str,
    document_id: str,
    storage_filename: str,
) -> int:
    """Run parsing, chunking, embedding, and index updates outside the event loop."""
    extracted_doc = parse_document(dest_path)
    extracted_doc.filename = clean_name

    chunker = AdvancedChunker(
        chunk_size=settings.CHUNK_SIZE,
        chunk_overlap=settings.CHUNK_OVERLAP
    )
    chunks = chunker.chunk_document(
        extracted_doc,
        document_id=document_id,
        storage_filename=storage_filename,
    )

    vector_store = get_vector_store_service()
    vector_store.delete_document(document_id)
    vector_store.add_chunks(chunks)

    bm25_service = get_bm25_service()
    bm25_service.build_index(vector_store.get_all_chunks())
    logger.info(
        f"Successfully processed & indexed document '{clean_name}' into {len(chunks)} chunks."
    )
    return len(chunks)


@router.post("/upload", response_model=DocumentUploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_document(file: UploadFile = File(...)):
    """Upload, extract, clean, chunk, embed, and index a document."""
    if not file.filename:
        raise HTTPException(status_code=400, detail="Filename cannot be empty.")

    clean_name = sanitize_filename(file.filename)
    file_ext = Path(clean_name).suffix.lower()

    if file_ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file format '{file_ext}'. Allowed: {', '.join(ALLOWED_EXTENSIONS)}"
        )

    # Give every upload a unique storage path, even when filenames match.
    document_id = generate_document_id(clean_name)
    storage_filename = f"{document_id}_{clean_name}"
    dest_path = settings.DOCUMENTS_DIR / storage_filename

    # Enforce maximum upload size cleanly while saving file
    max_bytes = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
    total_written = 0
    try:
        with open(dest_path, "wb") as buffer:
            while True:
                chunk = await file.read(1024 * 1024)
                if not chunk:
                    break
                total_written += len(chunk)
                if total_written > max_bytes:
                    buffer.close()
                    if dest_path.exists():
                        dest_path.unlink()
                    raise HTTPException(
                        status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                        detail=f"File exceeds maximum allowed size of {settings.MAX_UPLOAD_SIZE_MB} MB.",
                    )
                buffer.write(chunk)
    except HTTPException:
        raise
    except Exception as e:
        if dest_path.exists():
            dest_path.unlink()
        logger.error(f"Failed to save uploaded file '{clean_name}': {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to store uploaded document.")

    try:
        chunk_count = await run_in_threadpool(
            _process_and_index_document,
            dest_path,
            clean_name,
            document_id,
            storage_filename,
        )
        return DocumentUploadResponse(
            message=f"Document '{clean_name}' successfully processed and indexed.",
            document_id=document_id,
            filename=clean_name,
            chunk_count=chunk_count,
            status="indexed"
        )

    except DocumentLoaderError as e:
        if dest_path.exists():
            dest_path.unlink()
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        if dest_path.exists():
            dest_path.unlink()
        logger.error(f"Indexing failed for '{clean_name}': {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to process and index document.")

@router.get("", response_model=List[DocumentInfo])
async def list_documents():
    """List all currently indexed documents with metadata."""
    vector_store = get_vector_store_service()
    chunks = vector_store.get_all_chunks()

    doc_map = {}
    for c in chunks:
        doc_id = c.document_id
        if doc_id not in doc_map:
            storage_filename = c.metadata.get("storage_filename", c.filename)
            filepath = settings.DOCUMENTS_DIR / storage_filename
            file_size = filepath.stat().st_size if filepath.exists() else 0
            file_type = Path(c.filename).suffix.replace(".", "")
            
            doc_map[doc_id] = DocumentInfo(
                document_id=doc_id,
                filename=c.filename,
                file_type=file_type,
                chunk_count=1,
                upload_timestamp=time.strftime("%Y-%m-%d %H:%M:%S"),
                file_size_bytes=file_size
            )
        else:
            doc_map[doc_id].chunk_count += 1

    return list(doc_map.values())

@router.delete("/{document_id}", response_model=DocumentDeleteResponse)
async def delete_document(document_id: str):
    """Delete a document and its chunks from ChromaDB and BM25 indexes."""
    vector_store = get_vector_store_service()
    chunks = vector_store.get_all_chunks()

    target_filename = None
    for c in chunks:
        if c.document_id == document_id:
            target_filename = c.metadata.get("storage_filename", c.filename)
            break

    deleted_count = vector_store.delete_document(document_id)
    if deleted_count == 0:
        raise HTTPException(status_code=404, detail=f"Document with ID '{document_id}' not found.")

    # Rebuild BM25 index
    remaining_chunks = vector_store.get_all_chunks()
    get_bm25_service().build_index(remaining_chunks)

    # Remove file from disk if present
    if target_filename:
        file_path = settings.DOCUMENTS_DIR / target_filename
        if file_path.exists():
            file_path.unlink()

    return DocumentDeleteResponse(
        message=f"Document '{document_id}' deleted successfully.",
        document_id=document_id,
        status="deleted"
    )
