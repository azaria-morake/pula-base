

# pulaBase 🐑🌱

> **Growing Skills. Growing Food. Growing Economies.**

pulaBase is a physical-digital agricultural empowerment platform designed to turn unused arable land and community talent into thriving local food economies.

Through a three-tier curriculum (**Freemium, Basic, Premium**), learners progress from foundational agricultural literacy to hands-on crop and livestock production. Instead of purely theoretical learning, learners submit photo and video evidence of real field work for facilitator verification, earning **QR-coded competency certificates**.

To translate verified skills into immediate economic opportunity, top-performing graduates unlock subsidized retail stalls at government- and CSI-funded township trading hubs—beginning with our flagship pilot concept in **Thembisa**. Community members can purchase fresh local produce directly from certified growers, or order online for last-mile delivery fulfilled by local community vehicle owners.

---

## 🚀 Project Status: Sprint 1 (MVP Core + Base Readiness)

**Sprint 1 Goal:** Deliver a working, end-to-end MVP of the learning, proof-submission, and facilitator-verification loop while embedding automated merit tracking (Base Eligibility) and assembling the research foundation required to pitch Flagship Base #1.

*   **Issue Date:** Thursday, 26 November 2026
*   **Submission Deadline:** Saturday, 28 November 2026

---

## 🗺️ The Learner Journey

1.  **Discover:** Browse and enrol in practical courses.
2.  **Learn:** Study structured lessons and demos.
3.  **Practise:** Apply skills in real soil.
4.  **Demonstrate:** Upload photo and video proof.
5.  **Get Verified:** Facilitators grade work against clear criteria.
6.  **Get Certified:** Earn QR-verifiable competency certificates.
7.  **Grow:** Build portfolios for jobs and funding.
8.  **Trade:** Top achievers unlock Hub stalls & local delivery.

---

## 🏗️ Phased Architecture

To keep the MVP lean, the ecosystem is being built in three disciplined phases:

| Phase | Focus | Scope |
| :--- | :--- | :--- |
| **Phase 1: MVP (Active)** | The Merit & Verification Engine | Course delivery, photo/video proof uploads, facilitator rubric grading, QR certificates, and automatic flagging of top achievers (merit score ≥ 80%) onto the Incubation Base waitlist. |
| **Phase 2: Pilot Base** | Thembisa Hub Storefront | Digital stall inventory for graduated top achievers at Flagship Base #1 (Thembisa), supporting community walk-in sales and basic local order dispatch. |
| **Phase 3: Scale** | Crowdsourced Delivery Network | Community driver onboarding for local vehicle, motorbike, and cargo-bike owners, live order routing, and multi-township Base replication. |

---

## 👥 Team & Ownership Matrix

| Team Member & Role | Core Domain | Sprint 1 Mandatory Deliverables |
| :--- | :--- | :--- |
| **Azaria**<br>Team Lead & Backend Architect | System orchestration, DB architecture, API contracts, media storage, auth, deployment. | Database schema & auth roles (Learner, Facilitator, Admin), Media upload pipeline, Rubric grading endpoints, QR certificate generation, Automated Base Eligibility scoring, Live API endpoints & seed script. |
| **Eunatia**<br>Frontend & Product Experience Lead | Mobile-first UI/UX, state management, client-side media compression, public verification views. | Course catalogue, lesson viewer, Learner Dashboard, Mobile-optimized proof submission flow, Facilitator rubric grading console, Public QR certificate page featuring the *Hub Eligible* badge. |
| **Michelle**<br>Curriculum, Research & Ops Lead | MVP syllabus design, grading rubrics, regulatory compliance, Incubation Base research. | Structured syllabi & rubrics for 5 MVP pilot courses, Certification & regulatory disclaimers, OneSEDFA/NYDA/GEP grant alignment checklist, Flagship Base #1 (Thembisa) CapEx budget & rate card. |

---

## 📚 MVP Curriculum & Grading Rubrics

The MVP focuses on 5 core pilot courses spanning the three tiers:

*   **Freemium Tier:** *Introduction to Agriculture* & *Introduction to Soil Science*
*   **Basic Tier:** *Spinach Production* & *Compost Production and Organic Fertilisation*
*   **Premium Tier:** *Agricultural Business Planning and Financial Management*

### Example Grading Contract (Spinach Production)

Facilitators verify observable standards against a 100-point rubric.

```json
{
  "slug": "spinach-production",
  "title": "Spinach Production",
  "tier": "BASIC",
  "certificate_type": "ASSESSED_PRACTICAL_COMPETENCY",
  "pass_threshold_score": 70,
  "base_eligibility_threshold_score": 80,
  "compliance_disclaimer": "Attests to facilitator-verified practical competency; not a nationally accredited NQF qualification.",
  "lessons": [
    { "order": 1, "title": "Site Selection & Soil Bed Preparation", "summary": "..." }
  ],
  "rubric_criteria": [
    { "criterion_id": "soil_prep", "label": "Soil & Bed Preparation", "max_points": 25, "observable_standard": "Clear bed borders, weed-free soil, visible organic mulch." },
    { "criterion_id": "plant_spacing", "label": "Crop Spacing & Stand Density", "max_points": 25, "observable_standard": "Even row spacing without overcrowding." },
    { "criterion_id": "crop_health", "label": "Crop Health & Maintenance", "max_points": 25, "observable_standard": "Healthy foliage with minimal pest or nutrient stress." },
    { "criterion_id": "harvest_technique", "label": "Proper Harvest Technique", "max_points": 25, "observable_standard": "Video demonstrates outer-leaf harvest leaving crown intact." }
  ]
}
```

---

## 🛠️ Getting Started (Development)

*(This section will be updated by Azaria as the backend is deployed.)*

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/your-org/pulabase.git
    cd pulabase
    ```
2.  **Install dependencies:**
    ```bash
    # Frontend (Eunatia)
    cd client && npm install

    # Backend (Azaria)
    cd ../server && npm install
    ```
3.  **Environment Setup:**
    Copy `.env.example` to `.env` and configure your database and cloud storage (S3/GCS) credentials.
4.  **Seed the Database:**
    Run the provided seed script to populate the 5 pilot courses and rubrics.
5.  **Run Locally:**
    ```bash
    npm run dev
    ```

---

## 📈 Measuring Success

True success is measured by economic productivity, tracked through:
*   **Youth Empowerment:** Accessible practical education, employable enterprise skills, self-employment pathways.
*   **Food Security:** Higher household yields, practical agronomy literacy, community food-sharing hubs.
*   **Local Economy:** Merit-based township retail stalls, crowdsourced local driver delivery, circular neighborhood food trade.

**Key Indicators:** Enrolments • Verified Skills • Incubation Stalls • Local Driver Trips • Household Food Savings

---

## 💰 The Ask

pulaBase is seeking funding and strategic partners to build, launch, and validate the MVP and Flagship Base #1.

**Funding Allocation:**
*   Platform & merit-verification infrastructure
*   Course production & facilitator training
*   Flagship Base #1 (Thembisa) & pilot rollout

---

**Teach people to produce. Equip them to earn. Connect communities to local economies.**

