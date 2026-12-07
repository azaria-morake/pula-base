from datetime import UTC, datetime
from decimal import Decimal
from typing import Any
import uuid

from fastapi import APIRouter, File, Form, HTTPException, Query, UploadFile, status
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.api.deps import CurrentUser, DbSession
from app.models.assessment import Enrolment, PracticalSubmission
from app.models.course import Course
from app.models.credential import Certificate, IncubationApplication
from app.models.enums import EnrolmentStatus, IncubationStatus, SubmissionStatus
from app.models.user import LearnerProfile
from app.schemas.auth import compute_initials
from app.schemas.dashboard import (
    CourseProgressCard,
    DashboardKPISummary,
    EligibilityBaseCard,
    FrontendAssignmentItem,
    FrontendFunderItem,
    FunderChecklistUpdateRequest,
    FunderMilestoneItem,
    LearnerDashboardResponse,
    LearnerEligibilityResponse,
    LearnerIdentitySummary,
    LearnerProofUploadResponse,
    PortfolioCertificateItem,
    SidebarActiveCourseItem,
)
from app.services.qr_service import build_verification_url
from app.services.storage_service import StorageValidationError, store_uploaded_bytes

router = APIRouter(prefix="/learner", tags=["Learner Dashboard"])

ASSIGNMENT_CODE_TO_SLUG: dict[str, str] = {
    "a-1042": "spinach-production",
    "a-1038": "compost-production-organic-fertilisation",
    "a-1021": "understanding-land-ownership-tenure",
    "a-1015": "intro-to-agriculture",
    "a-1050": "agricultural-business-planning",
    "a-1060": "intro-to-soil-science",
}

SLUG_TO_ASSIGNMENT_META: dict[str, tuple[str, str, str]] = {
    "spinach-production": (
        "A-1042",
        "Harvest quality check",
        "Upload a clear photo or clip of your outer-leaf spinach harvest leaving the central crown intact.",
    ),
    "compost-production-organic-fertilisation": (
        "A-1038",
        "Prepare your compost bay",
        "Show your 1m x 1m aerobic compost heap layering greens, dry browns, and moisture squeeze check.",
    ),
    "understanding-land-ownership-tenure": (
        "A-1021",
        "Land-use agreement verification",
        "Submit your signed plot permission-to-occupy or community water-sharing memorandum.",
    ),
    "intro-to-agriculture": (
        "A-1015",
        "Plot sunlight & rotation sketch",
        "Upload your north-oriented site sketch and 3-season brassica-legume crop rotation plan.",
    ),
    "agricultural-business-planning": (
        "A-1050",
        "12-week unit cost & harvest calendar",
        "Submit your per-bunch gross margin breakdown and staggered nursery schedule.",
    ),
    "intro-to-soil-science": (
        "A-1060",
        "Settled jar soil texture test",
        "Upload a clear 24-hour jar sedimentation photo showing sand, silt, and clay fractions.",
    ),
}

COURSE_SLUG_ALIASES: dict[str, str] = {
    "compost-production": "compost-production-organic-fertilisation",
    "land-ownership-tenure": "understanding-land-ownership-tenure",
    "introduction-to-agriculture": "intro-to-agriculture",
}


def _merit_band(score: float) -> str:
    if score >= 80.0:
        return "High / Green"
    if score >= 70.0:
        return "Pass / Amber"
    return "Developing"


