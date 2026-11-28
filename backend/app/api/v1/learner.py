from datetime import UTC, datetime
from decimal import Decimal
import uuid

from fastapi import APIRouter, Query
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.api.deps import CurrentUser, DbSession
from app.models.assessment import Enrolment, PracticalSubmission
from app.models.credential import Certificate, IncubationApplication
from app.models.enums import EnrolmentStatus, IncubationStatus
from app.models.user import LearnerProfile
from app.schemas.auth import compute_initials
from app.schemas.dashboard import (
    CourseProgressCard,
    DashboardKPISummary,
    FunderChecklistUpdateRequest,
    LearnerDashboardResponse,
    LearnerIdentitySummary,
    PortfolioCertificateItem,
    SidebarActiveCourseItem,
)
from app.services.qr_service import build_verification_url

router = APIRouter(prefix="/learner", tags=["Learner Dashboard"])


def _merit_band(score: float) -> str:
    if score >= 80.0:
        return "High/Green"
    if score >= 70.0:
        return "Pass/Amber"
    return "Developing"


def _format_target_hub(hub_zone: str, app: IncubationApplication | None) -> str:
    base_name = app.hub_zone if app else (
        hub_zone if hub_zone.lower().endswith("base") else f"{hub_zone} Base"
    )
    if app is None:
        return f"{base_name} (not yet eligible)"
    if app.status == IncubationStatus.ELIGIBLE_WAITLIST:
        return f"{base_name} (waitlist)"
    if app.status == IncubationStatus.STALL_ASSIGNED:
        return f"{base_name} (stall assigned)"
    return f"{base_name} (active vendor)"


def _status_pill(status: EnrolmentStatus) -> str | None:
    if status == EnrolmentStatus.PENDING_REVIEW:
        return "Pending Facilitator Review"
    if status == EnrolmentStatus.VERIFIED:
        return "VERIFIED"
    return None


def _footer_status_text(status: EnrolmentStatus, progress_percent: int) -> str:
    if status == EnrolmentStatus.VERIFIED:
        return "QR Certificate Issued"
    if status == EnrolmentStatus.PENDING_REVIEW:
        return "Submitted Field Proof"
    if progress_percent > 0:
        return "Draft Assignment"
    return "Not Started"


