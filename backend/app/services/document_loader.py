import os
import re
from typing import List, Dict, Any, Tuple
from pathlib import Path
from pypdf import PdfReader
import docx

class DocumentLoaderError(Exception):
    """Custom exception for document loading and parsing errors."""
    pass

class ExtractedPage:
    def __init__(self, page_number: int, content: str):
        self.page_number = page_number
        self.content = content

class ExtractedDocument:
    def __init__(self, filename: str, file_type: str, pages: List[ExtractedPage], full_text: str):
        self.filename = filename
        self.file_type = file_type
        self.pages = pages
        self.full_text = full_text

def clean_text(text: str) -> str:
    """Clean document text by normalizing whitespace while preserving sentence boundaries."""
    if not text:
        return ""
    # Replace non-breaking spaces and control characters
    text = text.replace('\xa0', ' ').replace('\r\n', '\n').replace('\r', '\n')
    # Replace 3 or more consecutive newlines with 2 newlines (preserve paragraphs)
    text = re.sub(r'\n{3,}', '\n\n', text)
    # Replace multiple spaces/tabs within a single line with a single space
    lines = [re.sub(r'[ \t]+', ' ', line).strip() for line in text.split('\n')]
    return '\n'.join(lines).strip()

def load_pdf(file_path: Path) -> List[ExtractedPage]:
    """Extract page-by-page text from PDF file."""
    pages = []
    try:
        reader = PdfReader(str(file_path))
        if len(reader.pages) == 0:
            raise DocumentLoaderError(f"PDF file '{file_path.name}' contains no pages.")
            
        for idx, page in enumerate(reader.pages):
            page_text = page.extract_text() or ""
            cleaned = clean_text(page_text)
            pages.append(ExtractedPage(page_number=idx + 1, content=cleaned))
    except Exception as e:
        raise DocumentLoaderError(f"Error reading PDF '{file_path.name}': {str(e)}")
    return pages

def load_docx(file_path: Path) -> List[ExtractedPage]:
    """Extract text from DOCX file."""
    try:
        doc = docx.Document(str(file_path))
        full_paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
        full_text = clean_text("\n\n".join(full_paragraphs))
        return [ExtractedPage(page_number=1, content=full_text)]
    except Exception as e:
        raise DocumentLoaderError(f"Error reading DOCX '{file_path.name}': {str(e)}")

def load_txt(file_path: Path) -> List[ExtractedPage]:
    """Extract text from plain text or markdown file."""
    try:
        with open(file_path, "r", encoding="utf-8", errors="replace") as f:
            content = f.read()
        cleaned = clean_text(content)
        return [ExtractedPage(page_number=1, content=cleaned)]
    except Exception as e:
        raise DocumentLoaderError(f"Error reading file '{file_path.name}': {str(e)}")

def parse_document(file_path: Path) -> ExtractedDocument:
    """Validate and extract document text based on file extension."""
    if not file_path.exists():
        raise DocumentLoaderError(f"File does not exist: {file_path}")
        
    ext = file_path.suffix.lower()
    filename = file_path.name
    
    if ext == ".pdf":
        pages = load_pdf(file_path)
    elif ext == ".docx":
        pages = load_docx(file_path)
    elif ext in [".txt", ".md", ".markdown"]:
        pages = load_txt(file_path)
    else:
        raise DocumentLoaderError(f"Unsupported file type '{ext}'. Supported: .pdf, .docx, .txt, .md")
        
    full_text = "\n\n".join(p.content for p in pages if p.content.strip())
    if not full_text.strip():
        raise DocumentLoaderError(f"Extracted document '{filename}' is empty.")
        
    return ExtractedDocument(
        filename=filename,
        file_type=ext.replace(".", ""),
        pages=pages,
        full_text=full_text
    )
