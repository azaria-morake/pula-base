import argparse
import asyncio
from datetime import UTC, datetime, timedelta
from decimal import Decimal
import json
from pathlib import Path
import sys
from typing import Any

# Ensure backend root is importable when invoked as `python scripts/seed.py`
BACKEND_ROOT = Path(__file__).resolve().parents[1]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import AsyncSessionLocal, Base, engine
from app.core.security import hash_password
from app.models.assessment import AssessmentReview, Enrolment, PracticalSubmission
from app.models.course import Course, Lesson, RubricCriterion
from app.models.credential import Certificate, IncubationApplication
from app.models.enums import (
    CourseTier,
    EnrolmentStatus,
    IncubationStatus,
    SubmissionStatus,
    UserRole,
)
from app.models.user import LearnerProfile, User

DEMO_PASSWORD = "Password123!"


def _load_json_with_fallback(filename: str, fallback: Any) -> Any:
    candidates = [
        BACKEND_ROOT / "data" / filename,
        BACKEND_ROOT.parent / "data" / filename,
        Path("/data") / filename,
    ]
    for path in candidates:
        if path.is_file():
            content = path.read_text(encoding="utf-8").strip()
            if content:
                return json.loads(content)
    return fallback


FALLBACK_FUNDER_CHECKLIST: dict[str, Any] = {
    "OneSEDFA": {
        "program_name": "OneSEDFA Township & Rural Enterprise Support",
        "ready": True,
        "milestones": [
            {"code": "id_certified", "label": "Certified SA ID Copy", "completed": True},
            {"code": "basic_competency", "label": "Merit Score >= 80%", "completed": True},
        ],
    },
    "NYDA": {
        "program_name": "NYDA Grant Programme",
        "ready": True,
        "milestones": [
            {"code": "qr_portfolio", "label": "Verifiable QR Portfolio", "completed": True}
        ],
    },
    "GEP": {
        "program_name": "Gauteng Enterprise Propeller",
        "ready": False,
        "milestones": [
            {"code": "gauteng_site", "label": "Verified Thembisa Plot", "completed": True},
            {"code": "cipc", "label": "CIPC Registration", "completed": False},
        ],
    },
    "Municipal_COA": {
        "program_name": "Municipal Certificate of Acceptability",
        "ready": False,
        "milestones": [
            {"code": "clean_water_wash", "label": "Potable Rinse Protocol", "completed": True}
        ],
    },
}

