from urllib.parse import urlparse
from httpx import AsyncClient
import pytest


@pytest.mark.asyncio
async def test_seeded_thabo_dashboard_and_public_verification(client: AsyncClient) -> None:
    health = await client.get("/health")
    assert health.status_code == 200
    assert health.json()["status"] == "ok"

    # 1. Login as seeded demo learner Thabo Molefe
    login_resp = await client.post(
        "/api/v1/auth/login",
        json={"email": "thabo@pulabase.co.za", "password": "Password123!"},
    )
    assert login_resp.status_code == 200
    token_data = login_resp.json()
    thabo_token = token_data["access_token"]
    assert token_data["user"]["full_name"] == "Thabo Molefe"
    assert token_data["user"]["initials"] == "TM"
    assert token_data["user"]["role"] == "LEARNER"

    # 2. Fetch Learner Dashboard and verify exact UI screenshot contract
    dash_resp = await client.get(
        "/api/v1/learner/dashboard",
        headers={"Authorization": f"Bearer {thabo_token}"},
    )
    assert dash_resp.status_code == 200
    dash = dash_resp.json()
    assert dash["learner"]["full_name"] == "Thabo Molefe"
    assert dash["learner"]["learner_status_badge"] == "Basic Learner"
    assert dash["learner"]["hub_zone"] == "Thembisa"
    assert dash["learner"]["rolling_merit_score"] == 82.0
    assert dash["learner"]["incubation_eligible"] is True
    assert dash["learner"]["target_hub"] == "Thembisa Base (waitlist)"
    assert dash["kpis"]["merit_status_label"] == "High/Green"
    assert "OneSEDFA" in dash["funder_checklist"]
    assert "NYDA" in dash["funder_checklist"]
    assert "GEP" in dash["funder_checklist"]
    assert "Municipal_COA" in dash["funder_checklist"]

    cards_by_slug = {c["slug"]: c for c in dash["course_progress_cards"]}
    assert cards_by_slug["spinach-production"]["progress_percent"] == 60
    assert cards_by_slug["spinach-production"]["status"] == "PENDING_REVIEW"
    assert cards_by_slug["compost-production-organic-fertilisation"]["progress_percent"] == 20
    assert cards_by_slug["understanding-land-ownership-tenure"]["progress_percent"] == 100
    assert cards_by_slug["understanding-land-ownership-tenure"]["status"] == "VERIFIED"

    # 3. Public QR certificate lookup (unauthenticated)
    verify_resp = await client.get("/api/v1/verify/PB-2026-8F92A")
    assert verify_resp.status_code == 200
    verified = verify_resp.json()
    assert verified["verified"] is True
    assert verified["learner_name"] == "Thabo Molefe"
    assert verified["course_title"] == "Understanding Land Ownership & Tenure"
    assert verified["score"] == 84
    assert verified["incubation_eligible"] is True
    assert "not a nationally accredited NQF qualification" in verified["compliance_disclaimer"]


@pytest.mark.asyncio
async def test_courses_filter_and_enrolment(client: AsyncClient) -> None:
    basic_resp = await client.get("/api/v1/courses", params={"tier": "BASIC"})
    assert basic_resp.status_code == 200
    basic_courses = basic_resp.json()
    assert len(basic_courses) == 2
    assert all(c["tier"] == "BASIC" for c in basic_courses)

    search_resp = await client.get("/api/v1/courses", params={"q": "Spinach"})
    assert search_resp.status_code == 200
    assert len(search_resp.json()) == 1
    assert search_resp.json()[0]["slug"] == "spinach-production"

    detail_resp = await client.get("/api/v1/courses/spinach-production")
    assert detail_resp.status_code == 200
    detail = detail_resp.json()
    assert len(detail["lessons"]) == 5
    assert len(detail["rubric_criteria"]) == 4

    login_resp = await client.post(
        "/api/v1/auth/login",
        json={"email": "thabo@pulabase.co.za", "password": "Password123!"},
    )
    thabo_token = login_resp.json()["access_token"]

    enrol_resp = await client.post(
        "/api/v1/courses/intro-to-soil-science/enrol",
        headers={"Authorization": f"Bearer {thabo_token}"},
    )
    assert enrol_resp.status_code == 201
    assert enrol_resp.json()["status"] == "IN_PROGRESS"
    assert enrol_resp.json()["progress_percent"] == 0


