from urllib.parse import urlparse
from httpx import AsyncClient
import pytest


@pytest.mark.asyncio
async def test_seeded_thabo_dashboard_and_public_verification(client: AsyncClient) -> None:
    health = await client.get("/health")
    assert health.status_code == 200
    assert health.json()["status"] == "ok"

    # Demo session token endpoint used by frontend preview entry
    demo_resp = await client.post("/api/v1/auth/demo")
    assert demo_resp.status_code == 200
    assert demo_resp.json()["user"]["email"] == "thabo@pulabase.co.za"

    # 1. Login as seeded demo learner Thabo Molefe
    login_resp = await client.post(
        "/api/v1/auth/login",
        json={"email": "thabo@pulabase.co.za", "password": "Password123!"},
    )
    assert login_resp.status_code == 200
    token_data = login_resp.json()
    thabo_token = token_data["access_token"]
    thabo_headers = {"Authorization": f"Bearer {thabo_token}"}
    assert token_data["user"]["full_name"] == "Thabo Molefe"
    assert token_data["user"]["initials"] == "TM"
    assert token_data["user"]["role"] == "LEARNER"

    # 2. Fetch Learner Dashboard and verify UI screenshot contract
    dash_resp = await client.get("/api/v1/learner/dashboard", headers=thabo_headers)
    assert dash_resp.status_code == 200
    dash = dash_resp.json()
    assert dash["learner"]["full_name"] == "Thabo Molefe"
    assert dash["learner"]["learner_status_badge"] == "Basic Learner"
    assert dash["learner"]["hub_zone"] == "Thembisa"
    assert dash["learner"]["rolling_merit_score"] == 82.0
    assert dash["learner"]["incubation_eligible"] is True
    assert dash["learner"]["target_hub"] == "Thembisa Base (waitlist)"
    assert dash["kpis"]["merit_status_label"] == "High / Green"

    cards_by_slug = {c["slug"]: c for c in dash["course_progress_cards"]}
    assert cards_by_slug["spinach-production"]["progress_percent"] == 60
    assert cards_by_slug["spinach-production"]["status"] == "PENDING_REVIEW"
    assert cards_by_slug["compost-production-organic-fertilisation"]["progress_percent"] == 20
    assert cards_by_slug["understanding-land-ownership-tenure"]["progress_percent"] == 100
    assert cards_by_slug["understanding-land-ownership-tenure"]["status"] == "VERIFIED"

    # 3. Frontend-mapped learner subview endpoints (assignments, funder-readiness, eligibility, portfolio)
    assign_resp = await client.get("/api/v1/learner/assignments", headers=thabo_headers)
    assert assign_resp.status_code == 200
    assignments = assign_resp.json()
    assert any(a["id"] == "A-1042" and a["status"] == "Under review" for a in assignments)
    assert any(a["id"] == "A-1038" and a["status"] == "Needs proof" for a in assignments)
    assert any(a["status"] == "Approved" for a in assignments)

    funder_resp = await client.get("/api/v1/learner/funder-readiness", headers=thabo_headers)
    assert funder_resp.status_code == 200
    funders = funder_resp.json()
    funder_names = {f["name"] for f in funders}
    assert {"OneSEDFA", "NYDA", "GEP", "COA"}.issubset(funder_names)

    # Persist checkbox toggle via PUT /learner/funder-readiness
    funders[0]["items"][0]["complete"] = False
    save_funder_resp = await client.put(
        "/api/v1/learner/funder-readiness",
        headers=thabo_headers,
        json=funders,
    )
    assert save_funder_resp.status_code == 200
    assert save_funder_resp.json()[0]["items"][0]["complete"] is False

    elig_resp = await client.get("/api/v1/learner/eligibility", headers=thabo_headers)
    assert elig_resp.status_code == 200
    elig = elig_resp.json()
    assert elig["rolling_merit_score"] == 82.0
    assert elig["incubation_eligible"] is True
    assert elig["bases"][0]["name"] == "Thembisa Base"

    portfolio_resp = await client.get("/api/v1/learner/portfolio", headers=thabo_headers)
    assert portfolio_resp.status_code == 200
    assert len(portfolio_resp.json()) >= 2

    # 4. Multipart proof upload endpoint (POST /api/v1/learner/proof)
    multipart_resp = await client.post(
        "/api/v1/learner/proof",
        headers=thabo_headers,
        data={"assignment_id": "A-1038", "note": "Compost heap base twigs and green layer."},
        files={"file": ("compost-heap.webp", b"RIFF....WEBP-compost-photo", "image/webp")},
    )
    assert multipart_resp.status_code == 201
    mp_json = multipart_resp.json()
    assert mp_json["uploaded"] is True
    assert mp_json["course_slug"] == "compost-production-organic-fertilisation"
    assert mp_json["status"] == "PENDING_REVIEW"

    # 5. Public QR certificate lookup (unauthenticated)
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
async def test_courses_filter_slug_aliases_and_enrolment(client: AsyncClient) -> None:
    basic_resp = await client.get("/api/v1/courses", params={"tier": "BASIC"})
    assert basic_resp.status_code == 200
    basic_courses = basic_resp.json()
    assert len(basic_courses) == 2
    assert all(c["tier"] == "BASIC" for c in basic_courses)

    # Frontend legacy slug aliases resolve seamlessly
    alias_resp = await client.get("/api/v1/courses/compost-production")
    assert alias_resp.status_code == 200
    assert alias_resp.json()["slug"] == "compost-production-organic-fertilisation"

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

    forbidden_resp = await client.get("/api/v1/ops/queue", headers=learner_headers)
    assert forbidden_resp.status_code == 403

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
    assert rev1["merit_summary"]["rolling_merit_score"] == 88.0
    assert rev1["merit_summary"]["verified_basic_courses_count"] == 1
    assert rev1["merit_summary"]["incubation_eligible"] is False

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
    assert rev2["merit_summary"]["rolling_merit_score"] == 85.0
    assert rev2["merit_summary"]["verified_basic_courses_count"] == 2
    assert rev2["merit_summary"]["incubation_eligible"] is True
    assert rev2["merit_summary"]["incubation_status"] == "ELIGIBLE_WAITLIST"

    roster_resp = await client.get(
        "/api/v1/ops/hub-roster",
        headers=fac_headers,
        params={"hub_zone": "Thembisa"},
    )
    assert roster_resp.status_code == 200
    roster_emails = {r["email"]: r for r in roster_resp.json()}
    assert "lerato@pulabase.co.za" in roster_emails
    assert roster_emails["lerato@pulabase.co.za"]["status"] == "ELIGIBLE_WAITLIST"

    cert_hash = rev2["certificate"]["verification_hash"]
    pub_verify = await client.get(f"/api/v1/verify/{cert_hash}")
    assert pub_verify.status_code == 200
    pub_json = pub_verify.json()
    assert pub_json["learner_name"] == "Lerato Khumalo"
    assert pub_json["score"] == 82
    assert pub_json["incubation_eligible"] is True

