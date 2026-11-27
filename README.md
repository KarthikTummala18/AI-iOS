# DocuMind AI — Native iOS Document Intelligence

A full-stack starter project: SwiftUI iOS app + FastAPI backend + PDF extraction + retrieval-based document Q&A, with optional OpenAI and S3 integration.

## Included
- SwiftUI iOS app with PDF file import and VisionKit document scanning
- FastAPI backend with upload, document listing, and chat endpoints
- PDF text extraction using PyMuPDF
- Text chunking and local SQLite storage/retrieval
- Optional OpenAI answer generation
- Optional Amazon S3 document storage
- Dockerfile and Docker Compose

This is a development starter, not a production-secure document service. Add authentication, per-user authorization, encryption, malware scanning, retention/deletion controls, rate limiting, and production deployment hardening before handling sensitive documents.

## Requirements
- macOS and Xcode 16+ (or a compatible current Xcode)
- iOS 17+
- Python 3.11+
- Optional OpenAI API key and AWS S3 bucket

## Backend setup
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```
API docs: http://127.0.0.1:8000/docs

## iOS setup
1. Xcode → File → New → Project → iOS App.
2. Product name `DocuMindAI`, Interface SwiftUI, Language Swift.
3. Set deployment target to iOS 17+.
4. Add all Swift files in `ios/DocuMindAI/` to the Xcode target.
5. Add `NSCameraUsageDescription` with value: `DocuMind AI uses the camera to scan documents you choose to analyze.`
6. In `APIClient.swift`, use `http://127.0.0.1:8000` for Simulator. For a physical phone, use your Mac's LAN IP.
7. Run the backend, then build/run the iOS app.

The Swift source is supplied; create the `.xcodeproj` in Xcode on your Mac.

## API
- `GET /health`
- `GET /documents`
- `POST /documents/upload` (multipart field: `file`, PDF only)
- `POST /chat` (JSON: `question`, optional `document_ids`)

## Optional OpenAI
Set `OPENAI_API_KEY` in `backend/.env`. Without it, chat returns relevant extracted excerpts instead of a generated answer.

## Optional S3
Set `AWS_REGION` and `S3_BUCKET`; use an AWS profile or IAM role. Do not hardcode AWS credentials.

## Current limitations
- Backend extracts selectable PDF text. Image-only/scanned PDFs need OCR processing; the iOS scanner currently creates PDFs from camera images, so OCR worker integration is a next milestone.
- Retrieval is lightweight lexical matching, not vector search yet.
- SQLite is for local development. Replace with PostgreSQL + pgvector or Pinecone for a deployed multi-user system.
- CORS is permissive for local development; restrict it before deployment.
- Local HTTP is for development only; use HTTPS in deployed environments.

## Next milestones
1. Add OCR for image-only PDFs (Apple Vision on-device or backend OCR).
2. Add embeddings, hybrid search, reranking, and page-level citations.
3. Add Sign in with Apple/OAuth and tenant-aware access controls.
4. Add SQS + worker queue for asynchronous ingestion.
5. Add tests, Terraform, CI/CD, and deploy to ECS/Fargate.

## Official references
- SwiftUI: https://developer.apple.com/documentation/swiftui
- VisionKit scanner: https://developer.apple.com/documentation/visionkit/vndocumentcameraviewcontroller
- Vision text recognition: https://developer.apple.com/documentation/vision
