from datetime import UTC, datetime

from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.api.deps import CurrentUser, DbSession
from app.models.assessment import Enrolment, PracticalSubmission
from app.models.course import Course
from app.models.enums import EnrolmentStatus, SubmissionStatus
from app.schemas.submission import SubmissionCreateRequest, SubmissionRead

router = APIRouter(prefix="/submissions", tags=["Practical Submissions"])


@router.post(
    "",
    response_model=SubmissionRead,
    status_code=status.HTTP_201_CREATED,
)
async def create_practical_submission(
    payload: SubmissionCreateRequest,
    current_user: CurrentUser,
    db: DbSession,
) -> SubmissionRead:
    if payload.course_id is not None:
        course = (
            await db.execute(select(Course).where(Course.id == payload.course_id))
        ).scalar_one_or_none()
    else:
        slug = (payload.course_slug or "").strip().lower()
        course = (
            await db.execute(select(Course).where(Course.slug == slug))
        ).scalar_one_or_none()

    if course is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Target course for practical submission not found.",
        )

    enrolment = (
        await db.execute(
            select(Enrolment).where(
                Enrolment.learner_id == current_user.id,
                Enrolment.course_id == course.id,
            )
        )
    ).scalar_one_or_none()

    now = datetime.now(UTC)
    if enrolment is None:
        enrolment = Enrolment(
            learner_id=current_user.id,
            course_id=course.id,
            progress_percent=80,
            current_step_label="Submitted Field Proof • Pending Facilitator Review",
            status=EnrolmentStatus.PENDING_REVIEW,
            updated_at=now,
        )
        db.add(enrolment)
    else:
        if enrolment.status != EnrolmentStatus.VERIFIED:
            enrolment.status = EnrolmentStatus.PENDING_REVIEW
            enrolment.progress_percent = max(enrolment.progress_percent, 80)
            enrolment.current_step_label = (
                "Submitted Field Proof • Pending Facilitator Review"
            )
            enrolment.updated_at = now

    submission = PracticalSubmission(
        learner_id=current_user.id,
        course_id=course.id,
        media_urls=payload.media_urls,
        learner_notes=payload.learner_notes.strip(),
        status=SubmissionStatus.PENDING_REVIEW,
        submitted_at=now,
    )
    db.add(submission)
    await db.commit()
    await db.refresh(submission)

    return SubmissionRead(
        id=submission.id,
        learner_id=submission.learner_id,
        course_id=course.id,
        course_slug=course.slug,
        course_title=course.title,
        media_urls=list(submission.media_urls or []),
        learner_notes=submission.learner_notes,
        status=submission.status,
        submitted_at=submission.submitted_at,
    )


@router.get("/me", response_model=list[SubmissionRead])
async def list_my_submissions(
    current_user: CurrentUser,
    db: DbSession,
) -> list[SubmissionRead]:
    rows = (
        await db.execute(
            select(PracticalSubmission)
            .options(
                selectinload(PracticalSubmission.course),
                selectinload(PracticalSubmission.review),
                selectinload(PracticalSubmission.certificate),
            )
            .where(PracticalSubmission.learner_id == current_user.id)
            .order_by(PracticalSubmission.submitted_at.desc())
        )
    ).scalars().all()

    return [
        SubmissionRead(
            id=sub.id,
            learner_id=sub.learner_id,
            course_id=sub.course_id,
            course_slug=sub.course.slug,
            course_title=sub.course.title,
            media_urls=list(sub.media_urls or []),
            learner_notes=sub.learner_notes,
            status=sub.status,
            submitted_at=sub.submitted_at,
            total_score=sub.review.total_score if sub.review else None,
            passed=sub.review.passed if sub.review else None,
            feedback_notes=sub.review.feedback_notes if sub.review else None,
            certificate_hash=(
                sub.certificate.verification_hash if sub.certificate else None
            ),
        )
        for sub in rows
    ]