@pytest.mark.asyncio
async def test_end_to_end_merit_engine_and_qr_certificate_issuance(client: AsyncClient) -> None:
    # 1. Register a brand-new learner
    reg_resp = await client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Lerato Khumalo",
            "email": "lerato@pulabase.co.za",
            "password": "Password123!",
            "phone": "+27 83 111 2233",
            "hub_zone": "Thembisa",
        },
    )
    assert reg_resp.status_code == 201
    learner_token = reg_resp.json()["access_token"]
    learner_headers = {"Authorization": f"Bearer {learner_token}"}

    # 2. Request presigned upload URL and perform direct PUT upload
    bad_presign = await client.post(
        "/api/v1/uploads/presign",
        headers=learner_headers,
        json={
            "filename": "malware.exe",
            "content_type": "application/octet-stream",
            "file_size_bytes": 1024,
        },
    )
    assert bad_presign.status_code == 400

    presign_resp = await client.post(
        "/api/v1/uploads/presign",
        headers=learner_headers,
        json={
            "filename": "spinach-bed.webp",
            "content_type": "image/webp",
            "file_size_bytes": 2048,
            "course_slug": "spinach-production",
        },
    )
    assert presign_resp.status_code == 200
    presign_data = presign_resp.json()
    parsed = urlparse(presign_data["upload_url"])
    put_path = f"{parsed.path}?{parsed.query}"

    put_resp = await client.put(
        put_path,
        content=b"RIFF....WEBP-mock-compressed-field-image",
        headers=presign_data["headers"],
    )
    assert put_resp.status_code == 200
    assert put_resp.json()["uploaded"] is True

    # 3. Enrol & submit Practical #1 (BASIC: spinach-production)
    await client.post("/api/v1/courses/spinach-production/enrol", headers=learner_headers)
    sub1_resp = await client.post(
        "/api/v1/submissions",
        headers=learner_headers,
        json={
            "course_slug": "spinach-production",
            "media_urls": [presign_data["public_url"]],
            "learner_notes": "Bed mulched, 25cm spacing, outer leaf cut.",
        },
    )
    assert sub1_resp.status_code == 201
    sub1_id = sub1_resp.json()["id"]

    # Learner cannot access facilitator review endpoints
    forbidden_resp = await client.get("/api/v1/ops/queue", headers=learner_headers)
    assert forbidden_resp.status_code == 403

    # 4. Login as Facilitator and grade Practical #1 (88/100 -> PASS)
    fac_login = await client.post(
        "/api/v1/auth/login",
        json={"email": "facilitator@pulabase.co.za", "password": "Password123!"},
    )
    assert fac_login.status_code == 200
    fac_headers = {"Authorization": f"Bearer {fac_login.json()['access_token']}"}

    queue_resp = await client.get("/api/v1/ops/queue", headers=fac_headers)
    assert queue_resp.status_code == 200
    queued_ids = {item["submission_id"] for item in queue_resp.json()}
    assert sub1_id in queued_ids

    rev1_resp = await client.post(
        "/api/v1/ops/review",
        headers=fac_headers,
        json={
            "submission_id": sub1_id,
            "criteria_scores": {
                "soil_prep": 22,
                "plant_spacing": 22,
                "crop_health": 22,
                "harvest_technique": 22,
            },
            "feedback_notes": "Excellent crown preservation during outer-leaf harvest.",
        },
    )
    assert rev1_resp.status_code == 200
    rev1 = rev1_resp.json()
    assert rev1["passed"] is True
    assert rev1["total_score"] == 88
    assert rev1["certificate"]["verification_hash"].startswith("PB-")
    # Only 1 BASIC course verified so far -> NOT yet Base-eligible!
    assert rev1["merit_summary"]["rolling_merit_score"] == 88.0
    assert rev1["merit_summary"]["verified_basic_courses_count"] == 1
    assert rev1["merit_summary"]["incubation_eligible"] is False

    # 5. Submit & verify Practical #2 (BASIC: compost-production-organic-fertilisation, 82/100)
    sub2_resp = await client.post(
        "/api/v1/submissions",
        headers=learner_headers,
        json={
            "course_slug": "compost-production-organic-fertilisation",
            "media_urls": [presign_data["public_url"]],
            "learner_notes": "1m3 thermal compost heap turned weekly.",
        },
    )
    assert sub2_resp.status_code == 201
    sub2_id = sub2_resp.json()["id"]

    rev2_resp = await client.post(
        "/api/v1/ops/review",
        headers=fac_headers,
        json={
            "submission_id": sub2_id,
            "criteria_scores": {
                "cn_feedstock": 21,
                "pile_construction": 21,
                "moisture_temp": 20,
                "finished_humus": 20,
            },
            "feedback_notes": "Rich dark humus, ready for bed top-dressing.",
        },
    )
    assert rev2_resp.status_code == 200
    rev2 = rev2_resp.json()
    assert rev2["passed"] is True
    assert rev2["total_score"] == 82
    # Now 2 verified BASIC courses AND rolling merit (88 + 82)/2 = 85.0 >= 80.0 -> Base Eligible!
    assert rev2["merit_summary"]["rolling_merit_score"] == 85.0
    assert rev2["merit_summary"]["verified_basic_courses_count"] == 2
    assert rev2["merit_summary"]["incubation_eligible"] is True
    assert rev2["merit_summary"]["incubation_status"] == "ELIGIBLE_WAITLIST"

    # 6. Check Facilitator Hub Roster includes Lerato on Thembisa Base waitlist
    roster_resp = await client.get(
        "/api/v1/ops/hub-roster",
        headers=fac_headers,
        params={"hub_zone": "Thembisa"},
    )
    assert roster_resp.status_code == 200
    roster_emails = {r["email"]: r for r in roster_resp.json()}
    assert "lerato@pulabase.co.za" in roster_emails
    assert roster_emails["lerato@pulabase.co.za"]["status"] == "ELIGIBLE_WAITLIST"
    assert roster_emails["lerato@pulabase.co.za"]["rolling_merit_score"] == 85.0

    # 7. Public QR verification reflects new Base-Eligible badge
    cert_hash = rev2["certificate"]["verification_hash"]
    pub_verify = await client.get(f"/api/v1/verify/{cert_hash}")
    assert pub_verify.status_code == 200
    pub_json = pub_verify.json()
    assert pub_json["learner_name"] == "Lerato Khumalo"
    assert pub_json["score"] == 82
    assert pub_json["incubation_eligible"] is True
    assert pub_json["incubation_status"] == "ELIGIBLE_WAITLIST"

    # 8. Premium Agri-Tech AI Crop Health Check endpoint
    ai_resp = await client.post(
        "/api/v1/ai/crop-health-check",
        headers=learner_headers,
        json={
            "image_url": presign_data["public_url"],
            "crop_type": "spinach",
            "hub_zone": "Thembisa",
            "field_notes": "Slight yellowing on older lower leaves",
        },
    )
    assert ai_resp.status_code == 200
    ai_data = ai_resp.json()
    assert ai_data["health_status"] == "MILD_NUTRIENT_STRESS"
    assert len(ai_data["recommended_actions"]) >= 1

