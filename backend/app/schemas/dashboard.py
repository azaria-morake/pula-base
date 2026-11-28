from datetime import datetime
from typing import Any
import uuid

from pydantic import BaseModel

from app.models.enums import CourseTier, EnrolmentStatus, IncubationStatus


class LearnerIdentitySummary(BaseModel):
    id: uuid.UUID
    full_name: str
    initials: str
    email: str
    learner_status_badge: str
    hub_zone: str
    rolling_merit_score: float
    incubation_eligible: bool
    target_hub: str
    incubation_status: IncubationStatus | None = None


class DashboardKPISummary(BaseModel):
    rolling_merit_score_percent: float
    merit_status_label: str
    incubation_eligible: bool
    incubation_badge_label: str
    target_hub_label: str


class SidebarActiveCourseItem(BaseModel):
    course_id: uuid.UUID
    slug: str
    title: str
    tier: CourseTier
    progress_percent: int
    status: EnrolmentStatus


class CourseProgressCard(BaseModel):
    enrolment_id: uuid.UUID
    course_id: uuid.UUID
    slug: str
    title: str
    tier: CourseTier
    category_label: str
    badge_label: str
    cover_image_url: str | None = None
    tags: list[str]
    progress_percent: int
    status: EnrolmentStatus
    status_pill_label: str | None = None
    current_step_label: str
    footer_status_text: str
    certificate_hash: str | None = None
    updated_at: datetime


class LearnerDashboardResponse(BaseModel):
    learner: LearnerIdentitySummary
    kpis: DashboardKPISummary
    sidebar_active_courses: list[SidebarActiveCourseItem]
    in_progress_count: int
    course_progress_cards: list[CourseProgressCard]
    funder_checklist: dict[str, Any]


class FunderChecklistUpdateRequest(BaseModel):
    funder_checklist: dict[str, Any]


class PortfolioCertificateItem(BaseModel):
    certificate_id: uuid.UUID
    verification_hash: str
    verification_url: str
    course_id: uuid.UUID
    course_slug: str
    course_title: str
    course_tier: CourseTier
    total_score: int | None = None
    issued_at: datetime
    incubation_eligible: bool
    compliance_disclaimer: str

