from decimal import Decimal
from typing import Any

from fastapi import APIRouter, HTTPException, status
from sqlalchemy import func, select

from app.api.deps import CurrentUser, DbSession
from app.core.security import create_access_token, hash_password, verify_password
from app.models.enums import UserRole
from app.models.user import LearnerProfile, User
from app.schemas.auth import (
    LoginRequest,
    RegisterRequest,
    TokenResponse,
    UserRead,
    compute_initials,
)

router = APIRouter(prefix="/auth", tags=["Auth & Session"])


def _default_funder_checklist() -> dict[str, Any]:
    return {
        "OneSEDFA": {
            "program_name": "OneSEDFA Township & Rural Enterprise Support",
            "ready": False,
            "milestones": [
                {"code": "id_certified", "label": "Certified SA ID Copy", "completed": False},
                {"code": "basic_competency", "label": "2 Verified Basic Courses", "completed": False},
                {"code": "enterprise_plan", "label": "Enterprise Costing Sheet", "completed": False},
            ],
        },
        "NYDA": {
            "program_name": "NYDA Grant Programme (Youth Agro-Enterprise)",
            "ready": False,
            "milestones": [
                {"code": "youth_verification", "label": "Youth Eligibility (18–35) Check", "completed": False},
                {"code": "qr_portfolio", "label": "Verifiable QR Competency Portfolio", "completed": False},
            ],
        },
        "GEP": {
            "program_name": "Gauteng Enterprise Propeller (Township Agribusiness)",
            "ready": False,
            "milestones": [
                {"code": "gauteng_site", "label": "Gauteng Production / Hub Site Proof", "completed": False},
                {"code": "coop_or_ptyltd", "label": "CIPC Entity or Hub Vendor Registration", "completed": False},
            ],
        },
        "Municipal_COA": {
            "program_name": "Municipal Certificate of Acceptability (Fresh Produce Handling)",
            "ready": False,
            "milestones": [
                {"code": "clean_water_wash", "label": "Potable Rinse & Pack Hygiene Protocol", "completed": False},
                {"code": "hub_stall_inspection", "label": "Hub Stall Hygiene Sign-Off", "completed": False},
            ],
        },
    }


def _to_user_read(user: User) -> UserRead:
    return UserRead(
        id=user.id,
        full_name=user.full_name,
        initials=compute_initials(user.full_name),
        email=user.email,
        phone=user.phone,
        role=user.role,
        created_at=user.created_at,
    )


@router.post(
    "/register",
    response_model=TokenResponse,
    status_code=status.HTTP_201_CREATED,
)
async def register_user(payload: RegisterRequest, db: DbSession) -> TokenResponse:
    normalized_email = payload.email.strip().lower()
    existing = (
        await db.execute(
            select(User).where(func.lower(User.email) == normalized_email)
        )
    ).scalar_one_or_none()
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email address already exists.",
        )

    user = User(
        full_name=payload.full_name.strip(),
        email=normalized_email,
        phone=payload.phone.strip() if payload.phone else None,
        hashed_password=hash_password(payload.password),
        role=payload.role,
    )
    db.add(user)
    await db.flush()

    if user.role == UserRole.LEARNER:
        profile = LearnerProfile(
            user_id=user.id,
            learner_status_badge="Freemium Learner",
            hub_zone=payload.hub_zone.strip() or "Thembisa",
            rolling_merit_score=Decimal("0.00"),
            incubation_eligible=False,
            funder_checklist=_default_funder_checklist(),
        )
        db.add(profile)

    await db.commit()
    await db.refresh(user)

    token = create_access_token(
        subject=str(user.id),
        role=user.role.value,
        email=user.email,
    )
    return TokenResponse(access_token=token, user=_to_user_read(user))


@router.post("/login", response_model=TokenResponse)
async def login_user(payload: LoginRequest, db: DbSession) -> TokenResponse:
    normalized_email = payload.email.strip().lower()
    user = (
        await db.execute(
            select(User).where(func.lower(User.email) == normalized_email)
        )
    ).scalar_one_or_none()

    if user is None or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = create_access_token(
        subject=str(user.id),
        role=user.role.value,
        email=user.email,
    )
    return TokenResponse(access_token=token, user=_to_user_read(user))


@router.post("/demo", response_model=TokenResponse)
async def demo_learner_session(db: DbSession) -> TokenResponse:
    """Issue a session token for the seeded demo learner (Thabo Molefe) for frictionless preview."""
    user = (
        await db.execute(
            select(User).where(func.lower(User.email) == "thabo@pulabase.co.za")
        )
    ).scalar_one_or_none()
    if user is None:
        user = (
            await db.execute(
                select(User)
                .where(User.role == UserRole.LEARNER)
                .order_by(User.created_at.asc())
            )
        ).scalars().first()
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Demo learner account not found. Run `python scripts/seed.py` first.",
        )

    token = create_access_token(
        subject=str(user.id),
        role=user.role.value,
        email=user.email,
    )
    return TokenResponse(access_token=token, user=_to_user_read(user))


@router.get("/me", response_model=UserRead)
async def get_me(current_user: CurrentUser) -> UserRead:
    return _to_user_read(current_user)


