import uuid

from fastapi import APIRouter, HTTPException, Query, Response, status
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.api.deps import CurrentUser, DbSession, OptionalUser
from app.models.assessment import Enrolment
from app.models.course import Course
from app.models.enums import CourseTier, EnrolmentStatus
from app.schemas.course import (
    CourseDetailRead,
    CourseSummaryRead,
    EnrolResponse,
    LearnerEnrolmentBrief,
    LessonRead,
    RubricCriterionRead,
)

router = APIRouter(prefix="/courses", tags=["Courses & Curriculum"])

SLUG_ALIASES: dict[str, str] = {
    "compost-production": "compost-production-organic-fertilisation",
    "land-ownership-tenure": "understanding-land-ownership-tenure",
    "introduction-to-agriculture": "intro-to-agriculture",
}


def _resolve_slug(slug: str) -> str:
    cleaned = slug.strip().lower()
    return SLUG_ALIASES.get(cleaned, cleaned)



def _build_enrolment_brief(enr: Enrolment | None) -> LearnerEnrolmentBrief | None:
    if enr is None:
        return None
    return LearnerEnrolmentBrief(
        id=enr.id,
        progress_percent=enr.progress_percent,
        current_step_label=enr.current_step_label,
        status=enr.status,
        updated_at=enr.updated_at,
    )


@router.get("", response_model=list[CourseSummaryRead])
async def list_courses(
    db: DbSession,
    optional_user: OptionalUser,
    tier: CourseTier | None = Query(default=None, description="Filter by FREEMIUM, BASIC, or PREMIUM"),
    q: str | None = Query(default=None, description="Search title or skill tags"),
) -> list[CourseSummaryRead]:
    stmt = (
        select(Course)
        .options(
            selectinload(Course.lessons),
            selectinload(Course.rubric_criteria),
        )
        .order_by(Course.created_at.asc())
    )
    if tier is not None:
        stmt = stmt.where(Course.tier == tier)

    courses = (await db.execute(stmt)).scalars().all()

    enrolments_by_course: dict[uuid.UUID, Enrolment] = {}
    if optional_user is not None:
        enr_rows = (
            await db.execute(
                select(Enrolment).where(Enrolment.learner_id == optional_user.id)
            )
        ).scalars().all()
        enrolments_by_course = {e.course_id: e for e in enr_rows}

    query_lower = q.strip().lower() if q and q.strip() else None
    results: list[CourseSummaryRead] = []
    for course in courses:
        if query_lower:
            haystack = (
                f"{course.title} {course.slug} {course.category_label} "
                f"{' '.join(course.tags or [])}"
            ).lower()
            if query_lower not in haystack:
                continue

        results.append(
            CourseSummaryRead(
                id=course.id,
                slug=course.slug,
                title=course.title,
                tier=course.tier,
                category_label=course.category_label,
                badge_label=f"{course.tier.value} • {course.category_label}",
                cover_image_url=course.cover_image_url,
                tags=list(course.tags or []),
                compliance_disclaimer=course.compliance_disclaimer,
                pass_threshold=course.pass_threshold,
                base_threshold=course.base_threshold,
                lesson_count=len(course.lessons),
                rubric_count=len(course.rubric_criteria),
                enrolment=_build_enrolment_brief(enrolments_by_course.get(course.id)),
            )
        )

    return results


@router.get("/{slug}", response_model=CourseDetailRead)
async def get_course_by_slug(
    slug: str,
    db: DbSession,
    optional_user: OptionalUser,
) -> CourseDetailRead:
    course = (
        await db.execute(
            select(Course)
            .options(
                selectinload(Course.lessons),
                selectinload(Course.rubric_criteria),
            )
            .where(Course.slug == _resolve_slug(slug))
        )
    ).scalar_one_or_none()
    if course is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Course '{slug}' not found.",
        )

    enrolment: Enrolment | None = None
    if optional_user is not None:
        enrolment = (
            await db.execute(
                select(Enrolment).where(
                    Enrolment.learner_id == optional_user.id,
                    Enrolment.course_id == course.id,
                )
            )
        ).scalar_one_or_none()

    ordered_lessons = sorted(course.lessons, key=lambda item: item.order_index)
    return CourseDetailRead(
        id=course.id,
        slug=course.slug,
        title=course.title,
        tier=course.tier,
        category_label=course.category_label,
        badge_label=f"{course.tier.value} • {course.category_label}",
        cover_image_url=course.cover_image_url,
        tags=list(course.tags or []),
        compliance_disclaimer=course.compliance_disclaimer,
        pass_threshold=course.pass_threshold,
        base_threshold=course.base_threshold,
        lesson_count=len(ordered_lessons),
        rubric_count=len(course.rubric_criteria),
        enrolment=_build_enrolment_brief(enrolment),
        lessons=[LessonRead.model_validate(les) for les in ordered_lessons],
        rubric_criteria=[
            RubricCriterionRead.model_validate(rc) for rc in course.rubric_criteria
        ],
    )


@router.post(
    "/{slug}/enrol",
    response_model=EnrolResponse,
    status_code=status.HTTP_201_CREATED,
)
async def enrol_in_course(
    slug: str,
    response: Response,
    current_user: CurrentUser,
    db: DbSession,
) -> EnrolResponse:
    course = (
        await db.execute(
            select(Course)
            .options(selectinload(Course.lessons))
            .where(Course.slug == _resolve_slug(slug))
        )
    ).scalar_one_or_none()
    if course is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Course '{slug}' not found.",
        )

    existing = (
        await db.execute(
            select(Enrolment).where(
                Enrolment.learner_id == current_user.id,
                Enrolment.course_id == course.id,
            )
        )
    ).scalar_one_or_none()

    if existing is not None:
        response.status_code = status.HTTP_200_OK
        return EnrolResponse(
            enrolment_id=existing.id,
            course_id=course.id,
            course_slug=course.slug,
            learner_id=current_user.id,
            progress_percent=existing.progress_percent,
            current_step_label=existing.current_step_label,
            status=existing.status,
            updated_at=existing.updated_at,
        )

    ordered_lessons = sorted(course.lessons, key=lambda item: item.order_index)
    if ordered_lessons:
        initial_step = (
            f"Step 1 of {len(ordered_lessons)} • {ordered_lessons[0].title}"
        )
    else:
        initial_step = "Step 1 • Course Overview"

    enrolment = Enrolment(
        learner_id=current_user.id,
        course_id=course.id,
        progress_percent=0,
        current_step_label=initial_step,
        status=EnrolmentStatus.IN_PROGRESS,
    )
    db.add(enrolment)
    await db.commit()
    await db.refresh(enrolment)

    return EnrolResponse(
        enrolment_id=enrolment.id,
        course_id=course.id,
        course_slug=course.slug,
        learner_id=current_user.id,
        progress_percent=enrolment.progress_percent,
        current_step_label=enrolment.current_step_label,
        status=enrolment.status,
        updated_at=enrolment.updated_at,
    )

