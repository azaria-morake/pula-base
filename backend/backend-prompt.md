# Task: Build the pulaBase Python (FastAPI) Backend MVP

## 1. Architecture & Repository Alignment
- **Stack:** Python 3.11+, FastAPI, SQLAlchemy 2.0 (async), Alembic, PostgreSQL (Supabase/Neon compatible), Pydantic v2, and S3-compatible object storage (Supabase Storage / AWS S3 / Cloudflare R2).
- **Repository Structure:** Place all backend code inside `/backend/` following the modular layout (`app/main.py`, `app/core/`, `app/models/`, `app/schemas/`, `app/api/v1/`, `app/services/`, `alembic/`, `scripts/seed.py`).
- **Frontend Contract Alignment:** Ensure all JSON response shapes, field names, and status enums match the Learner Dashboard UI and `/ui/frontend-structure.md` so the frontend swaps from mock data to live endpoints without refactoring.

## 2. Database Models & Migrations (`app/models/` + `alembic/`)
Implement clean relational tables with UUID primary keys and timestamps:
1. **`users`:** `id`, `full_name`, `email` (unique), `phone`, `hashed_password`, `role` (`LEARNER` | `FACILITATOR` | `ADMIN`), `created_at`.
2. **`learner_profiles`:** `user_id` (FK -> `users.id`), `learner_status_badge` (e.g., `"Basic Learner"`), `hub_zone` (e.g., `"Thembisa"`), `rolling_merit_score` (Numeric 5,2, default `0.00`), `incubation_eligible` (Boolean, default `False`), `funder_checklist` (JSONB storing OneSEDFA, NYDA, GEP, and Municipal COA milestone states).
3. **`courses`:** `id`, `slug` (unique), `title`, `tier` (`FREEMIUM` | `BASIC` | `PREMIUM`), `category_label` (e.g., `"Practical"`, `"Foundational"`), `cover_image_url`, `tags` (JSONB array), `compliance_disclaimer` (Text), `pass_threshold` (Int, default `70`), `base_threshold` (Int, default `80`).
4. **`lessons`:** `id`, `course_id` (FK), `order_index` (Int), `title`, `content_markdown` (Text), `video_url` (nullable).
5. **`rubric_criteria`:** `id`, `course_id` (FK), `criterion_code`, `label`, `max_points` (Int), `observable_standard` (Text).
6. **`enrolments`:** `id`, `learner_id` (FK), `course_id` (FK), `progress_percent` (Int, 0–100), `current_step_label` (String), `status` (`IN_PROGRESS` | `PENDING_REVIEW` | `VERIFIED`), `updated_at`.
7. **`practical_submissions`:** `id`, `learner_id` (FK), `course_id` (FK), `media_urls` (JSONB array), `learner_notes` (Text), `status` (`PENDING_REVIEW` | `VERIFIED` | `RESUBMIT_REQUESTED`), `submitted_at`.
8. **`assessment_reviews`:** `id`, `submission_id` (FK), `facilitator_id` (FK), `criteria_scores` (JSONB), `total_score` (Int, 0–100), `passed` (Boolean), `feedback_notes` (Text), `verified_at`.
9. **`certificates`:** `id`, `learner_id` (FK), `course_id` (FK), `submission_id` (FK), `verification_hash` (unique string, e.g., `PB-2026-8F92A`), `issued_at`.
10. **`incubation_applications`:** `id`, `learner_id` (FK), `hub_zone` (e.g., `"Thembisa Base"`), `status` (`ELIGIBLE_WAITLIST` | `STALL_ASSIGNED` | `ACTIVE_VENDOR`), `qualified_at`.

## 3. Core Business Logic Services (`app/services/`)
1. **`merit_service.py` (Merit & Base-Eligibility Engine):**
   - Triggered whenever an `assessment_reviews` record is saved with `passed = True`.
   - Recalculates the learner's `rolling_merit_score` across verified practical assessments.
   - Evaluates Base eligibility: if the learner has **2 or more verified `BASIC` courses** and `rolling_merit_score >= 80.0`, automatically sets `learner_profiles.incubation_eligible = True` and upserts a record in `incubation_applications` with `status = "ELIGIBLE_WAITLIST"`.
2. **`qr_service.py` (Certificate & Hash Generator):**
   - Generates a cryptographically random, human-readable `verification_hash` (`PB-YYYY-XXXXX`) upon passing a practical assessment and builds the verification URL (`{FRONTEND_URL}/verify/{hash}`).
