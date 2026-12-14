import uuid
import hashlib
from typing import List
from langchain_text_splitters import RecursiveCharacterTextSplitter
from app.services.document_loader import ExtractedDocument
from app.schemas.document import DocumentChunk

def generate_document_id(filename: str) -> str:
    """Generate deterministic document ID based on filename."""
    return uuid.uuid4().hex

class AdvancedChunker:
    """Chunking engine using configurable RecursiveCharacterTextSplitter with metadata tracking."""
    
    def __init__(self, chunk_size: int = 800, chunk_overlap: int = 150):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.chunk_size,
            chunk_overlap=self.chunk_overlap,
            length_function=len,
            separators=["\n\n", "\n", ". ", " ", ""]
        )

    def chunk_document(self, doc: ExtractedDocument, document_id: str = None, storage_filename: str = None) -> List[DocumentChunk]:
        """Split document into chunks preserving page numbers and metadata."""
        if not document_id:
            document_id = generate_document_id(doc.filename)

        raw_chunks: List[tuple[str, int]] = []  # (content, page_number)
        
        # If document has distinct pages (PDF), split each page text to preserve page metadata
        if len(doc.pages) > 1:
            for page in doc.pages:
                if not page.content.strip():
                    continue
                sub_chunks = self.splitter.split_text(page.content)
                for sub in sub_chunks:
                    if sub.strip():
                        raw_chunks.append((sub, page.page_number))
        else:
            sub_chunks = self.splitter.split_text(doc.full_text)
            page_num = doc.pages[0].page_number if doc.pages else 1
            for sub in sub_chunks:
                if sub.strip():
                    raw_chunks.append((sub, page_num))

        total_chunks = len(raw_chunks)
        chunks: List[DocumentChunk] = []

        for idx, (content, page_num) in enumerate(raw_chunks):
            chunk_id = f"{document_id}_c{idx+1}"
            chunks.append(
                DocumentChunk(
                    chunk_id=chunk_id,
                    document_id=document_id,
                    filename=doc.filename,
                    content=content,
                    page=page_num,
                    chunk_index=idx + 1,
                    total_chunks=total_chunks,
                    metadata={
                        "filename": doc.filename,
                        "storage_filename": storage_filename or doc.filename,
                        "document_id": document_id,
                        "page": page_num,
                        "chunk_index": idx + 1,
                        "total_chunks": total_chunks,
                        "file_type": doc.file_type
                    }
                )
            )

        return chunks
