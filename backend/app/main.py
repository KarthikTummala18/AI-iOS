from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .config import MAX_UPLOAD_MB
from .db import init_db, connect
from .schemas import DocumentOut, ChatRequest, ChatResponse, SourceOut
from .storage import save_document
from .ingestion import extract_pdf_pages, chunk_text
from .retrieval import retrieve
from .answering import generate_answer

app = FastAPI(title="DocuMind AI API", version="0.1.0")
app.add_middleware(
    CORSMiddleware, allow_origins=["*"], allow_credentials=False,
    allow_methods=["GET", "POST"], allow_headers=["*"]
)

@app.on_event("startup")
def startup():
    init_db()

@app.get("/health")
def health():
    return {"status": "ok", "service": "documind-ai"}

@app.get("/documents", response_model=list[DocumentOut])
def list_documents():
    with connect() as conn:
        rows = conn.execute("SELECT id, filename, created_at FROM documents ORDER BY created_at DESC").fetchall()
    return [dict(row) for row in rows]

@app.post("/documents/upload", response_model=DocumentOut)
async def upload_document(file: UploadFile = File(...)):
    filename = Path(file.filename or "upload.pdf").name
    if not filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=415, detail="Only PDF files are supported.")
    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")
    if len(content) > MAX_UPLOAD_MB * 1024 * 1024:
        raise HTTPException(status_code=413, detail=f"File exceeds {MAX_UPLOAD_MB} MB.")
    try:
        pages = extract_pdf_pages(content)
    except Exception as exc:
        raise HTTPException(status_code=400, detail="Could not read this PDF.") from exc
    if not pages:
        raise HTTPException(status_code=422, detail="No selectable PDF text found. OCR processing is a planned extension.")
    doc_id = str(uuid4())
    created = datetime.now(timezone.utc).isoformat()
    storage_key = save_document(doc_id, filename, content)
    with connect() as conn:
        conn.execute("INSERT INTO documents(id, filename, storage_key, created_at) VALUES (?, ?, ?, ?)",
                     (doc_id, filename, storage_key, created))
        for page_number, page_text in pages:
            for chunk_index, chunk in enumerate(chunk_text(page_text)):
                conn.execute("INSERT INTO chunks(document_id, page_number, chunk_index, content) VALUES (?, ?, ?, ?)",
                             (doc_id, page_number, chunk_index, chunk))
        conn.commit()
    return {"id": doc_id, "filename": filename, "created_at": created}

@app.post("/chat", response_model=ChatResponse)
def chat(payload: ChatRequest):
    contexts = retrieve(payload.question, payload.document_ids)
    answer = generate_answer(payload.question, contexts)
    sources = [SourceOut(document_id=c["document_id"], filename=c["filename"],
                         page_number=c["page_number"], excerpt=c["content"][:260])
               for c in contexts]
    return {"answer": answer, "sources": sources}