FALLBACK_CURRICULUM: list[dict[str, Any]] = [
    {
        "slug": "intro-to-agriculture",
        "title": "Intro to Agriculture",
        "tier": "FREEMIUM",
        "category_label": "Foundational",
        "cover_image_url": None,
        "tags": ["Agro-Ecology", "Food Systems"],
        "pass_threshold": 70,
        "base_threshold": 80,
        "compliance_disclaimer": "Attests to facilitator-verified practical competency; not a nationally accredited NQF qualification.",
        "lessons": [
            {"order_index": 1, "title": "Seasonal Planting Windows", "content_markdown": "Overview", "video_url": None}
        ],
        "rubric_criteria": [
            {"criterion_code": "site_sketch", "label": "Site Sketch", "max_points": 50, "observable_standard": "Clear plot orientation."},
            {"criterion_code": "rotation_plan", "label": "Rotation Plan", "max_points": 50, "observable_standard": "3-season rotation."}
        ],
    },
    {
        "slug": "understanding-land-ownership-tenure",
        "title": "Understanding Land Ownership & Tenure",
        "tier": "FREEMIUM",
        "category_label": "Foundational",
        "cover_image_url": None,
        "tags": ["Land Rights", "Leasing"],
        "pass_threshold": 70,
        "base_threshold": 80,
        "compliance_disclaimer": "Attests to facilitator-verified practical competency; not a nationally accredited NQF qualification.",
        "lessons": [
            {"order_index": 1, "title": "Community Land Access", "content_markdown": "Overview", "video_url": None}
        ],
        "rubric_criteria": [
            {"criterion_code": "tenure_classification", "label": "Tenure Classification", "max_points": 50, "observable_standard": "Identifies land category."},
            {"criterion_code": "use_agreement_check", "label": "Draft Land-Use Agreement", "max_points": 50, "observable_standard": "Complete terms."}
        ],
    },
    {
        "slug": "spinach-production",
        "title": "Spinach Production",
        "tier": "BASIC",
        "category_label": "Practical",
        "cover_image_url": None,
        "tags": ["Site Prep", "Continuous Harvesting"],
        "pass_threshold": 70,
        "base_threshold": 80,
        "compliance_disclaimer": "Attests to facilitator-verified practical competency; not a nationally accredited NQF qualification.",
        "lessons": [
            {"order_index": 1, "title": "Bed Preparation", "content_markdown": "Overview", "video_url": None}
        ],
        "rubric_criteria": [
            {"criterion_code": "soil_prep", "label": "Soil & Bed Preparation", "max_points": 25, "observable_standard": "Clear bed borders."},
            {"criterion_code": "plant_spacing", "label": "Crop Spacing & Stand Density", "max_points": 25, "observable_standard": "Even spacing."},
            {"criterion_code": "crop_health", "label": "Crop Health & Maintenance", "max_points": 25, "observable_standard": "Healthy foliage."},
            {"criterion_code": "harvest_technique", "label": "Proper Harvest Technique", "max_points": 25, "observable_standard": "Outer-leaf harvest."}
        ],
    },
    {
        "slug": "compost-production-organic-fertilisation",
        "title": "Compost Production & Organic Fertilisation",
        "tier": "BASIC",
        "category_label": "Practical",
        "cover_image_url": None,
        "tags": ["Organic Waste", "Soil Health"],
        "pass_threshold": 70,
        "base_threshold": 80,
        "compliance_disclaimer": "Attests to facilitator-verified practical competency; not a nationally accredited NQF qualification.",
        "lessons": [
            {"order_index": 1, "title": "Aerobic Layering", "content_markdown": "Overview", "video_url": None}
        ],
        "rubric_criteria": [
            {"criterion_code": "cn_feedstock", "label": "Feedstock Prep", "max_points": 25, "observable_standard": "Balanced greens/browns."},
            {"criterion_code": "pile_construction", "label": "Pile Construction", "max_points": 25, "observable_standard": "1m3 heap."},
            {"criterion_code": "moisture_temp", "label": "Moisture & Temp", "max_points": 25, "observable_standard": "Damp sponge test."},
            {"criterion_code": "finished_humus", "label": "Finished Humus", "max_points": 25, "observable_standard": "Dark crumbly humus."}
        ],
    },
    {
        "slug": "agricultural-business-planning",
        "title": "Agricultural Business Planning",
        "tier": "PREMIUM",
        "category_label": "Enterprise",
        "cover_image_url": None,
        "tags": ["Unit Economics", "Grant Readiness"],
        "pass_threshold": 70,
        "base_threshold": 80,
        "compliance_disclaimer": "Attests to facilitator-verified practical competency; not a nationally accredited NQF qualification.",
        "lessons": [
            {"order_index": 1, "title": "Enterprise Costing", "content_markdown": "Overview", "video_url": None}
        ],
        "rubric_criteria": [
            {"criterion_code": "unit_cost_sheet", "label": "Unit Cost Sheet", "max_points": 25, "observable_standard": "Complete margin sheet."},
            {"criterion_code": "planting_calendar", "label": "Planting Calendar", "max_points": 25, "observable_standard": "12-week plan."},
            {"criterion_code": "cashflow_projection", "label": "Cashflow Plan", "max_points": 25, "observable_standard": "6-month cashflow."},
            {"criterion_code": "funder_dossier", "label": "Funder Dossier", "max_points": 25, "observable_standard": "Grant alignment."}
        ],
    },
]


