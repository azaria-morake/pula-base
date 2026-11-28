from datetime import UTC, datetime
from decimal import Decimal
from typing import TYPE_CHECKING, Any
import uuid

from sqlalchemy import Boolean, DateTime, Enum as SAEnum, ForeignKey, Numeric, String, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base, JSONBType
from app.models.enums import UserRole

if TYPE_CHECKING:
    from app.models.assessment import Enrolment, PracticalSubmission
    from app.models.credential import Certificate, IncubationApplication


def utc_now() -> datetime:
    return datetime.now(UTC)


class User(Base):
    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    full_name: Mapped[str] = mapped_column(String(255), nullable=False)
    email: Mapped[str] = mapped_column(
        String(255), unique=True, index=True, nullable=False
    )
    phone: Mapped[str | None] = mapped_column(String(50), nullable=True)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[UserRole] = mapped_column(
        SAEnum(UserRole, native_enum=False, length=32),
        nullable=False,
        default=UserRole.LEARNER,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now
    )

    learner_profile: Mapped["LearnerProfile | None"] = relationship(
        "LearnerProfile",
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan",
    )
    enrolments: Mapped[list["Enrolment"]] = relationship(
        "Enrolment",
        back_populates="learner",
        cascade="all, delete-orphan",
    )
    submissions: Mapped[list["PracticalSubmission"]] = relationship(
        "PracticalSubmission",
        back_populates="learner",
        cascade="all, delete-orphan",
    )
    certificates: Mapped[list["Certificate"]] = relationship(
        "Certificate",
        back_populates="learner",
        cascade="all, delete-orphan",
    )
    incubation_application: Mapped["IncubationApplication | None"] = relationship(
        "IncubationApplication",
        back_populates="learner",
        uselist=False,
        cascade="all, delete-orphan",
    )


class LearnerProfile(Base):
    __tablename__ = "learner_profiles"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        index=True,
        nullable=False,
    )
    learner_status_badge: Mapped[str] = mapped_column(
        String(100), nullable=False, default="Freemium Learner"
    )
    hub_zone: Mapped[str] = mapped_column(
        String(100), nullable=False, default="Thembisa"
    )
    rolling_merit_score: Mapped[Decimal] = mapped_column(
        Numeric(5, 2), nullable=False, default=Decimal("0.00")
    )
    incubation_eligible: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False
    )
    funder_checklist: Mapped[dict[str, Any]] = mapped_column(
        JSONBType, nullable=False, default=dict
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now, onupdate=utc_now
    )

    user: Mapped["User"] = relationship("User", back_populates="learner_profile")

