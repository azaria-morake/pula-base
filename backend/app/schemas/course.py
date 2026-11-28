from datetime import datetime
import uuid

from pydantic import BaseModel, ConfigDict

from app.models.enums import CourseTier, EnrolmentStatus


class LessonRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    order_index: int
    title: str
    content_markdown: str
    video_url: str | None = None


class RubricCriterionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    criterion_code: str
    label: str
    max_points: int
    observable_standard: str


class LearnerEnrolmentBrief(BaseModel):
    id: uuid.UUID
    progress_percent: int
    current_step_label: str
    status: EnrolmentStatus
    updated_at: datetime


class CourseSummaryRead(BaseModel):
    id: uuid.UUID
    slug: str
    title: str
    tier: CourseTier
    category_label: str
    badge_label: str
    cover_image_url: str | None = None
    tags: list[str]
    compliance_disclaimer: str
    pass_threshold: int
    base_threshold: int
    lesson_count: int
    rubric_count: int
    enrolment: LearnerEnrolmentBrief | None = None


class CourseDetailRead(CourseSummaryRead):
    lessons: list[LessonRead]
    rubric_criteria: list[RubricCriterionRead]


class EnrolResponse(BaseModel):
    enrolment_id: uuid.UUID
    course_id: uuid.UUID
    course_slug: str
    learner_id: uuid.UUID
    progress_percent: int
    current_step_label: str
    status: EnrolmentStatus
    updated_at: datetime

