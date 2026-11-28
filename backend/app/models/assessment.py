from datetime import UTC, datetime
from typing import TYPE_CHECKING
import uuid

from sqlalchemy import (
    Boolean,
    DateTime,
    Enum as SAEnum,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
    Uuid,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base, JSONBType
from app.models.enums import EnrolmentStatus, SubmissionStatus

if TYPE_CHECKING:
    from app.models.course import Course
    from app.models.credential import Certificate
    from app.models.user import User


def utc_now() -> datetime:
    return datetime.now(UTC)


class Enrolment(Base):
    __tablename__ = "enrolments"
    __table_args__ = (
        UniqueConstraint("learner_id", "course_id", name="uq_enrolment_learner_course"),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    learner_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    course_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("courses.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    progress_percent: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    current_step_label: Mapped[str] = mapped_column(
        String(255), nullable=False, default="Step 1 • Getting Started"
    )
    status: Mapped[EnrolmentStatus] = mapped_column(
        SAEnum(EnrolmentStatus, native_enum=False, length=32),
        nullable=False,
        default=EnrolmentStatus.IN_PROGRESS,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now, onupdate=utc_now
    )

    learner: Mapped["User"] = relationship("User", back_populates="enrolments")
    course: Mapped["Course"] = relationship("Course", back_populates="enrolments")


class PracticalSubmission(Base):
    __tablename__ = "practical_submissions"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    learner_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    course_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("courses.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    media_urls: Mapped[list[str]] = mapped_column(
        JSONBType, nullable=False, default=list
    )
    learner_notes: Mapped[str] = mapped_column(Text, nullable=False, default="")
    status: Mapped[SubmissionStatus] = mapped_column(
        SAEnum(SubmissionStatus, native_enum=False, length=32),
        nullable=False,
        default=SubmissionStatus.PENDING_REVIEW,
        index=True,
    )
    submitted_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now
    )

    learner: Mapped["User"] = relationship("User", back_populates="submissions")
    course: Mapped["Course"] = relationship("Course", back_populates="submissions")
    review: Mapped["AssessmentReview | None"] = relationship(
        "AssessmentReview",
        back_populates="submission",
        uselist=False,
        cascade="all, delete-orphan",
    )
    certificate: Mapped["Certificate | None"] = relationship(
        "Certificate",
        back_populates="submission",
        uselist=False,
        cascade="all, delete-orphan",
    )


class AssessmentReview(Base):
    __tablename__ = "assessment_reviews"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    submission_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("practical_submissions.id", ondelete="CASCADE"),
        unique=True,
        index=True,
        nullable=False,
    )
    facilitator_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id"),
        index=True,
        nullable=False,
    )
    criteria_scores: Mapped[dict[str, int]] = mapped_column(
        JSONBType, nullable=False, default=dict
    )
    total_score: Mapped[int] = mapped_column(Integer, nullable=False)
    passed: Mapped[bool] = mapped_column(Boolean, nullable=False)
    feedback_notes: Mapped[str] = mapped_column(Text, nullable=False, default="")
    verified_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now
    )

    submission: Mapped["PracticalSubmission"] = relationship(
        "PracticalSubmission", back_populates="review"
    )
    facilitator: Mapped["User"] = relationship("User")

