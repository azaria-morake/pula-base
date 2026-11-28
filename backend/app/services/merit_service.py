from dataclasses import dataclass
from datetime import UTC, datetime
from decimal import Decimal, ROUND_HALF_UP
import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.assessment import AssessmentReview, PracticalSubmission
from app.models.course import Course
from app.models.credential import IncubationApplication
from app.models.enums import CourseTier, IncubationStatus
from app.models.user import LearnerProfile


@dataclass
class MeritEvaluationResult:
    rolling_merit_score: Decimal
    verified_courses_count: int
    verified_basic_courses_count: int
    incubation_eligible: bool
    incubation_status: IncubationStatus | None
    hub_zone: str


def _normalize_hub_base_name(hub_zone: str) -> str:
    cleaned = hub_zone.strip() or "Thembisa"
    if cleaned.lower().endswith("base"):
        return cleaned
    return f"{cleaned} Base"


async def evaluate_and_update_merit(
    db: AsyncSession,
    learner_id: uuid.UUID,
) -> MeritEvaluationResult:
    """Recalculate rolling merit score and evaluate Incubation Base eligibility.

    Rule:
    - Triggered whenever a passed assessment_reviews record is saved.
    - Computes rolling_merit_score across best verified practical score per course.
    - If learner has >= 2 verified BASIC courses AND rolling_merit_score >= 80.0,
      sets learner_profiles.incubation_eligible = True and upserts
      incubation_applications with status = ELIGIBLE_WAITLIST.
    """
    profile_stmt = select(LearnerProfile).where(LearnerProfile.user_id == learner_id)
    profile = (await db.execute(profile_stmt)).scalar_one_or_none()
    if profile is None:
        profile = LearnerProfile(
            user_id=learner_id,
            learner_status_badge="Freemium Learner",
            hub_zone="Thembisa",
            rolling_merit_score=Decimal("0.00"),
            incubation_eligible=False,
            funder_checklist={},
        )
        db.add(profile)
        await db.flush()

    reviews_stmt = (
        select(AssessmentReview.total_score, Course.id, Course.tier)
        .join(PracticalSubmission, AssessmentReview.submission_id == PracticalSubmission.id)
        .join(Course, PracticalSubmission.course_id == Course.id)
        .where(
            PracticalSubmission.learner_id == learner_id,
            AssessmentReview.passed.is_(True),
        )
    )
    rows = (await db.execute(reviews_stmt)).all()

    best_by_course: dict[uuid.UUID, tuple[int, CourseTier]] = {}
    for total_score, course_id, tier in rows:
        existing = best_by_course.get(course_id)
        if existing is None or total_score > existing[0]:
            best_by_course[course_id] = (total_score, tier)

    verified_count = len(best_by_course)
    verified_basic_count = sum(
        1 for _, tier in best_by_course.values() if tier == CourseTier.BASIC
    )
    verified_premium_count = sum(
        1 for _, tier in best_by_course.values() if tier == CourseTier.PREMIUM
    )

    if verified_count > 0:
        avg = sum(score for score, _ in best_by_course.values()) / Decimal(verified_count)
        rolling_score = avg.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    else:
        rolling_score = Decimal("0.00")

    profile.rolling_merit_score = rolling_score

    if verified_premium_count >= 1:
        profile.learner_status_badge = "Premium Learner"
    elif verified_basic_count >= 1 and profile.learner_status_badge == "Freemium Learner":
        profile.learner_status_badge = "Basic Learner"

    app_stmt = select(IncubationApplication).where(
        IncubationApplication.learner_id == learner_id
    )
    existing_app = (await db.execute(app_stmt)).scalar_one_or_none()

    meets_standard_rule = verified_basic_count >= 2 and rolling_score >= Decimal("80.00")
    retains_existing_grant = (
        existing_app is not None
        and profile.incubation_eligible
        and rolling_score >= Decimal("80.00")
    )

    hub_base_name = _normalize_hub_base_name(profile.hub_zone)
    incubation_status: IncubationStatus | None = None

    if meets_standard_rule or retains_existing_grant:
        profile.incubation_eligible = True
        if existing_app is None:
            existing_app = IncubationApplication(
                learner_id=learner_id,
                hub_zone=hub_base_name,
                status=IncubationStatus.ELIGIBLE_WAITLIST,
                qualified_at=datetime.now(UTC),
            )
            db.add(existing_app)
            await db.flush()
        incubation_status = existing_app.status
    else:
        if existing_app is not None and existing_app.status in (
            IncubationStatus.STALL_ASSIGNED,
            IncubationStatus.ACTIVE_VENDOR,
        ):
            profile.incubation_eligible = True
            incubation_status = existing_app.status
        else:
            profile.incubation_eligible = False
            incubation_status = existing_app.status if existing_app else None

    profile.updated_at = datetime.now(UTC)
    await db.flush()

    return MeritEvaluationResult(
        rolling_merit_score=rolling_score,
        verified_courses_count=verified_count,
        verified_basic_courses_count=verified_basic_count,
        incubation_eligible=profile.incubation_eligible,
        incubation_status=incubation_status,
        hub_zone=existing_app.hub_zone if existing_app else hub_base_name,
    )

