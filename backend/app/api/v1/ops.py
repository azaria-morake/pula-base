from datetime import UTC, datetime

from fastapi import APIRouter, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.orm import selectinload

from app.api.deps import DbSession, FacilitatorOrAdminUser
from app.models.assessment import AssessmentReview, Enrolment, PracticalSubmission
from app.models.course import Course
from app.models.credential import Certificate, IncubationApplication
from app.models.enums import EnrolmentStatus, SubmissionStatus
from app.models.user import LearnerProfile, User
from app.schemas.course import RubricCriterionRead
from app.schemas.ops import (
    HubRosterItem,
    IssuedCertificateSummary,
    MeritSummaryRead,
    OpsCourseSummary,
    OpsLearnerSummary,
    OpsQueueItem,
    OpsReviewRequest,
    OpsReviewResponse,
)
from app.services.merit_service import evaluate_and_update_merit
from app.services.qr_service import (
    build_verification_url,
    issue_certificate_for_submission,
)

router = APIRouter(prefix="/ops", tags=["Facilitator & Hub Operations"])


@router.get("/queue", response_model=list[OpsQueueItem])
async def get_pending_review_queue(
    _facilitator: FacilitatorOrAdminUser,
    db: DbSession,
) -> list[OpsQueueItem]:
    submissions = (
        await db.execute(
            select(PracticalSubmission)
            .options(
                selectinload(PracticalSubmission.learner).selectinload(
                    User.learner_profile
                ),
                selectinload(PracticalSubmission.course).selectinload(
                    Course.rubric_criteria
                ),
            )
            .where(PracticalSubmission.status == SubmissionStatus.PENDING_REVIEW)
            .order_by(PracticalSubmission.submitted_at.asc())
        )
    ).scalars().all()

    items: list[OpsQueueItem] = []
    for sub in submissions:
        profile = sub.learner.learner_profile
        items.append(
            OpsQueueItem(
                submission_id=sub.id,
                status=sub.status,
                submitted_at=sub.submitted_at,
                media_urls=list(sub.media_urls or []),
                learner_notes=sub.learner_notes,
                learner=OpsLearnerSummary(
                    id=sub.learner.id,
                    full_name=sub.learner.full_name,
                    email=sub.learner.email,
                    hub_zone=profile.hub_zone if profile else "Thembisa",
                    rolling_merit_score=(
                        float(profile.rolling_merit_score) if profile else 0.0
                    ),
                ),
                course=OpsCourseSummary(
                    id=sub.course.id,
                    slug=sub.course.slug,
                    title=sub.course.title,
                    tier=sub.course.tier,
                    pass_threshold=sub.course.pass_threshold,
                    base_threshold=sub.course.base_threshold,
                ),
                rubric_criteria=[
                    RubricCriterionRead.model_validate(rc)
                    for rc in sub.course.rubric_criteria
                ],
            )
        )
    return items


