from pathlib import Path

from fastapi import APIRouter, HTTPException, Query, Request, status

from app.api.deps import CurrentUser
from app.core.config import settings
from app.core.security import verify_upload_token
from app.schemas.submission import PresignUploadRequest, PresignUploadResponse
from app.services.storage_service import (
    StorageValidationError,
    generate_presigned_upload,
)

router = APIRouter(prefix="/uploads", tags=["Field Uploads"])


@router.post("/presign", response_model=PresignUploadResponse)
async def create_presigned_upload_url(
    payload: PresignUploadRequest,
    current_user: CurrentUser,
) -> PresignUploadResponse:
    try:
        presigned = generate_presigned_upload(
            learner_id=current_user.id,
            filename=payload.filename,
            content_type=payload.content_type,
            file_size_bytes=payload.file_size_bytes,
            course_slug=payload.course_slug,
        )
    except StorageValidationError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    return PresignUploadResponse(
        upload_url=presigned.upload_url,
        method=presigned.method,
        asset_key=presigned.asset_key,
        public_url=presigned.public_url,
        expires_in=presigned.expires_in,
        headers=presigned.headers,
        storage_provider=presigned.storage_provider,
    )


@router.put("/local/{asset_key:path}")
async def upload_local_signed_asset(
    asset_key: str,
    request: Request,
    content_type: str = Query(...),
    expires: int = Query(...),
    sig: str = Query(...),
    max_bytes: int = Query(default=0),
) -> dict[str, object]:
    """Local dev counterpart to S3 direct PUT uploads using HMAC-signed URLs."""
    normalized_key = asset_key.lstrip("/")
    if ".." in Path(normalized_key).parts:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid asset key path.",
        )

    if not verify_upload_token(
        asset_key=normalized_key,
        content_type=content_type.strip().lower(),
        expires_at=expires,
        signature=sig,
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid or expired presigned upload signature.",
        )

    body = await request.body()
    hard_cap = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
    allowed_cap = min(max_bytes, hard_cap) if max_bytes > 0 else hard_cap
    if len(body) == 0 or len(body) > allowed_cap:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded payload size is empty or exceeds permitted size.",
        )

    base_dir = Path(settings.LOCAL_UPLOAD_DIR).resolve()
    target_path = (base_dir / normalized_key).resolve()
    if not str(target_path).startswith(str(base_dir)):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid upload destination.",
        )

    target_path.parent.mkdir(parents=True, exist_ok=True)
    target_path.write_bytes(body)

    public_url = f"{settings.BACKEND_PUBLIC_URL.rstrip('/')}/uploads/{normalized_key}"
    return {
        "uploaded": True,
        "asset_key": normalized_key,
        "bytes_written": len(body),
        "public_url": public_url,
    }

