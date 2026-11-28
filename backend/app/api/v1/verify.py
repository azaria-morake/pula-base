from fastapi import APIRouter, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import selectinload

from app.api.deps import DbSession
from app.models.assessment import PracticalSubmission
from app.models.credential import Certificate
from app.models.user import User
from app.schemas.verify import PublicVerificationResponse
from app.services.qr_service import build_verification_url

router = APIRouter(prefix="/verify", tags=["Public QR Verification"])


@router.get("/{hash}", response_model=PublicVerificationResponse)
async def verify_certificate_by_hash(
    hash: str,
    db: DbSession,
) -> PublicVerificationResponse:
    normalized_hash = hash.strip().upper()
    cert = (
        await db.execute(
            select(Certificate)
            .options(
                selectinload(Certificate.learner).selectinload(User.learner_profile),
                selectinload(Certificate.learner).selectinload(
                    User.incubation_application
                ),
                selectinload(Certificate.course),
                selectinload(Certificate.submission).selectinload(
                    PracticalSubmission.review
                ),
            )
            .where(func.upper(Certificate.verification_hash) == normalized_hash)
        )
    ).scalar_one_or_none()

    if cert is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No verified certificate found for hash '{hash}'.",
        )

    learner = cert.learner
    profile = learner.learner_profile
    inc_app = learner.incubation_application
    review = cert.submission.review if cert.submission else None

    return PublicVerificationResponse(
        verified=True,
        verification_hash=cert.verification_hash,
        verification_url=build_verification_url(cert.verification_hash),
        learner_name=learner.full_name,
        hub_zone=profile.hub_zone if profile else "Thembisa",
        course_title=cert.course.title,
        course_slug=cert.course.slug,
        course_tier=cert.course.tier,
        score=review.total_score if review else None,
        rolling_merit_score=(
            float(profile.rolling_merit_score) if profile else 0.0
        ),
        issued_at=cert.issued_at,
        incubation_eligible=bool(profile.incubation_eligible) if profile else False,
        incubation_status=inc_app.status if inc_app else None,
        compliance_disclaimer=cert.course.compliance_disclaimer,
    )

