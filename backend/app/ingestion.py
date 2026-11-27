import re
import fitz
from PIL import Image
import pytesseract
from io import BytesIO

def extract_pdf_pages(pdf_bytes: bytes):
    pages = []
    with fitz.open(stream=pdf_bytes, filetype="pdf") as pdf:
        for index, page in enumerate(pdf, start=1):
            text = page.get_text("text").strip()
            if not text:
                # OCR fallback for image-only/scanned pages. Requires Tesseract installed.
                pix = page.get_pixmap(matrix=fitz.Matrix(2, 2), alpha=False)
                image = Image.open(BytesIO(pix.tobytes("png")))
                text = pytesseract.image_to_string(image).strip()
            if text:
                pages.append((index, text))
    return pages

def chunk_text(text: str, size: int = 180, overlap: int = 30):
    words = re.findall(r"\S+", text)
    chunks, start = [], 0
    while start < len(words):
        end = min(start + size, len(words))
        chunks.append(" ".join(words[start:end]))
        if end == len(words):
            break
        start = max(end - overlap, start + 1)
    return chunks
