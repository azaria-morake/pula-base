from datetime import datetime
import uuid

from pydantic import BaseModel, Field, model_validator

from app.models.enums import SubmissionStatus


class PresignUploadRequest(BaseModel):
    filename: str = Field(..., min_length=1, max_length=255)
    content_type: str = Field(..., min_length=3, max_length=100)
    file_size_bytes: int = Field(..., gt=0)
    course_slug: str | None = Field(default=None, max_length=255)


class PresignUploadResponse(BaseModel):
    upload_url: str
    method: str
    asset_key: str
    public_url: str
    expires_in: int
    headers: dict[str, str]
    storage_provider: str


class SubmissionCreateRequest(BaseModel):
    course_id: uuid.UUID | None = None
    course_slug: str | None = None
    media_urls: list[str] = Field(..., min_length=1, max_length=10)
    learner_notes: str = Field(default="", max_length=4000)

    @model_validator(mode="after")
    def require_course_identifier(self) -> "SubmissionCreateRequest":
        if self.course_id is None and not (self.course_slug and self.course_slug.strip()):
            raise ValueError("Either course_id or course_slug must be provided.")
        return self


class SubmissionRead(BaseModel):
    id: uuid.UUID
    learner_id: uuid.UUID
    course_id: uuid.UUID
    course_slug: str
    course_title: str
    media_urls: list[str]
    learner_notes: str
    status: SubmissionStatus
    submitted_at: datetime
    total_score: int | None = None
    passed: bool | None = None
    feedback_notes: str | None = None
    certificate_hash: str | None = None