def _format_target_hub(hub_zone: str, app: IncubationApplication | None) -> str:
    base_name = (
        app.hub_zone
        if app
        else (hub_zone if hub_zone.lower().endswith("base") else f"{hub_zone} Base")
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


def _format_relative_due(dt: datetime | None, prefix: str) -> str:
    if dt is None:
        return prefix
    aware = dt if dt.tzinfo is not None else dt.replace(tzinfo=UTC)
    delta = datetime.now(UTC) - aware
    if delta.days <= 0:
        hours = max(1, int(delta.total_seconds() // 3600))
        return f"{prefix} {hours}h ago" if hours < 12 else f"{prefix} today"
    if delta.days == 1:
        return f"{prefix} yesterday"
    return f"{prefix} {aware.strftime('%d %b')}"


async def _get_or_create_profile(
    db: DbSession, user_id: uuid.UUID
) -> LearnerProfile:
    profile = (
        await db.execute(
            select(LearnerProfile).where(LearnerProfile.user_id == user_id)
        )
    ).scalar_one_or_none()
    if profile is None:
        profile = LearnerProfile(
            user_id=user_id,
            learner_status_badge="Freemium Learner",
            hub_zone="Thembisa",
            rolling_merit_score=Decimal("0.00"),
            incubation_eligible=False,
            funder_checklist={},
        )
        db.add(profile)
        await db.commit()
        await db.refresh(profile)
    return profile


@router.get("/dashboard", response_model=LearnerDashboardResponse)
async def get_learner_dashboard(
    current_user: CurrentUser,
    db: DbSession,
    q: str | None = Query(
        default=None, description="Optional search filter on enrolled courses"
    ),
) -> LearnerDashboardResponse:
    profile = await _get_or_create_profile(db, current_user.id)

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
                footer_status_text=_footer_status_text(
                    enr.status, enr.progress_percent
                ),
                certificate_hash=cert_by_course.get(course.id),
                updated_at=enr.updated_at,
            )
        )

    status_priority = {
        EnrolmentStatus.PENDING_REVIEW: 0,
        EnrolmentStatus.IN_PROGRESS: 1,
        EnrolmentStatus.VERIFIED: 2,
    }

    def _aware_ts(dt: datetime) -> float:
        return (dt if dt.tzinfo is not None else dt.replace(tzinfo=UTC)).timestamp()

    cards.sort(
        key=lambda c: (
            1 if c.progress_percent == 0 else 0,
            status_priority.get(c.status, 3),
            -_aware_ts(c.updated_at),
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


@router.get("/assignments", response_model=list[FrontendAssignmentItem])
async def get_learner_assignments(
    current_user: CurrentUser,
    db: DbSession,
) -> list[FrontendAssignmentItem]:
    """Return practical field assignments mapped to the Learner UI contract."""
    enrolments = (
        await db.execute(
            select(Enrolment)
            .options(selectinload(Enrolment.course))
            .where(Enrolment.learner_id == current_user.id)
            .order_by(Enrolment.updated_at.desc())
        )
    ).scalars().all()

    submissions = (
        await db.execute(
            select(PracticalSubmission)
            .options(
                selectinload(PracticalSubmission.course),
                selectinload(PracticalSubmission.review),
            )
            .where(PracticalSubmission.learner_id == current_user.id)
            .order_by(PracticalSubmission.submitted_at.desc())
        )
    ).scalars().all()

    latest_sub_by_course: dict[uuid.UUID, PracticalSubmission] = {}
    for sub in submissions:
        if sub.course_id not in latest_sub_by_course:
            latest_sub_by_course[sub.course_id] = sub

    items: list[FrontendAssignmentItem] = []
    seen_courses: set[uuid.UUID] = set()

    for enr in enrolments:
        course = enr.course
        seen_courses.add(course.id)
        code, lesson_label, default_desc = SLUG_TO_ASSIGNMENT_META.get(
            course.slug,
            (
                f"A-{str(course.id)[:4].upper()}",
                "Practical field verification",
                f"Upload clear photo or video evidence for {course.title}.",
            ),
        )
        latest_sub = latest_sub_by_course.get(course.id)

        if latest_sub and latest_sub.status == SubmissionStatus.VERIFIED:
            ui_status = "Approved"
            due_text = _format_relative_due(
                latest_sub.review.verified_at if latest_sub.review else latest_sub.submitted_at,
                "Approved",
            )
            desc = (
                latest_sub.review.feedback_notes
                if latest_sub.review and latest_sub.review.feedback_notes
                else "Evidence accepted by your facilitator."
            )
            feedback = latest_sub.review.feedback_notes if latest_sub.review else None
            media = list(latest_sub.media_urls or [])
        elif latest_sub and latest_sub.status == SubmissionStatus.PENDING_REVIEW:
            ui_status = "Under review"
            due_text = _format_relative_due(latest_sub.submitted_at, "Submitted")
            desc = latest_sub.learner_notes or default_desc
            feedback = None
            media = list(latest_sub.media_urls or [])
        elif latest_sub and latest_sub.status == SubmissionStatus.RESUBMIT_REQUESTED:
            ui_status = "Needs proof"
            due_text = "Revision requested"
            desc = (
                latest_sub.review.feedback_notes
                if latest_sub.review and latest_sub.review.feedback_notes
                else default_desc
            )
            feedback = latest_sub.review.feedback_notes if latest_sub.review else None
            media = list(latest_sub.media_urls or [])
        else:
            if enr.progress_percent == 0 and len(enrolments) > 3:
                continue
            ui_status = "Needs proof"
            due_text = "Due in 3 days" if enr.progress_percent > 0 else "Flexible schedule"
            desc = default_desc
            feedback = None
            media = []

        items.append(
            FrontendAssignmentItem(
                id=code,
                course=course.title,
                course_slug=course.slug,
                lesson=lesson_label,
                status=ui_status,  # type: ignore[arg-type]
                due=due_text,
                description=desc,
                feedback_notes=feedback,
                media_urls=media,
            )
        )

    status_rank = {"Under review": 0, "Needs proof": 1, "Approved": 2}
    items.sort(key=lambda x: status_rank.get(x.status, 3))
    return items


@router.post(
    "/proof",
    response_model=LearnerProofUploadResponse,
    status_code=status.HTTP_201_CREATED,
)
async def upload_learner_proof_multipart(
    current_user: CurrentUser,
    db: DbSession,
    file: UploadFile = File(...),
    assignment_id: str = Form(default="A-1042"),
    note: str = Form(default=""),
    course_slug: str | None = Form(default=None),
) -> LearnerProofUploadResponse:
    """Accept multipart field proof upload from the Learner ProofUpload modal."""
    raw_bytes = await file.read()
    content_type = (file.content_type or "image/webp").strip().lower()
    filename = file.filename or "field-proof.webp"

    target_slug = (course_slug or "").strip().lower()
    if not target_slug:
        cleaned_id = assignment_id.strip().lower()
        if cleaned_id in ASSIGNMENT_CODE_TO_SLUG:
            target_slug = ASSIGNMENT_CODE_TO_SLUG[cleaned_id]
        elif cleaned_id in COURSE_SLUG_ALIASES:
            target_slug = COURSE_SLUG_ALIASES[cleaned_id]
        else:
            target_slug = cleaned_id

    target_slug = COURSE_SLUG_ALIASES.get(target_slug, target_slug)
    course = (
        await db.execute(select(Course).where(Course.slug == target_slug))
    ).scalar_one_or_none()
    if course is None:
        course = (
            await db.execute(
                select(Course).where(Course.slug == "spinach-production")
            )
        ).scalar_one_or_none()
    if course is None:
        course = (await db.execute(select(Course))).scalars().first()
    if course is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No courses available to attach proof submission.",
        )

    try:
        _asset_key, public_url = store_uploaded_bytes(
            learner_id=current_user.id,
            filename=filename,
            content_type=content_type,
            data=raw_bytes,
            course_slug=course.slug,
        )
    except StorageValidationError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    now = datetime.now(UTC)
    enrolment = (
        await db.execute(
            select(Enrolment).where(
                Enrolment.learner_id == current_user.id,
                Enrolment.course_id == course.id,
            )
        )
    ).scalar_one_or_none()

    if enrolment is None:
        enrolment = Enrolment(
            learner_id=current_user.id,
            course_id=course.id,
            progress_percent=60,
            current_step_label="Submitted Field Proof · Reviewing harvest evidence",
            status=EnrolmentStatus.PENDING_REVIEW,
            updated_at=now,
        )
        db.add(enrolment)
    elif enrolment.status != EnrolmentStatus.VERIFIED:
        enrolment.status = EnrolmentStatus.PENDING_REVIEW
        enrolment.progress_percent = max(enrolment.progress_percent, 60)
        enrolment.current_step_label = (
            "Submitted Field Proof · Pending Facilitator Review"
        )
        enrolment.updated_at = now

    submission = PracticalSubmission(
        learner_id=current_user.id,
        course_id=course.id,
        media_urls=[public_url],
        learner_notes=note.strip() or f"Field evidence uploaded ({filename}).",
        status=SubmissionStatus.PENDING_REVIEW,
        submitted_at=now,
    )
    db.add(submission)
    await db.commit()
    await db.refresh(submission)

    return LearnerProofUploadResponse(
        uploaded=True,
        submission_id=submission.id,
        course_slug=course.slug,
        course_title=course.title,
        status=submission.status.value,
        public_url=public_url,
    )


def _checklist_dict_to_funders(raw_checklist: dict[str, Any]) -> list[FrontendFunderItem]:
    descriptions = {
        "OneSEDFA": "Small enterprise development readiness",
        "NYDA": "Youth business support",
        "GEP": "Gauteng enterprise support",
        "COA": "Certificate of Acceptability",
        "Municipal_COA": "Certificate of Acceptability",
    }
    display_names = {
        "Municipal_COA": "COA",
    }

    if not raw_checklist:
        return [
            FrontendFunderItem(
                name="OneSEDFA",
                description="Small enterprise development readiness",
                progress=50,
                items=[
                    FunderMilestoneItem(label="South African ID or permit", complete=True),
                    FunderMilestoneItem(label="Business plan", complete=True),
                    FunderMilestoneItem(label="Proof of address", complete=False),
                    FunderMilestoneItem(label="Recent bank confirmation", complete=False),
                ],
            )
        ]

    funders_out: list[FrontendFunderItem] = []
    for key, val in raw_checklist.items():
        if not isinstance(val, dict):
            continue
        milestones = val.get("milestones", [])
        items = [
            FunderMilestoneItem(
                label=str(m.get("label", "")),
                complete=bool(m.get("completed", m.get("complete", False))),
            )
            for m in milestones
            if isinstance(m, dict) and m.get("label")
        ]
        total = len(items)
        done = sum(1 for it in items if it.complete)
        progress = round((done / total) * 100) if total > 0 else 0
        name = display_names.get(key, key)
        desc = str(val.get("program_name") or descriptions.get(key, "Enterprise funding readiness"))
        funders_out.append(
            FrontendFunderItem(
                name=name,
                description=desc,
                progress=progress,
                items=items,
            )
        )
    return funders_out


@router.get("/funder-readiness", response_model=list[FrontendFunderItem])
async def get_funder_readiness(
    current_user: CurrentUser,
    db: DbSession,
) -> list[FrontendFunderItem]:
    profile = await _get_or_create_profile(db, current_user.id)
    return _checklist_dict_to_funders(profile.funder_checklist or {})


@router.put("/funder-readiness", response_model=list[FrontendFunderItem])
async def save_funder_readiness(
    funders: list[FrontendFunderItem],
    current_user: CurrentUser,
    db: DbSession,
) -> list[FrontendFunderItem]:
    profile = await _get_or_create_profile(db, current_user.id)
    updated_dict: dict[str, Any] = {}
    for funder in funders:
        total = len(funder.items)
        done = sum(1 for it in funder.items if it.complete)
        key = "Municipal_COA" if funder.name == "COA" else funder.name
        updated_dict[key] = {
            "program_name": funder.description,
            "ready": total > 0 and done == total,
            "milestones": [
                {
                    "code": f"item_{idx + 1}",
                    "label": it.label,
                    "completed": it.complete,
                }
                for idx, it in enumerate(funder.items)
            ],
        }

    profile.funder_checklist = updated_dict
    profile.updated_at = datetime.now(UTC)
    await db.commit()
    return _checklist_dict_to_funders(profile.funder_checklist)


@router.get("/eligibility", response_model=LearnerEligibilityResponse)
async def get_learner_eligibility(
    current_user: CurrentUser,
    db: DbSession,
) -> LearnerEligibilityResponse:
    profile = await _get_or_create_profile(db, current_user.id)
    enrolments = (
        await db.execute(
            select(Enrolment).where(Enrolment.learner_id == current_user.id)
        )
    ).scalars().all()
    inc_app = (
        await db.execute(
            select(IncubationApplication).where(
                IncubationApplication.learner_id == current_user.id
            )
        )
    ).scalar_one_or_none()

    merit_score = float(profile.rolling_merit_score)
    skills_in_progress = sum(
        1
        for e in enrolments
        if e.status in (EnrolmentStatus.IN_PROGRESS, EnrolmentStatus.PENDING_REVIEW)
        and e.progress_percent > 0
    )
    zone_name = profile.hub_zone or "Thembisa"
    base_title = zone_name if zone_name.lower().endswith("base") else f"{zone_name} Base"

    if profile.incubation_eligible:
        readiness_text = f"Eligible · {round(merit_score)} merit points"
        tag_text = (
            "Stall assigned"
            if inc_app and inc_app.status == IncubationStatus.STALL_ASSIGNED
            else "Waitlist open"
        )
    else:
        readiness_text = f"Building · {round(merit_score)}/80 merit target"
        tag_text = "80% merit required"

    return LearnerEligibilityResponse(
        learner_status_badge=profile.learner_status_badge,
        rolling_merit_score=merit_score,
        merit_band=_merit_band(merit_score),
        incubation_eligible=profile.incubation_eligible,
        skills_in_progress=skills_in_progress,
        hub_zone=zone_name,
        bases=[
            EligibilityBaseCard(
                name=base_title,
                status_tag=tag_text,
                featured=True,
                description="Hands-on support for local growers, from subsidized retail stalls to neighborhood delivery dispatch.",
                next_intake="February 2027",
                readiness_summary=readiness_text,
            ),
            EligibilityBaseCard(
                name="Johannesburg East",
                status_tag="Coming soon",
                featured=False,
                description="New growing and township retail hub location planned for your region.",
                current_status="Planning stage",
            ),
        ],
    )


@router.get("/portfolio", response_model=list[PortfolioCertificateItem])
async def get_learner_portfolio(
    current_user: CurrentUser,
    db: DbSession,
) -> list[PortfolioCertificateItem]:
    profile = await _get_or_create_profile(db, current_user.id)
    eligible = bool(profile.incubation_eligible)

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
    profile = await _get_or_create_profile(db, current_user.id)
    profile.funder_checklist = payload.funder_checklist
    profile.updated_at = datetime.now(UTC)
    await db.commit()
    return {"updated": True, "funder_checklist": profile.funder_checklist}
