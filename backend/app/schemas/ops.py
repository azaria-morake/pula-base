from datetime import datetime
import uuid

from pydantic import BaseModel, Field

from app.models.enums import CourseTier, IncubationStatus, SubmissionStatus
from app.schemas.course import RubricCriterionRead


class OpsLearnerSummary(BaseModel):
    id: uuid.UUID
    full_name: str
    email: str
    hub_zone: str
    rolling_merit_score: float


class OpsCourseSummary(BaseModel):
    id: uuid.UUID
    slug: str
    title: str
    tier: CourseTier
    pass_threshold: int
    base_threshold: int


class OpsQueueItem(BaseModel):
    submission_id: uuid.UUID
    status: SubmissionStatus
    submitted_at: datetime
    media_urls: list[str]
    learner_notes: str
    learner: OpsLearnerSummary
    course: OpsCourseSummary
    rubric_criteria: list[RubricCriterionRead]


class OpsReviewRequest(BaseModel):
    submission_id: uuid.UUID
    criteria_scores: dict[str, int] = Field(..., min_length=1)
    feedback_notes: str = Field(default="", max_length=4000)


class IssuedCertificateSummary(BaseModel):
    certificate_id: uuid.UUID
    verification_hash: str
    verification_url: str
    issued_at: datetime


class MeritSummaryRead(BaseModel):
    rolling_merit_score: float
    verified_courses_count: int
    verified_basic_courses_count: int
    incubation_eligible: bool
    incubation_status: IncubationStatus | None = None
    hub_zone: str


class OpsReviewResponse(BaseModel):
    review_id: uuid.UUID
    submission_id: uuid.UUID
    submission_status: SubmissionStatus
    total_score: int
    passed: bool
    feedback_notes: str
    verified_at: datetime
    certificate: IssuedCertificateSummary | None = None
    merit_summary: MeritSummaryRead | None = None


class HubRosterItem(BaseModel):
    application_id: uuid.UUID
    learner_id: uuid.UUID
    full_name: str
    email: str
    phone: str | None = None
    hub_zone: str
    status: IncubationStatus
    rolling_merit_score: float
    verified_certificates_count: int
    qualified_at: datetime

