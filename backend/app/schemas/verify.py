from datetime import datetime

from pydantic import BaseModel

from app.models.enums import CourseTier, IncubationStatus


class PublicVerificationResponse(BaseModel):
    verified: bool = True
    verification_hash: str
    verification_url: str
    learner_name: str
    hub_zone: str
    course_title: str
    course_slug: str
    course_tier: CourseTier
    score: int | None = None
    rolling_merit_score: float
    issued_at: datetime
    incubation_eligible: bool
    incubation_status: IncubationStatus | None = None
    compliance_disclaimer: str

