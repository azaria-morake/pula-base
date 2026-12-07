from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
import re
from urllib.parse import urlencode
import uuid

import boto3
from botocore.config import Config as BotoConfig

from app.core.config import settings
from app.core.security import sign_upload_token

ALLOWED_CONTENT_TYPES: dict[str, str] = {
    "image/jpeg": "jpg",
    "image/jpg": "jpg",
    "image/png": "png",
    "image/webp": "webp",
    "image/heic": "heic",
    "video/mp4": "mp4",
    "video/webm": "webm",
    "video/quicktime": "mov",
}


class StorageValidationError(ValueError):
    pass


@dataclass
class PresignedUploadResult:
    upload_url: str
    method: str
    asset_key: str
    public_url: str
    expires_in: int
    headers: dict[str, str]
    storage_provider: str


def _sanitize_segment(raw: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9_-]+", "-", raw.strip().lower()).strip("-")
    return cleaned or "general"


def validate_upload_params(content_type: str, file_size_bytes: int) -> str:
    normalized_ct = content_type.strip().lower()
    if normalized_ct not in ALLOWED_CONTENT_TYPES:
        allowed = ", ".join(sorted(ALLOWED_CONTENT_TYPES.keys()))
        raise StorageValidationError(
            f"Unsupported content_type '{content_type}'. Allowed types: {allowed}"
        )

    max_bytes = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
    if file_size_bytes <= 0:
        raise StorageValidationError("file_size_bytes must be greater than 0.")
    if file_size_bytes > max_bytes:
        raise StorageValidationError(
            f"File exceeds maximum allowed size of {settings.MAX_UPLOAD_SIZE_MB} MB."
        )

    return ALLOWED_CONTENT_TYPES[normalized_ct]


def _build_s3_public_url(asset_key: str) -> str:
    if settings.S3_PUBLIC_BASE_URL:
        return f"{settings.S3_PUBLIC_BASE_URL.rstrip('/')}/{asset_key}"
    if settings.S3_ENDPOINT_URL:
        return (
            f"{settings.S3_ENDPOINT_URL.rstrip('/')}/{settings.S3_BUCKET_NAME}/{asset_key}"
        )
    return f"https://{settings.S3_BUCKET_NAME}.s3.{settings.S3_REGION}.amazonaws.com/{asset_key}"


def store_uploaded_bytes(
    learner_id: uuid.UUID,
    filename: str,
    content_type: str,
    data: bytes,
    course_slug: str | None = None,
) -> tuple[str, str]:
    """Store multipart proof file bytes to S3 (if configured) or local ./uploads."""
    ext = validate_upload_params(content_type=content_type, file_size_bytes=len(data))
    normalized_ct = content_type.strip().lower()
    slug_segment = _sanitize_segment(course_slug or "field-proof")
    stem = _sanitize_segment(Path(filename).stem)[:40]
    asset_key = f"proofs/{learner_id}/{slug_segment}/{uuid.uuid4().hex[:12]}-{stem}.{ext}"

    if settings.s3_enabled:
        s3_client = boto3.client(
            "s3",
            endpoint_url=settings.S3_ENDPOINT_URL,
            region_name=settings.S3_REGION,
            aws_access_key_id=settings.S3_ACCESS_KEY_ID,
            aws_secret_access_key=settings.S3_SECRET_ACCESS_KEY,
            config=BotoConfig(signature_version="s3v4"),
        )
        s3_client.put_object(
            Bucket=settings.S3_BUCKET_NAME,
            Key=asset_key,
            Body=data,
            ContentType=normalized_ct,
        )
        return asset_key, _build_s3_public_url(asset_key)

    base_dir = Path(settings.LOCAL_UPLOAD_DIR).resolve()
    target_path = (base_dir / asset_key).resolve()
    target_path.parent.mkdir(parents=True, exist_ok=True)
    target_path.write_bytes(data)
    public_url = f"{settings.BACKEND_PUBLIC_URL.rstrip('/')}/uploads/{asset_key}"
    return asset_key, public_url


def generate_presigned_upload(
    learner_id: uuid.UUID,
    filename: str,
    content_type: str,
    file_size_bytes: int,
    course_slug: str | None = None,
) -> PresignedUploadResult:
    """Generate a time-limited pre-signed PUT URL for direct-to-bucket field uploads."""
    ext = validate_upload_params(content_type=content_type, file_size_bytes=file_size_bytes)
    normalized_ct = content_type.strip().lower()
    slug_segment = _sanitize_segment(course_slug or "field-proof")
    stem = _sanitize_segment(Path(filename).stem)[:40]
    asset_key = f"proofs/{learner_id}/{slug_segment}/{uuid.uuid4().hex[:12]}-{stem}.{ext}"
    expires_in = settings.PRESIGN_EXPIRES_SECONDS

    if settings.s3_enabled:
        s3_client = boto3.client(
            "s3",
            endpoint_url=settings.S3_ENDPOINT_URL,
            region_name=settings.S3_REGION,
            aws_access_key_id=settings.S3_ACCESS_KEY_ID,
            aws_secret_access_key=settings.S3_SECRET_ACCESS_KEY,
            config=BotoConfig(signature_version="s3v4"),
        )
        upload_url = s3_client.generate_presigned_url(
            ClientMethod="put_object",
            Params={
                "Bucket": settings.S3_BUCKET_NAME,
                "Key": asset_key,
                "ContentType": normalized_ct,
            },
            ExpiresIn=expires_in,
        )
        return PresignedUploadResult(
            upload_url=upload_url,
            method="PUT",
            asset_key=asset_key,
            public_url=_build_s3_public_url(asset_key),
            expires_in=expires_in,
            headers={"Content-Type": normalized_ct},
            storage_provider="s3",
        )

    expires_at = int(datetime.now(UTC).timestamp()) + expires_in
    sig = sign_upload_token(
        asset_key=asset_key,
        content_type=normalized_ct,
        expires_at=expires_at,
    )
    query = urlencode(
        {
            "content_type": normalized_ct,
            "max_bytes": file_size_bytes,
            "expires": expires_at,
            "sig": sig,
        }
    )
    base_url = settings.BACKEND_PUBLIC_URL.rstrip("/")
    upload_url = f"{base_url}{settings.API_V1_STR}/uploads/local/{asset_key}?{query}"
    public_url = f"{base_url}/uploads/{asset_key}"

    return PresignedUploadResult(
        upload_url=upload_url,
        method="PUT",
        asset_key=asset_key,
        public_url=public_url,
        expires_in=expires_in,
        headers={"Content-Type": normalized_ct},
        storage_provider="local",
    )
