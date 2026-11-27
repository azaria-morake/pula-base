# Task: Build the pulaBase Learner Dashboard Frontend (MVP)

## 1. Reference Inputs & Scope Guardrails
- **Visual & Layout Reference:** Replicate the exact visual design, typography, spacing, color palette (warm off-white/stone background, forest green primary accents, terracotta/ochre highlights, crisp light borders), and component hierarchy shown in the attached Learner Dashboard UI screenshot.
- **Architecture & File Structure Reference:** Read `/ui/frontend-structure.md` in the repository and follow its folder conventions, component boundaries, and API client patterns.
- **STRICT SCOPE EXCLUSION:** Ignore all Facilitator and Operations/Admin routes, components, and views (e.g., `/dashboard/ops/*` and `components/dashboard-ops/*`) in `/ui/frontend-structure.md` for now. Do NOT scaffold or build any Facilitator or Admin screens until a separate UI reference is provided. Focus 100% of this build on the **Learner Experience** (`(public)` and `dashboard/learner/*`).

## 2. Core UI & Functional Requirements (Match Attached Screenshot)
Build a responsive, mobile-first Next.js (App Router) + TypeScript + Tailwind CSS frontend implementing the Learner Dashboard shown in the reference image[cite: 11]:

1. **Dual-Rail Left Navigation Sidebar:**
   - **Outer Icon Rail:** Brand emblem at top, quick-nav icons (Dashboard, Search, Activity, Analytics, Submissions, Profile, Certificates) in the middle, and Help/Settings icons pinned at the bottom[cite: 11].
   - **Inner Contextual Sidebar:**
     - `pulaBase` wordmark (`pula` in green, `Base` in terracotta)[cite: 11].
     - Collapsible **Agricultural Skills** menu: `My Dashboard` (active green pill), `Tiered Catalogue`, `Field Uploads`, `QR Portfolios`, and `Resource Hub`[cite: 11].
     - **ACTIVE COURSES** quick-progress list showing enrolled courses (`Intro to Agriculture` 100% check, `Spinach Production` 60% ring, `Compost Production` 20% ring, `Agricultural Business Planning` 0% ring)[cite: 11].
     - Bottom promo card (`Get Base-Eligible!` with illustration and `Explore Bases` CTA button)[cite: 11].

2. **Top Header & Sub-Navigation:**
   - Learner identity header (`Thabo Molefe`, initials avatar, `Status: Basic Learner` badge)[cite: 11].
   - Primary action buttons on the top right: `Upload Proof` (secondary outlined button) and `Next Lesson ->` (primary forest green button)[cite: 11].
   - Horizontal tab bar: `Dashboard` (active underline), `My Courses`, `Practical Assignments`, `Merit & Hub Eligibility`, and `Funder Checklist`[cite: 11].
   - Filter bar: `Zone: Thembisa` dropdown and `Show: In Progress` dropdown[cite: 11].

3. **KPI Summary Cards (3-Column Row):**
   - **Card 1:** `Rolling Merit Score` — `82%` with `High/Green` status text and info tooltip icon[cite: 11].
   - **Card 2:** `Incubation Eligible` — `YES` with green `Check` pill badge and info tooltip icon[cite: 11].
   - **Card 3:** `Target Hub` — `Thembisa Base (waitlist)` with info tooltip icon[cite: 11].

4. **Course Progress Grid (`3 courses in progress` + Search bar):**
   - Render a 3-column responsive card grid matching the visual style in the screenshot[cite: 11]:
     - **Card 1 (`Spinach Production`):** Top-left `BASIC • Practical` badge, agricultural field cover image, skill tags (`Site Prep`, `Continuous Harvesting`), `60% Complete` + `Pending Facilitator Review` pill, progress bar, `Step 3 of 5 • Reviewing Harvest Evidence`, and footer (`Edited 2h ago • View Uploaded Proof`)[cite: 11].
     - **Card 2 (`Compost Production & Organic Fertilisation`):** `BASIC • Practical` badge, compost cross-section illustration/photo, tags (`Organic Waste`, `Soil Health`), `20% Complete`, progress bar, `-> Continue: Material Mixing (Lesson 3)`, and footer (`Edited 1 day ago • Resume Draft`)[cite: 11].
     - **Card 3 (`Understanding Land Ownership & Tenure`):** `FREEMIUM • Foundational` badge, farmland aerial photo, tags (`Land Rights`, `Leasing`), `100% Complete` + `VERIFIED` check badge, full green progress bar, and footer (`Edited 3 days ago • View Certificate`)[cite: 11].

5. **Supporting Learner Sub-Views (Tabbed / Routed):**
   - Wire up interactive views for `Tiered Catalogue` (Freemium, Basic, Premium), `Practical Assignments` (client-side image compression + field proof upload modal/drawer), `QR Portfolios` (verifiable certificate modal/page), and `Funder Checklist` (OneSEDFA, NYDA, GEP, and COA readiness tracker), backed by clean typed mock data matching the FastAPI schema in `/ui/frontend-structure.md` so it swaps seamlessly to live API calls.

## 3. Execution Steps
1. Inspect `/ui/frontend-structure.md` and existing project config (`package.json`, `tailwind.config.*`).
2. Create the shared `DashboardShell` (configured strictly for the Learner role), reusable UI primitives, and typed mock data layer.
3. Build the Learner Dashboard view first so it matches the attached screenshot pixel-for-pixel, then connect the secondary learner tabs (`Tiered Catalogue`, `Field Uploads`, `QR Portfolios`, `Funder Checklist`).
4. Verify TypeScript compilation (`npm run build` / `tsc --noEmit`) and responsive layout behavior before finishing.
