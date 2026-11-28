from datetime import UTC, datetime
from typing import TYPE_CHECKING
import uuid

from sqlalchemy import DateTime, Enum as SAEnum, ForeignKey, String, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.enums import IncubationStatus

if TYPE_CHECKING:
    from app.models.assessment import PracticalSubmission
    from app.models.course import Course
    from app.models.user import User


def utc_now() -> datetime:
    return datetime.now(UTC)


class Certificate(Base):
    __tablename__ = "certificates"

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
    submission_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("practical_submissions.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
    )
    verification_hash: Mapped[str] = mapped_column(
        String(64), unique=True, index=True, nullable=False
    )
    issued_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now
    )

    learner: Mapped["User"] = relationship("User", back_populates="certificates")
    course: Mapped["Course"] = relationship("Course", back_populates="certificates")
    submission: Mapped["PracticalSubmission"] = relationship(
        "PracticalSubmission", back_populates="certificate"
    )


class IncubationApplication(Base):
    __tablename__ = "incubation_applications"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    learner_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        index=True,
        nullable=False,
    )
    hub_zone: Mapped[str] = mapped_column(String(150), index=True, nullable=False)
    status: Mapped[IncubationStatus] = mapped_column(
        SAEnum(IncubationStatus, native_enum=False, length=32),
        nullable=False,
        default=IncubationStatus.ELIGIBLE_WAITLIST,
    )
    qualified_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now
    )

    learner: Mapped["User"] = relationship(
        "User", back_populates="incubation_application"
    )