@router.get("/dashboard", response_model=LearnerDashboardResponse)
async def get_learner_dashboard(
    current_user: CurrentUser,
    db: DbSession,
    q: str | None = Query(default=None, description="Optional search filter on enrolled courses"),
) -> LearnerDashboardResponse:
    profile = (
        await db.execute(
            select(LearnerProfile).where(LearnerProfile.user_id == current_user.id)
        )
    ).scalar_one_or_none()
    if profile is None:
        profile = LearnerProfile(
            user_id=current_user.id,
            learner_status_badge="Freemium Learner",
            hub_zone="Thembisa",
            rolling_merit_score=Decimal("0.00"),
            incubation_eligible=False,
            funder_checklist={},
        )
        db.add(profile)
        await db.commit()
        await db.refresh(profile)

    incubation_app = (
        await db.execute(
            select(IncubationApplication).where(
                IncubationApplication.learner_id == current_user.id
            )
        )
    ).scalar_one_or_none()

    enrolments = (
        await db.execute(
            select(Enrolment)
            .options(selectinload(Enrolment.course))
            .where(Enrolment.learner_id == current_user.id)
            .order_by(Enrolment.created_at.asc())
        )
    ).scalars().all()

    certs = (
        await db.execute(
            select(Certificate).where(Certificate.learner_id == current_user.id)
        )
    ).scalars().all()
    cert_by_course: dict[uuid.UUID, str] = {
        c.course_id: c.verification_hash for c in certs
    }

    merit_float = float(profile.rolling_merit_score)
    target_hub_str = _format_target_hub(profile.hub_zone, incubation_app)

    sidebar_items: list[SidebarActiveCourseItem] = []
    cards: list[CourseProgressCard] = []

    query_lower = q.strip().lower() if q and q.strip() else None

    for enr in enrolments:
        course = enr.course
        sidebar_items.append(
            SidebarActiveCourseItem(
                course_id=course.id,
                slug=course.slug,
                title=course.title,
                tier=course.tier,
                progress_percent=enr.progress_percent,
                status=enr.status,
            )
        )

        # Exclude 0% unstarted courses or duplicate foundational intro from active 3-card focus only if not matching search?
        # Keep all enrolled courses with progress > 0 in main grid by default (matches screenshot: Spinach 60%, Compost 20%, Land Ownership 100%; or all matching search).
        if query_lower:
            haystack = f"{course.title} {' '.join(course.tags or [])}".lower()
            if query_lower not in haystack:
                continue

        cards.append(
            CourseProgressCard(
                enrolment_id=enr.id,
                course_id=course.id,
                slug=course.slug,
                title=course.title,
                tier=course.tier,
                category_label=course.category_label,
                badge_label=f"{course.tier.value} • {course.category_label}",
                cover_image_url=course.cover_image_url,
                tags=list(course.tags or []),
                progress_percent=enr.progress_percent,
                status=enr.status,
                status_pill_label=_status_pill(enr.status),
                current_step_label=enr.current_step_label,
                footer_status_text=_footer_status_text(enr.status, enr.progress_percent),
                certificate_hash=cert_by_course.get(course.id),
                updated_at=enr.updated_at,
            )
        )

    # Sort cards so active in-progress/pending review cards appear prominently first
    status_priority = {
        EnrolmentStatus.PENDING_REVIEW: 0,
        EnrolmentStatus.IN_PROGRESS: 1,
        EnrolmentStatus.VERIFIED: 2,
    }
    cards.sort(
        key=lambda c: (
            1 if c.progress_percent == 0 else 0,
            status_priority.get(c.status, 3),
            -c.updated_at.timestamp(),
        )
    )

    in_progress_count = sum(
        1
        for enr in enrolments
        if enr.status in (EnrolmentStatus.IN_PROGRESS, EnrolmentStatus.PENDING_REVIEW)
        and enr.progress_percent > 0
    )

    return LearnerDashboardResponse(
        learner=LearnerIdentitySummary(
            id=current_user.id,
            full_name=current_user.full_name,
            initials=compute_initials(current_user.full_name),
            email=current_user.email,
            learner_status_badge=profile.learner_status_badge,
            hub_zone=profile.hub_zone,
            rolling_merit_score=merit_float,
            incubation_eligible=profile.incubation_eligible,
            target_hub=target_hub_str,
            incubation_status=incubation_app.status if incubation_app else None,
        ),
        kpis=DashboardKPISummary(
            rolling_merit_score_percent=merit_float,
            merit_status_label=_merit_band(merit_float),
            incubation_eligible=profile.incubation_eligible,
            incubation_badge_label="Check" if profile.incubation_eligible else "Locked",
            target_hub_label=target_hub_str,
        ),
        sidebar_active_courses=sidebar_items,
        in_progress_count=in_progress_count,
        course_progress_cards=cards,
        funder_checklist=profile.funder_checklist or {},
    )


@router.get("/portfolio", response_model=list[PortfolioCertificateItem])
async def get_learner_portfolio(
    current_user: CurrentUser,
    db: DbSession,
) -> list[PortfolioCertificateItem]:
    profile = (
        await db.execute(
            select(LearnerProfile).where(LearnerProfile.user_id == current_user.id)
        )
    ).scalar_one_or_none()
    eligible = bool(profile.incubation_eligible) if profile else False

    certs = (
        await db.execute(
            select(Certificate)
            .options(
                selectinload(Certificate.course),
                selectinload(Certificate.submission).selectinload(
                    PracticalSubmission.review
                ),
            )
            .where(Certificate.learner_id == current_user.id)
            .order_by(Certificate.issued_at.desc())
        )
    ).scalars().all()

    items: list[PortfolioCertificateItem] = []
    for cert in certs:
        review = cert.submission.review if cert.submission else None
        items.append(
            PortfolioCertificateItem(
                certificate_id=cert.id,
                verification_hash=cert.verification_hash,
                verification_url=build_verification_url(cert.verification_hash),
                course_id=cert.course.id,
                course_slug=cert.course.slug,
                course_title=cert.course.title,
                course_tier=cert.course.tier,
                total_score=review.total_score if review else None,
                issued_at=cert.issued_at,
                incubation_eligible=eligible,
                compliance_disclaimer=cert.course.compliance_disclaimer,
            )
        )
    return items


@router.patch("/funder-checklist")
async def update_funder_checklist(
    payload: FunderChecklistUpdateRequest,
    current_user: CurrentUser,
    db: DbSession,
) -> dict[str, object]:
    profile = (
        await db.execute(
            select(LearnerProfile).where(LearnerProfile.user_id == current_user.id)
        )
    ).scalar_one_or_none()
    if profile is None:
        profile = LearnerProfile(
            user_id=current_user.id,
            funder_checklist=payload.funder_checklist,
        )
        db.add(profile)
    else:
        profile.funder_checklist = payload.funder_checklist
        profile.updated_at = datetime.now(UTC)

    await db.commit()
    return {"updated": True, "funder_checklist": profile.funder_checklist}

