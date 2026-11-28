from datetime import UTC, datetime
from typing import TYPE_CHECKING
import uuid

from sqlalchemy import DateTime, Enum as SAEnum, ForeignKey, Integer, String, Text, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base, JSONBType
from app.models.enums import CourseTier

if TYPE_CHECKING:
    from app.models.assessment import Enrolment, PracticalSubmission
    from app.models.credential import Certificate


def utc_now() -> datetime:
    return datetime.now(UTC)


DEFAULT_DISCLAIMER = (
    "Attests to facilitator-verified practical competency; "
    "not a nationally accredited NQF qualification."
)


class Course(Base):
    __tablename__ = "courses"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    slug: Mapped[str] = mapped_column(
        String(255), unique=True, index=True, nullable=False
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    tier: Mapped[CourseTier] = mapped_column(
        SAEnum(CourseTier, native_enum=False, length=32),
        nullable=False,
        index=True,
    )
    category_label: Mapped[str] = mapped_column(
        String(100), nullable=False, default="Practical"
    )
    cover_image_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    tags: Mapped[list[str]] = mapped_column(JSONBType, nullable=False, default=list)
    compliance_disclaimer: Mapped[str] = mapped_column(
        Text, nullable=False, default=DEFAULT_DISCLAIMER
    )
    pass_threshold: Mapped[int] = mapped_column(Integer, nullable=False, default=70)
    base_threshold: Mapped[int] = mapped_column(Integer, nullable=False, default=80)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now
    )

    lessons: Mapped[list["Lesson"]] = relationship(
        "Lesson",
        back_populates="course",
        order_by="Lesson.order_index",
        cascade="all, delete-orphan",
    )
    rubric_criteria: Mapped[list["RubricCriterion"]] = relationship(
        "RubricCriterion",
        back_populates="course",
        cascade="all, delete-orphan",
    )
    enrolments: Mapped[list["Enrolment"]] = relationship(
        "Enrolment",
        back_populates="course",
        cascade="all, delete-orphan",
    )
    submissions: Mapped[list["PracticalSubmission"]] = relationship(
        "PracticalSubmission",
        back_populates="course",
        cascade="all, delete-orphan",
    )
    certificates: Mapped[list["Certificate"]] = relationship(
        "Certificate",
        back_populates="course",
        cascade="all, delete-orphan",
    )


class Lesson(Base):
    __tablename__ = "lessons"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    course_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("courses.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    order_index: Mapped[int] = mapped_column(Integer, nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    content_markdown: Mapped[str] = mapped_column(Text, nullable=False)
    video_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now
    )

    course: Mapped["Course"] = relationship("Course", back_populates="lessons")


class RubricCriterion(Base):
    __tablename__ = "rubric_criteria"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    course_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("courses.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    criterion_code: Mapped[str] = mapped_column(String(100), nullable=False)
    label: Mapped[str] = mapped_column(String(255), nullable=False)
    max_points: Mapped[int] = mapped_column(Integer, nullable=False)
    observable_standard: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now
    )

    course: Mapped["Course"] = relationship("Course", back_populates="rubric_criteria")

