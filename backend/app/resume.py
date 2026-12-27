"""Read the text out of an uploaded PDF resume."""
from io import BytesIO

from fastapi import HTTPException
from pypdf import PdfReader

from .ai import service

MAX_BYTES = 5 * 1024 * 1024
MAX_CHARS = 30_000


def read_pdf(filename, data):
    if not filename.lower().endswith(".pdf") or not data.startswith(b"%PDF"):
        raise HTTPException(400, "Only PDF files are accepted")
    if len(data) > MAX_BYTES:
        raise HTTPException(400, "The file is larger than 5 MB")
    try:
        text = "\n".join(page.extract_text() or "" for page in PdfReader(BytesIO(data)).pages)
    except Exception:
        raise HTTPException(400, "This PDF could not be read")
    text = text.replace("\x00", "").strip()
    if len(text) < 30:  # probably a scanned page: try OCR
        text = service.ocr_pdf(data).replace("\x00", "").strip()
    if len(text) < 30:
        raise HTTPException(400, "No text found. Scanned resumes need a Gemini API key for OCR")
    return text[:MAX_CHARS]