async def _upsert_user(
    db: AsyncSession,
    email: str,
    full_name: str,
    role: UserRole,
    phone: str,
) -> User:
    user = (
        await db.execute(select(User).where(User.email == email))
    ).scalar_one_or_none()
    if user is None:
        user = User(
            full_name=full_name,
            email=email,
            phone=phone,
            hashed_password=hash_password(DEMO_PASSWORD),
            role=role,
        )
        db.add(user)
        await db.flush()
    else:
        user.full_name = full_name
        user.phone = phone
        user.role = role
    return user


async def seed_database(
    db: AsyncSession, *, if_empty: bool = False
) -> dict[str, Any]:
    if if_empty:
        existing_courses = (
            await db.execute(select(func.count()).select_from(Course))
        ).scalar_one()
        if existing_courses > 0:
            return {
                "skipped": True,
                "reason": "database_already_seeded",
                "courses_present": existing_courses,
            }

    curriculum_data = _load_json_with_fallback(
        "curriculum.seed.json", FALLBACK_CURRICULUM
    )
    funder_checklist = _load_json_with_fallback(
        "funder_checklist.json", FALLBACK_FUNDER_CHECKLIST
    )

    facilitator = await _upsert_user(
        db=db,
        email="facilitator@pulabase.co.za",
        full_name="Nomsa Dlamini",
        role=UserRole.FACILITATOR,
        phone="+27 82 555 0102",
    )
    await _upsert_user(
        db=db,
        email="admin@pulabase.co.za",
        full_name="Azaria Mokoena",
        role=UserRole.ADMIN,
        phone="+27 82 555 0100",
    )
    thabo = await _upsert_user(
        db=db,
        email="thabo@pulabase.co.za",
        full_name="Thabo Molefe",
        role=UserRole.LEARNER,
        phone="+27 82 555 0199",
    )

    courses_by_slug: dict[str, Course] = {}
    for item in curriculum_data:
        slug = item["slug"]
        course = (
            await db.execute(select(Course).where(Course.slug == slug))
        ).scalar_one_or_none()
        if course is None:
            course = Course(
                slug=slug,
                title=item["title"],
                tier=CourseTier(item["tier"]),
                category_label=item.get("category_label", "Practical"),
                cover_image_url=item.get("cover_image_url"),
                tags=item.get("tags", []),
                compliance_disclaimer=item["compliance_disclaimer"],
                pass_threshold=item.get("pass_threshold", 70),
                base_threshold=item.get("base_threshold", 80),
            )
            db.add(course)
            await db.flush()
        else:
            course.title = item["title"]
            course.tier = CourseTier(item["tier"])
            course.category_label = item.get("category_label", "Practical")
            course.cover_image_url = item.get("cover_image_url")
            course.tags = item.get("tags", [])
            course.compliance_disclaimer = item["compliance_disclaimer"]
            course.pass_threshold = item.get("pass_threshold", 70)
            course.base_threshold = item.get("base_threshold", 80)

        await db.execute(delete(Lesson).where(Lesson.course_id == course.id))
        for les in item.get("lessons", []):
            db.add(
                Lesson(
                    course_id=course.id,
                    order_index=les["order_index"],
                    title=les["title"],
                    content_markdown=les["content_markdown"],
                    video_url=les.get("video_url"),
                )
            )

        await db.execute(
            delete(RubricCriterion).where(RubricCriterion.course_id == course.id)
        )
        for rc in item.get("rubric_criteria", []):
            db.add(
                RubricCriterion(
                    course_id=course.id,
                    criterion_code=rc["criterion_code"],
                    label=rc["label"],
                    max_points=rc["max_points"],
                    observable_standard=rc["observable_standard"],
                )
            )

        courses_by_slug[slug] = course

    await db.flush()

    # Idempotently reset Thabo's demo records so seed.py can be re-run cleanly anytime
    await db.execute(
        delete(Certificate).where(Certificate.learner_id == thabo.id)
    )
    await db.execute(
        delete(PracticalSubmission).where(PracticalSubmission.learner_id == thabo.id)
    )
    await db.execute(
        delete(Enrolment).where(Enrolment.learner_id == thabo.id)
    )
    await db.flush()

    now = datetime.now(UTC)

    # 1) Intro to Agriculture — 100% VERIFIED (score 80)
    intro_course = courses_by_slug["intro-to-agriculture"]
    db.add(
        Enrolment(
            learner_id=thabo.id,
            course_id=intro_course.id,
            progress_percent=100,
            current_step_label="Completed • QR Certificate Issued",
            status=EnrolmentStatus.VERIFIED,
            created_at=now - timedelta(days=14),
            updated_at=now - timedelta(days=7),
        )
    )
    intro_sub = PracticalSubmission(
        learner_id=thabo.id,
        course_id=intro_course.id,
        media_urls=["https://images.unsplash.com/photo-1500937386664-56d1dfef3854?w=800"],
        learner_notes="North-facing backyard plot layout in Thembisa Ext 11 with 3-bed rotation plan.",
        status=SubmissionStatus.VERIFIED,
        submitted_at=now - timedelta(days=8),
    )
    db.add(intro_sub)
    await db.flush()
    db.add(
        AssessmentReview(
            submission_id=intro_sub.id,
            facilitator_id=facilitator.id,
            criteria_scores={"site_sketch": 40, "rotation_plan": 40},
            total_score=80,
            passed=True,
            feedback_notes="Clear sunlight mapping and solid brassica-legume rotation.",
            verified_at=now - timedelta(days=7),
        )
    )
    db.add(
        Certificate(
            learner_id=thabo.id,
            course_id=intro_course.id,
            submission_id=intro_sub.id,
            verification_hash="PB-2026-4K7M2",
            issued_at=now - timedelta(days=7),
        )
    )

    # 2) Spinach Production — 60% PENDING_REVIEW (Edited 2h ago)
    spinach_course = courses_by_slug["spinach-production"]
    db.add(
        Enrolment(
            learner_id=thabo.id,
            course_id=spinach_course.id,
            progress_percent=60,
            current_step_label="Step 3 of 5 • Reviewing Harvest Evidence",
            status=EnrolmentStatus.PENDING_REVIEW,
            created_at=now - timedelta(days=10),
            updated_at=now - timedelta(hours=2),
        )
    )
    db.add(
        PracticalSubmission(
            learner_id=thabo.id,
            course_id=spinach_course.id,
            media_urls=[
                "https://images.unsplash.com/photo-1576045057995-568f588f82fb?w=800",
                "https://images.unsplash.com/photo-1592419044706-39796d40f98c?w=800",
            ],
            learner_notes="Mulched 4m x 1m Fordhook Giant beds, 25cm spacing, outer-leaf harvest clip attached.",
            status=SubmissionStatus.PENDING_REVIEW,
            submitted_at=now - timedelta(hours=2),
        )
    )

    # 3) Compost Production & Organic Fertilisation — 20% IN_PROGRESS (Edited 1 day ago)
    compost_course = courses_by_slug["compost-production-organic-fertilisation"]
    db.add(
        Enrolment(
            learner_id=thabo.id,
            course_id=compost_course.id,
            progress_percent=20,
            current_step_label="-> Continue: Material Mixing (Lesson 3)",
            status=EnrolmentStatus.IN_PROGRESS,
            created_at=now - timedelta(days=6),
            updated_at=now - timedelta(days=1),
        )
    )

    # 4) Understanding Land Ownership & Tenure — 100% VERIFIED (Edited 3 days ago, hash PB-2026-8F92A, score 84)
    tenure_course = courses_by_slug["understanding-land-ownership-tenure"]
    db.add(
        Enrolment(
            learner_id=thabo.id,
            course_id=tenure_course.id,
            progress_percent=100,
            current_step_label="Completed • QR Certificate Issued",
            status=EnrolmentStatus.VERIFIED,
            created_at=now - timedelta(days=9),
            updated_at=now - timedelta(days=3),
        )
    )
    tenure_sub = PracticalSubmission(
        learner_id=thabo.id,
        course_id=tenure_course.id,
        media_urls=["https://images.unsplash.com/photo-1500382017468-9049fed747ef?w=800"],
        learner_notes="Signed 24-month community school garden land-use & borehole sharing agreement.",
        status=SubmissionStatus.VERIFIED,
        submitted_at=now - timedelta(days=4),
    )
    db.add(tenure_sub)
    await db.flush()
    db.add(
        AssessmentReview(
            submission_id=tenure_sub.id,
            facilitator_id=facilitator.id,
            criteria_scores={"tenure_classification": 42, "use_agreement_check": 42},
            total_score=84,
            passed=True,
            feedback_notes="Well-structured agreement ready for GEP and OneSEDFA site verification.",
            verified_at=now - timedelta(days=3),
        )
    )
    db.add(
        Certificate(
            learner_id=thabo.id,
            course_id=tenure_course.id,
            submission_id=tenure_sub.id,
            verification_hash="PB-2026-8F92A",
            issued_at=now - timedelta(days=3),
        )
    )

    # 5) Agricultural Business Planning — 0% IN_PROGRESS
    biz_course = courses_by_slug["agricultural-business-planning"]
    db.add(
        Enrolment(
            learner_id=thabo.id,
            course_id=biz_course.id,
            progress_percent=0,
            current_step_label="Step 1 of 4 • Enterprise Costing & Unit Economics",
            status=EnrolmentStatus.IN_PROGRESS,
            created_at=now - timedelta(days=2),
            updated_at=now - timedelta(days=2),
        )
    )

    # Thabo's LearnerProfile matching UI screenshot (82%, Basic Learner, Incubation Eligible: YES)
    profile = (
        await db.execute(
            select(LearnerProfile).where(LearnerProfile.user_id == thabo.id)
        )
    ).scalar_one_or_none()
    if profile is None:
        profile = LearnerProfile(
            user_id=thabo.id,
            learner_status_badge="Basic Learner",
            hub_zone="Thembisa",
            rolling_merit_score=Decimal("82.00"),
            incubation_eligible=True,
            funder_checklist=funder_checklist,
        )
        db.add(profile)
    else:
        profile.learner_status_badge = "Basic Learner"
        profile.hub_zone = "Thembisa"
        profile.rolling_merit_score = Decimal("82.00")
        profile.incubation_eligible = True
        profile.funder_checklist = funder_checklist
        profile.updated_at = now

    inc_app = (
        await db.execute(
            select(IncubationApplication).where(
                IncubationApplication.learner_id == thabo.id
            )
        )
    ).scalar_one_or_none()
    if inc_app is None:
        inc_app = IncubationApplication(
            learner_id=thabo.id,
            hub_zone="Thembisa Base",
            status=IncubationStatus.ELIGIBLE_WAITLIST,
            qualified_at=now - timedelta(days=3),
        )
        db.add(inc_app)
    else:
        inc_app.hub_zone = "Thembisa Base"
        inc_app.status = IncubationStatus.ELIGIBLE_WAITLIST

    await db.commit()

    return {
        "courses_seeded": len(courses_by_slug),
        "learner_email": thabo.email,
        "facilitator_email": facilitator.email,
        "demo_password": DEMO_PASSWORD,
        "sample_verification_hash": "PB-2026-8F92A",
    }


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Seed pulaBase curriculum, rubrics, and demo accounts."
    )
    parser.add_argument(
        "--if-empty",
        action="store_true",
        help="Only seed when the courses table is empty (safe for every container boot).",
    )
    return parser.parse_args()


async def main(if_empty: bool = False) -> None:
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with AsyncSessionLocal() as session:
        summary = await seed_database(session, if_empty=if_empty)

    await engine.dispose()
    print("pulaBase seed complete:", json.dumps(summary, indent=2))


if __name__ == "__main__":
    cli_args = _parse_args()
    asyncio.run(main(if_empty=cli_args.if_empty))