3. **`storage_service.py` (Direct-to-Bucket Pre-Signed Uploads):**
   - Generates time-limited S3/Supabase pre-signed `PUT` URLs (`POST /api/v1/uploads/presign`) with content-type and file-size validation so mobile clients upload compressed photos/videos directly to object storage without blocking FastAPI workers.
4. **`agri_ai_service.py` (Premium Agri-Tech AI Stub & Pipeline):**
   - Provide a clean, modular Python service interface for Premium courses (*Precision Agriculture*, *Drones*, *Machine Learning in Agriculture*) with an initial `/api/v1/ai/crop-health-check` endpoint that accepts an uploaded leaf/crop image URL and returns structured diagnostic metadata ready for model integration.

## 4. REST API Endpoints (`app/api/v1/`)
Expose versioned JSON endpoints under `/api/v1` with OpenAPI docs enabled at `/docs`:
- **Auth & Session:**
  - `POST /api/v1/auth/register` & `POST /api/v1/auth/login` (JWT access tokens + role claims).
- **Learner Dashboard & Courses:**
  - `GET /api/v1/learner/dashboard` — Returns learner profile (`Thabo Molefe`, `hub_zone`, `rolling_merit_score`, `incubation_eligible`, `target_hub`), active course progress cards, and funder readiness checklist.
  - `GET /api/v1/courses` — Filterable by `tier` (`FREEMIUM`, `BASIC`, `PREMIUM`) and search query.
  - `GET /api/v1/courses/{slug}` — Full syllabus, ordered lessons, compliance disclaimers, and rubric criteria.
  - `POST /api/v1/courses/{slug}/enrol` — Enrols authenticated learner and initializes progress tracking.
- **Field Uploads & Practical Submissions:**
  - `POST /api/v1/uploads/presign` — Returns pre-signed storage URL + public/private asset key.
  - `POST /api/v1/submissions` — Creates a `practical_submissions` entry and updates enrolment status to `PENDING_REVIEW`.
- **Facilitator / Ops Review Endpoints (API-Ready for Phase 2 UI):**
  - `GET /api/v1/ops/queue` — Lists `PENDING_REVIEW` submissions with learner details, media URLs, and rubric criteria.
  - `POST /api/v1/ops/review` — Records facilitator rubric scores, updates submission/enrolment status, issues QR certificate if passed, and runs `merit_service`.
  - `GET /api/v1/ops/hub-roster` — Lists learners queued in `incubation_applications` filtered by `hub_zone`.
- **Public Verification:**
  - `GET /api/v1/verify/{hash}` — Public, unauthenticated endpoint returning learner name, verified course title, score, issue date, `incubation_eligible` badge, and non-NQF practical competency disclaimer.

## 5. Seed Script (`scripts/seed.py`) & Developer Setup
- Write an idempotent `scripts/seed.py` script that reads `/data/curriculum.seed.json` and `/data/funder_checklist.json` (or seeds realistic fallback data if `/data/` is empty) and creates:
  - Demo learner **Thabo Molefe** (`thabo@pulabase.co.za`) pre-populated with the exact state shown in the Learner Dashboard UI (`82%` Rolling Merit Score, `Incubation Eligible: YES`, `Thembisa Base (waitlist)`, `Intro to Agriculture` 100%, `Spinach Production` 60% Pending Review, `Compost Production & Organic Fertilisation` 20%, `Understanding Land Ownership & Tenure` 100% Verified, and `Agricultural Business Planning` 0%).
  - Demo facilitator account (`facilitator@pulabase.co.za`) and the 5 pilot courses across Freemium, Basic, and Premium tiers.
- Include `requirements.txt`, `.env.example`, `Dockerfile` (slim Python 3.11), and a clear `backend/README.md` with setup, migration, seed, and `pytest` verification instructions.

## 6. Execution Steps
1. Scaffold `/backend/` directory structure, `requirements.txt`, and `app/core/config.py`.
2. Implement SQLAlchemy models and generate the initial Alembic migration.
3. Implement `storage_service.py`, `merit_service.py`, `qr_service.py`, and `agri_ai_service.py`.
4. Build all `/api/v1/` routers and Pydantic schemas with proper HTTP error handling and CORS configuration for the Next.js frontend.
5. Run `scripts/seed.py` and write `pytest` integration tests covering login, course fetch, submission creation, facilitator review -> QR certificate issuance, merit score recalculation, and public `/verify/{hash}` lookup.
