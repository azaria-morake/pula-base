# pulaBase Backend API (FastAPI MVP)

Physical-digital agricultural empowerment backend powering tiered practical courses, field photo/video proof uploads, facilitator rubric grading, QR-verifiable competency certificates, and automated **Incubation Base** waitlist qualification.

---

## 1. Quick Start (Zero External Setup Required)

Out of the box, the backend runs locally using async SQLite (`pulabase_dev.db`) and signed local uploads (`./uploads`) — no external cloud accounts or Docker required to develop and test.

```bash
cd backend

# 1. Activate the virtual environment (or create one if cloning fresh)
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 2. Run Alembic database migrations
alembic upgrade head

# 3. Seed pilot courses, rubrics, Funder Checklist, Thabo Molefe, and Facilitator
python scripts/seed.py

# 4. Start the FastAPI server
uvicorn app.main:app --reload --port 8000
```

- **Interactive Swagger UI:** http://localhost:8000/docs
- **ReDoc Reference:** http://localhost:8000/redoc
- **Health Check:** http://localhost:8000/health

---

## 2. Seeded Demo Accounts & QR Hash

| Role | Name | Email | Password |
| :--- | :--- | :--- | :--- |
| **Learner** | Thabo Molefe | `thabo@pulabase.co.za` | `Password123!` |
| **Facilitator** | Nomsa Dlamini | `facilitator@pulabase.co.za` | `Password123!` |
| **Admin** | Azaria Mokoena | `admin@pulabase.co.za` | `Password123!` |

- **Public Sample QR Certificate Verification:** `GET http://localhost:8000/api/v1/verify/PB-2026-8F92A`

---

## 3. Connecting Supabase / Neon PostgreSQL & S3 Storage Later

When you are ready to switch from local zero-setup mode to cloud services, update `.env` (see `.env.example`):

1. **PostgreSQL (Supabase or Neon):**
   ```env
   DATABASE_URL=postgresql+psycopg://USER:PASSWORD@HOST:5432/DBNAME?sslmode=require
   ```
   *(Raw `postgres://` or `postgresql://` connection strings are also normalized automatically.)*
   Then run:
   ```bash
   alembic upgrade head && python scripts/seed.py
   ```

2. **Object Storage (Supabase Storage S3 / Cloudflare R2 / AWS S3):**
   ```env
   S3_ENDPOINT_URL=https://<account-or-project>.r2.cloudflarestorage.com
   S3_REGION=af-south-1
   S3_BUCKET_NAME=pulabase-media
   S3_ACCESS_KEY_ID=...
   S3_SECRET_ACCESS_KEY=...
   S3_PUBLIC_BASE_URL=https://cdn.pulabase.co.za
   ```
   Once set, `POST /api/v1/uploads/presign` automatically switches from local signed `PUT` URLs to S3v4 pre-signed `PUT` URLs without any frontend changes.

---

## 4. Running Integration Tests

```bash
cd backend
.venv/bin/pytest -v
```

Covers login/registration, Learner Dashboard UI contract, course tier/search filtering, enrolment, presigned upload + direct `PUT`, practical proof submission, facilitator rubric grading -> QR certificate generation, automated rolling merit & Base-eligibility promotion (`>= 2` verified `BASIC` courses and `>= 80%` score), Agri-Tech AI crop diagnostics, and unauthenticated `/api/v1/verify/{hash}` lookup.

