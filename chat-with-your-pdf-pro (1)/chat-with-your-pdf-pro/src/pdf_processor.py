"""
PDF text extraction and chunking.

Each chunk carries metadata (source filename + page number) so that answers
generated later can cite exactly where information came from.

Author: Bhanu Jai Chandu
"""
from dataclasses import dataclass
from typing import List
from pypdf import PdfReader


@dataclass
class Chunk:
    text: str
    source: str
    page: int
    chunk_id: str


def extract_pages(file_bytes, filename: str) -> List[tuple]:
    """Return a list of (page_number, page_text) tuples for a PDF file."""
    reader = PdfReader(file_bytes)
    pages = []
    for i, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        text = text.strip()
        if text:
            pages.append((i, text))
    return pages


def chunk_text(text: str, chunk_size: int, overlap: int) -> List[str]:
    """Split text into overlapping chunks by character count, breaking on
    whitespace where possible to avoid cutting words in half."""
    if len(text) <= chunk_size:
        return [text]

    chunks = []
    start = 0
    text_len = len(text)

    while start < text_len:
        end = min(start + chunk_size, text_len)
        if end < text_len:
            space_idx = text.rfind(" ", start, end)
            if space_idx > start:
                end = space_idx

        piece = text[start:end].strip()
        if piece:
            chunks.append(piece)

        if end >= text_len:
            break

        next_start = end - overlap
        if next_start <= start:  # guarantee forward progress, avoid infinite loop
            next_start = end
        start = next_start

    return chunks


def process_pdf(file_bytes, filename: str, chunk_size: int, overlap: int) -> List[Chunk]:
    """Extract + chunk a single PDF, returning Chunk objects with metadata."""
    chunks = []
    for page_num, page_text in extract_pages(file_bytes, filename):
        for idx, piece in enumerate(chunk_text(page_text, chunk_size, overlap)):
            chunk_id = f"{filename}::p{page_num}::c{idx}"
            chunks.append(Chunk(text=piece, source=filename, page=page_num, chunk_id=chunk_id))
    return chunks


def process_pdfs(files, chunk_size: int, overlap: int) -> List[Chunk]:
    """Process multiple uploaded PDF files (Streamlit UploadedFile objects)."""
    all_chunks = []
    for f in files:
        all_chunks.extend(process_pdf(f, f.name, chunk_size, overlap))
    return all_chunks