@router.post("/review", response_model=OpsReviewResponse)
async def submit_facilitator_review(
    payload: OpsReviewRequest,
    facilitator: FacilitatorOrAdminUser,
    db: DbSession,
) -> OpsReviewResponse:
    submission = (
        await db.execute(
            select(PracticalSubmission)
            .options(
                selectinload(PracticalSubmission.course).selectinload(
                    Course.rubric_criteria
                ),
                selectinload(PracticalSubmission.review),
            )
            .where(PracticalSubmission.id == payload.submission_id)
        )
    ).scalar_one_or_none()
    if submission is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Practical submission not found.",
        )

    course = submission.course
    rubric_map = {rc.criterion_code: rc for rc in course.rubric_criteria}

    if rubric_map:
        for code, pts in payload.criteria_scores.items():
            if code not in rubric_map:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Unknown rubric criterion_code '{code}' for course '{course.slug}'.",
                )
            max_pts = rubric_map[code].max_points
            if pts < 0 or pts > max_pts:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=(
                        f"Score {pts} for '{code}' must be between 0 and {max_pts}."
                    ),
                )
    else:
        for code, pts in payload.criteria_scores.items():
            if pts < 0 or pts > 100:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Score for '{code}' must be between 0 and 100.",
                )

    total_score = sum(payload.criteria_scores.values())
    if total_score < 0 or total_score > 100:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Total rubric score ({total_score}) must be within 0..100.",
        )

    passed = total_score >= course.pass_threshold
    now = datetime.now(UTC)

    if submission.review is not None:
        review = submission.review
        review.facilitator_id = facilitator.id
        review.criteria_scores = payload.criteria_scores
        review.total_score = total_score
        review.passed = passed
        review.feedback_notes = payload.feedback_notes.strip()
        review.verified_at = now
    else:
        review = AssessmentReview(
            submission_id=submission.id,
            facilitator_id=facilitator.id,
            criteria_scores=payload.criteria_scores,
            total_score=total_score,
            passed=passed,
            feedback_notes=payload.feedback_notes.strip(),
            verified_at=now,
        )
        db.add(review)
        await db.flush()

    enrolment = (
        await db.execute(
            select(Enrolment).where(
                Enrolment.learner_id == submission.learner_id,
                Enrolment.course_id == course.id,
            )
        )
    ).scalar_one_or_none()

    cert_summary: IssuedCertificateSummary | None = None
    merit_summary: MeritSummaryRead | None = None

    if passed:
        submission.status = SubmissionStatus.VERIFIED
        if enrolment is None:
            enrolment = Enrolment(
                learner_id=submission.learner_id,
                course_id=course.id,
                progress_percent=100,
                current_step_label="Completed • QR Certificate Issued",
                status=EnrolmentStatus.VERIFIED,
                updated_at=now,
            )
            db.add(enrolment)
        else:
            enrolment.status = EnrolmentStatus.VERIFIED
            enrolment.progress_percent = 100
            enrolment.current_step_label = "Completed • QR Certificate Issued"
            enrolment.updated_at = now

        cert = await issue_certificate_for_submission(
            db=db,
            learner_id=submission.learner_id,
            course_id=course.id,
            submission_id=submission.id,
        )
        cert_summary = IssuedCertificateSummary(
            certificate_id=cert.id,
            verification_hash=cert.verification_hash,
            verification_url=build_verification_url(cert.verification_hash),
            issued_at=cert.issued_at,
        )

        merit_res = await evaluate_and_update_merit(
            db=db,
            learner_id=submission.learner_id,
        )
        merit_summary = MeritSummaryRead(
            rolling_merit_score=float(merit_res.rolling_merit_score),
            verified_courses_count=merit_res.verified_courses_count,
            verified_basic_courses_count=merit_res.verified_basic_courses_count,
            incubation_eligible=merit_res.incubation_eligible,
            incubation_status=merit_res.incubation_status,
            hub_zone=merit_res.hub_zone,
        )
    else:
        submission.status = SubmissionStatus.RESUBMIT_REQUESTED
        if enrolment is not None and enrolment.status != EnrolmentStatus.VERIFIED:
            enrolment.status = EnrolmentStatus.IN_PROGRESS
            enrolment.current_step_label = (
                "Revision Requested • Review Facilitator Notes"
            )
            enrolment.updated_at = now

    await db.commit()
    await db.refresh(review)

    return OpsReviewResponse(
        review_id=review.id,
        submission_id=submission.id,
        submission_status=submission.status,
        total_score=review.total_score,
        passed=review.passed,
        feedback_notes=review.feedback_notes,
        verified_at=review.verified_at,
        certificate=cert_summary,
        merit_summary=merit_summary,
    )


@router.get("/hub-roster", response_model=list[HubRosterItem])
async def get_hub_roster(
    _facilitator: FacilitatorOrAdminUser,
    db: DbSession,
    hub_zone: str | None = Query(default=None, description="Filter by hub zone, e.g. Thembisa"),
) -> list[HubRosterItem]:
    stmt = select(IncubationApplication).options(
        selectinload(IncubationApplication.learner).selectinload(User.learner_profile)
    )
    if hub_zone and hub_zone.strip():
        pattern = f"%{hub_zone.strip().lower()}%"
        stmt = stmt.where(func.lower(IncubationApplication.hub_zone).like(pattern))

    apps = (await db.execute(stmt)).scalars().all()

    cert_counts_rows = (
        await db.execute(
            select(Certificate.learner_id, func.count(Certificate.id)).group_by(
                Certificate.learner_id
            )
        )
    ).all()
    cert_counts = {learner_id: int(cnt) for learner_id, cnt in cert_counts_rows}

    roster: list[HubRosterItem] = []
    for app in apps:
        learner = app.learner
        profile = learner.learner_profile
        merit = float(profile.rolling_merit_score) if profile else 0.0
        roster.append(
            HubRosterItem(
                application_id=app.id,
                learner_id=learner.id,
                full_name=learner.full_name,
                email=learner.email,
                phone=learner.phone,
                hub_zone=app.hub_zone,
                status=app.status,
                rolling_merit_score=merit,
                verified_certificates_count=cert_counts.get(learner.id, 0),
                qualified_at=app.qualified_at,
            )
        )

    roster.sort(key=lambda item: (-item.rolling_merit_score, item.qualified_at))
    return roster

