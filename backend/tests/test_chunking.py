import pytest
from app.services.document_loader import ExtractedDocument, ExtractedPage
from app.services.chunking import AdvancedChunker, generate_document_id

def test_generate_document_id():
    doc_id1 = generate_document_id("test.pdf")
    doc_id2 = generate_document_id("test.pdf")
    assert doc_id1 != doc_id2
    assert len(doc_id1) == 32

def test_advanced_chunker():
    doc = ExtractedDocument(
        filename="overview.txt",
        file_type="txt",
        pages=[ExtractedPage(page_number=1, content="Word " * 300)],
        full_text="Word " * 300
    )
    chunker = AdvancedChunker(chunk_size=200, chunk_overlap=30)
    chunks = chunker.chunk_document(doc, document_id="doc123")

    assert len(chunks) > 1
    assert chunks[0].document_id == "doc123"
    assert chunks[0].chunk_id == "doc123_c1"
    assert chunks[0].total_chunks == len(chunks)
    assert "filename" in chunks[0].metadata


def test_chunk_metadata_keeps_unique_storage_filename():
    doc = ExtractedDocument(
        filename="report.txt",
        file_type="txt",
        pages=[ExtractedPage(page_number=1, content="A short document.")],
        full_text="A short document.",
    )
    chunks = AdvancedChunker().chunk_document(
        doc,
        document_id="unique-id",
        storage_filename="unique-id_report.txt",
    )
    assert chunks[0].filename == "report.txt"
    assert chunks[0].metadata["filename"] == "report.txt"
    assert chunks[0].metadata["storage_filename"] == "unique-id_report.txt"
