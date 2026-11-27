from pathlib import Path
import boto3
from .config import AWS_REGION, S3_BUCKET, UPLOAD_DIR

def save_document(document_id: str, filename: str, content: bytes) -> str:
    safe_name = Path(filename).name.replace("/", "_").replace("\\\\", "_")
    key = f"documents/{document_id}/{safe_name}"
    if S3_BUCKET:
        boto3.client("s3", region_name=AWS_REGION).put_object(
            Bucket=S3_BUCKET, Key=key, Body=content, ContentType="application/pdf"
        )
        return f"s3://{S3_BUCKET}/{key}"
    destination = UPLOAD_DIR / f"{document_id}_{safe_name}"
    destination.write_bytes(content)
    return str(destination)
