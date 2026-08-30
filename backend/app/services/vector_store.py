import chromadb
from chromadb.config import Settings as ChromaSettings
from typing import List, Dict, Any, Optional
from app.core.config import settings
from app.core.logging import logger
from app.schemas.document import DocumentChunk
from app.schemas.query import ScoredChunk
from app.services.embeddings import get_embedding_service

class VectorStoreService:
    """ChromaDB persistent vector database manager."""

    def __init__(self):
        self.embedding_service = get_embedding_service()
        self.client = chromadb.PersistentClient(
            path=str(settings.VECTOR_DB_DIR)
        )
        self.collection = self.client.get_or_create_collection(
            name="intelliretrieve_chunks",
            metadata={"hnsw:space": "cosine"}
        )

    def add_chunks(self, chunks: List[DocumentChunk]) -> int:
        """Embed and store document chunks into ChromaDB."""
        if not chunks:
            return 0

        ids = [c.chunk_id for c in chunks]
        texts = [c.content for c in chunks]
        metadatas = [c.metadata for c in chunks]

        # Generate embeddings
        embeddings = self.embedding_service.embed_documents(texts)

        # Upsert into ChromaDB collection
        self.collection.upsert(
            ids=ids,
            embeddings=embeddings,
            documents=texts,
            metadatas=metadatas
        )
        logger.info(f"Stored {len(chunks)} chunks in ChromaDB vector store.")
        return len(chunks)

    def search_vector(self, query: str, top_k: int = 5) -> List[ScoredChunk]:
        """Perform semantic cosine similarity search in ChromaDB."""
        if self.collection.count() == 0:
            return []

        query_embedding = self.embedding_service.embed_query(query)

        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=min(top_k, self.collection.count()),
            include=["documents", "metadatas", "distances"]
        )

        scored_chunks: List[ScoredChunk] = []
        if not results or not results["ids"] or not results["ids"][0]:
            return scored_chunks

        ids = results["ids"][0]
        documents = results["documents"][0]
        metadatas = results["metadatas"][0]
        distances = results["distances"][0]

        for chunk_id, doc_text, meta, dist in zip(ids, documents, metadatas, distances):
            # ChromaDB cosine distance range is [0, 2]. Similarity = 1 - (dist / 2) or 1 - dist
            sim_score = max(0.0, 1.0 - (dist / 2.0))
            scored_chunks.append(
                ScoredChunk(
                    chunk_id=chunk_id,
                    document_id=meta.get("document_id", ""),
                    filename=meta.get("filename", "unknown"),
                    content=doc_text,
                    page=meta.get("page"),
                    chunk_index=meta.get("chunk_index", 1),
                    vector_score=round(sim_score, 4),
                    metadata=meta
                )
            )

        return scored_chunks

    def delete_document(self, document_id: str) -> int:
        """Delete all chunks belonging to a specific document_id."""
        existing = self.collection.get(
            where={"document_id": document_id}
        )
        if existing and existing["ids"]:
            count = len(existing["ids"])
            self.collection.delete(ids=existing["ids"])
            logger.info(f"Deleted {count} chunks for document_id={document_id} from ChromaDB.")
            return count
        return 0

    def get_chunk_count(self) -> int:
        """Return total number of chunks stored in vector database."""
        return self.collection.count()

    def get_all_chunks(self) -> List[DocumentChunk]:
        """Fetch all stored document chunks (used for BM25 synchronization)."""
        count = self.collection.count()
        if count == 0:
            return []

        results = self.collection.get(
            include=["documents", "metadatas"]
        )
        chunks: List[DocumentChunk] = []
        for chunk_id, doc_text, meta in zip(results["ids"], results["documents"], results["metadatas"]):
            chunks.append(
                DocumentChunk(
                    chunk_id=chunk_id,
                    document_id=meta.get("document_id", ""),
                    filename=meta.get("filename", "unknown"),
                    content=doc_text,
                    page=meta.get("page"),
                    chunk_index=meta.get("chunk_index", 1),
                    total_chunks=meta.get("total_chunks", 1),
                    metadata=meta
                )
            )
        return chunks

_vector_store_instance = None

def get_vector_store_service() -> VectorStoreService:
    global _vector_store_instance
    if _vector_store_instance is None:
        _vector_store_instance = VectorStoreService()
    return _vector_store_instance
