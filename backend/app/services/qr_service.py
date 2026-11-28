from datetime import UTC, datetime
import secrets
import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.models.credential import Certificate

HASH_ALPHABET = "23456789ABCDEFGHJKLMNPQRSTUVWXYZ"


def generate_verification_hash(year: int | None = None) -> str:
    """Generate a cryptographically random, human-readable hash (PB-YYYY-XXXXX)."""
    issue_year = year or datetime.now(UTC).year
    suffix = "".join(secrets.choice(HASH_ALPHABET) for _ in range(5))
    return f"PB-{issue_year}-{suffix}"


def build_verification_url(verification_hash: str) -> str:
    """Build public frontend verification URL ({FRONTEND_URL}/verify/{hash})."""
    return f"{settings.FRONTEND_URL.rstrip('/')}/verify/{verification_hash}"


async def issue_certificate_for_submission(
    db: AsyncSession,
    learner_id: uuid.UUID,
    course_id: uuid.UUID,
    submission_id: uuid.UUID,
    explicit_hash: str | None = None,
) -> Certificate:
    """Idempotently issue a QR-verifiable certificate for a passed practical submission."""
    existing_stmt = select(Certificate).where(
        Certificate.submission_id == submission_id
    )
    existing = (await db.execute(existing_stmt)).scalar_one_or_none()
    if existing is not None:
        return existing

    candidate_hash = explicit_hash or generate_verification_hash()
    for _ in range(10):
        collision_stmt = select(Certificate.id).where(
            Certificate.verification_hash == candidate_hash
        )
        collision = (await db.execute(collision_stmt)).scalar_one_or_none()
        if collision is None:
            break
        candidate_hash = generate_verification_hash()

    cert = Certificate(
        learner_id=learner_id,
        course_id=course_id,
        submission_id=submission_id,
        verification_hash=candidate_hash,
        issued_at=datetime.now(UTC),
    )
    db.add(cert)
    await db.flush()
    return cert

