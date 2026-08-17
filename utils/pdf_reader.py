"""
pdf_reader.py
-------------
Utilities for extracting raw text from an uploaded resume PDF.
"""

from io import BytesIO
from typing import Union

from PyPDF2 import PdfReader


def extract_text_from_pdf(file: Union[str, BytesIO]) -> str:
    """
    Extract and return the concatenated text content of a PDF file.

    Parameters
    ----------
    file : str | BytesIO
        A file path, or a file-like object (e.g. Streamlit's UploadedFile).

    Returns
    -------
    str
        The extracted plain text. Returns an empty string if extraction fails.
    """
    try:
        reader = PdfReader(file)
        pages_text = []
        for page in reader.pages:
            text = page.extract_text() or ""
            pages_text.append(text)
        return "\n".join(pages_text).strip()
    except Exception as exc:  # noqa: BLE001
        print(f"[pdf_reader] Failed to extract text: {exc}")
        return ""


def get_pdf_page_count(file: Union[str, BytesIO]) -> int:
    """Return the number of pages in the PDF (0 if unreadable)."""
    try:
        reader = PdfReader(file)
        return len(reader.pages)
    except Exception as exc:  # noqa: BLE001
        print(f"[pdf_reader] Failed to count pages: {exc}")
        return 0


def clean_resume_text(text: str) -> str:
    """
    Light cleanup pass: collapse whitespace, strip stray control
    characters that sometimes leak in from PDF extraction.
    """
    if not text:
        return ""
    lines = [line.strip() for line in text.splitlines()]
    lines = [line for line in lines if line]
    return "\n".join(lines)
