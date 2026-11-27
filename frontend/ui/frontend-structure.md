pulabase-mvp/
└── frontend/                            # Next.js (App Router) + TypeScript + Tailwind
    ├── public/
    │   ├── icons/                       # PWA icons & pulaBase brand assets
    │   └── manifest.json                # Mobile-first installable manifest
    │
    └── src/
        ├── app/
        │   ├── (public)/                # Public Routes
        │   │   ├── page.tsx             # Landing page (Platform + Incubation Bases)
        │   │   ├── login/page.tsx       # Role-aware login (routes to Dashboard 1 or 2)
        │   │   └── verify/[hash]/page.tsx # Public QR certificate & Base-eligibility check
        │   │
        │   ├── dashboard/
        │   │   ├── learner/             # DASHBOARD 1: Learner Workspace
        │   │   │   ├── page.tsx         # Overview: Progress, Merit Score, Base Badge & Checklist
        │   │   │   ├── courses/page.tsx # Tiered course catalogue (Freemium / Basic / Premium)
        │   │   │   ├── courses/[slug]/page.tsx # Lesson viewer + field proof upload form
        │   │   │   └── portfolio/page.tsx # Downloadable/shareable QR certificates
        │   │   │
        │   │   └── ops/                 # DASHBOARD 2: Facilitator & Hub Admin Workspace
        │   │       ├── page.tsx         # Ops Overview: Pending reviews, pass rates, Base queue
        │   │       ├── queue/page.tsx   # Side-by-side media viewer + rubric grading console
        │   │       ├── courses/page.tsx # Course & rubric management view
        │   │       └── hubs/page.tsx    # Top achievers & Thembisa Base stall allocation list
        │   │
        ├── components/
        │   ├── ui/                      # Shared buttons, cards, modals, status pills
        │   ├── dashboard-learner/       # MeritGauge, BaseEligibleBanner, FunderChecklistCard
        │   ├── dashboard-ops/           # RubricGraderPanel, SubmissionMediaViewer, HubRosterTable
        │   ├── upload/                  # FieldProofDropzone (client-side WebP compression)
        │   └── layout/                  # DashboardShell (switches sidebar for Learner vs Ops)
        │
        └── lib/
            ├── api.ts                   # Typed fetch client pointing to FastAPI (/api/v1)
            └── compress.ts              # Client-side image/video compression before upload