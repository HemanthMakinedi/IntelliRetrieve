import pytest
from pathlib import Path
from app.services.document_loader import clean_text, parse_document, DocumentLoaderError

def test_clean_text():
    raw = "  Hello \t World!  \n\n\n\n Paragraph two.\xa0 "
    cleaned = clean_text(raw)
    assert "Hello World!" in cleaned
    assert "\n\nParagraph two." in cleaned

def test_parse_txt_document(tmp_path):
    txt_file = tmp_path / "sample.txt"
    txt_file.write_text("IntelliRetrieve is an intelligent RAG document assistant.\nIt uses BM25 and ChromaDB.", encoding="utf-8")

    doc = parse_document(txt_file)
    assert doc.filename == "sample.txt"
    assert doc.file_type == "txt"
    assert "IntelliRetrieve" in doc.full_text
    assert len(doc.pages) == 1

def test_parse_unsupported_file(tmp_path):
    unsupported = tmp_path / "sample.xyz"
    unsupported.write_text("data", encoding="utf-8")
    with pytest.raises(DocumentLoaderError) as exc_info:
        parse_document(unsupported)
    assert "Unsupported file type" in str(exc_info.value)
