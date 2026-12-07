import type {
  Assignment,
  Certificate,
  Course,
  CourseDetail,
  CourseTier,
  CourseTrack,
  EligibilityData,
  Funder,
  LearnerIdentity,
  PublicVerification,
} from './types';

const TOKEN_STORAGE_KEY = 'pulabase_access_token';
const DEFAULT_COVER =
  'https://images.unsplash.com/photo-1500382017468-9049fed747ef?auto=format&fit=crop&w=1000&q=85';

function getApiBase(): string {
  if (typeof window === 'undefined') {
    const origin = process.env.BACKEND_INTERNAL_URL || 'http://127.0.0.1:8002';
    return process.env.NEXT_PUBLIC_API_URL || `${origin.replace(/\/$/, '')}/api/v1`;
  }
  return (process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8002/api/v1').replace(/\/$/, '');
}

export function getStoredToken(): string | null {
  if (typeof window === 'undefined') return null;
  return window.localStorage.getItem(TOKEN_STORAGE_KEY);
}

export function setStoredToken(token: string): void {
  if (typeof window === 'undefined') return;
  window.localStorage.setItem(TOKEN_STORAGE_KEY, token);
}

export function clearStoredToken(): void {
  if (typeof window === 'undefined') return;
  window.localStorage.removeItem(TOKEN_STORAGE_KEY);
}

let inflightDemoAuth: Promise<string | null> | null = null;

export async function ensureLearnerToken(forceRefresh = false): Promise<string | null> {
  if (typeof window === 'undefined') return null;
  const existing = getStoredToken();
  if (existing && !forceRefresh) return existing;
  if (inflightDemoAuth) return inflightDemoAuth;

  inflightDemoAuth = fetch(`${getApiBase()}/auth/demo`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
  })
    .then(async (res) => {
      if (!res.ok) return null;
      const data = (await res.json()) as { access_token?: string };
      if (data.access_token) {
        setStoredToken(data.access_token);
        return data.access_token;
      }
      return null;
    })
    .catch(() => null)
    .finally(() => {
      inflightDemoAuth = null;
    });

  return inflightDemoAuth;
}

async function request<T>(
  path: string,
  init?: RequestInit,
  requireAuth = true
): Promise<T> {
  const headers = new Headers(init?.headers);
  if (!(init?.body instanceof FormData) && !headers.has('Content-Type')) {
    headers.set('Content-Type', 'application/json');
  }

  if (requireAuth && typeof window !== 'undefined') {
    const token = await ensureLearnerToken(false);
    if (token) headers.set('Authorization', `Bearer ${token}`);
  }

  let response = await fetch(`${getApiBase()}${path}`, {
    ...init,
    headers,
    cache: 'no-store',
  });

  if (response.status === 401 && requireAuth && typeof window !== 'undefined') {
    clearStoredToken();
    const freshToken = await ensureLearnerToken(true);
    if (freshToken) {
      headers.set('Authorization', `Bearer ${freshToken}`);
      response = await fetch(`${getApiBase()}${path}`, {
        ...init,
        headers,
        cache: 'no-store',
      });
    }
  }

  if (!response.ok) {
    let detail = `Request failed (${response.status})`;
    try {
      const errJson = (await response.json()) as { detail?: string };
      if (errJson.detail) detail = errJson.detail;
    } catch {
      // ignore non-json error body
    }
    throw new Error(detail);
  }
  return response.json() as Promise<T>;
}

function mapTier(raw: string): CourseTier {
  const upper = raw.toUpperCase();
  if (upper === 'FREEMIUM') return 'Freemium';
  if (upper === 'PREMIUM') return 'Premium';
  return 'Basic';
}

function mapTrack(raw: string): CourseTrack {
  const lower = raw.toLowerCase();
  if (lower.includes('foundational')) return 'Foundational';
  if (lower.includes('enterprise') || lower.includes('business')) return 'Business';
  return 'Practical';
}

function formatRelativeTime(iso?: string | null, enrolled = false, progress = 0): string {
  if (!enrolled || progress === 0) return 'Not started';
  if (!iso) return 'Updated recently';
  const diffMs = Date.now() - new Date(iso).getTime();
  const hours = Math.max(1, Math.floor(diffMs / 3_600_000));
  if (hours < 24) return `Edited ${hours}h ago`;
  const days = Math.floor(hours / 24);
  if (days === 1) return 'Edited 1 day ago';
  if (days < 14) return `Edited ${days} days ago`;
  return 'Completed';
}

function formatActionLabel(status?: string | null, progress = 0, enrolled = false): string {
  if (status === 'VERIFIED') return 'View Certificate';
  if (status === 'PENDING_REVIEW') return 'View Uploaded Proof';
  if (enrolled && progress > 0) return 'Resume Draft';
  if (enrolled) return 'Start Lesson 1';
  return 'Explore Course';
}

type ApiCourseSummary = {
  id: string;
  slug: string;
  title: string;
  tier: string;
  category_label: string;
  cover_image_url?: string | null;
  tags: string[];
  compliance_disclaimer: string;
  pass_threshold: number;
  base_threshold: number;
  lesson_count: number;
  rubric_count: number;
  enrolment?: {
    id: string;
    progress_percent: number;
    current_step_label: string;
    status: string;
    updated_at: string;
  } | null;
};

function adaptCourseSummary(raw: ApiCourseSummary, certHash?: string | null): Course {
  const enr = raw.enrolment;
  const status = enr?.status ?? null;
  const progress = enr?.progress_percent ?? 0;
  const enrolled = Boolean(enr);

  return {
    id: raw.slug,
    slug: raw.slug,
    title: raw.title,
    tier: mapTier(raw.tier),
    track: mapTrack(raw.category_label),
    image: raw.cover_image_url || DEFAULT_COVER,
    tags: raw.tags || [],
    progress,
    updated: formatRelativeTime(enr?.updated_at, enrolled, progress),
    action: formatActionLabel(status, progress, enrolled),
    detail: enr?.current_step_label || `${raw.lesson_count} practical lessons`,
    verified: status === 'VERIFIED',
    review: status === 'PENDING_REVIEW',
    enrolled,
    certificateHash: certHash ?? null,
  };
}

function parseTargetHub(targetHub: string): { name: string; badge: string } {
  const match = targetHub.match(/^(.*?)\s*\((.*?)\)\s*$/);
  if (!match) return { name: targetHub, badge: 'Active' };
  const rawBadge = match[2].trim();
  const formattedBadge = rawBadge.charAt(0).toUpperCase() + rawBadge.slice(1);
  return { name: match[1].trim(), badge: formattedBadge };
}

export function formatIssuedDate(iso: string): string {
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return iso;
  return d.toLocaleDateString('en-ZA', {
    day: 'numeric',
    month: 'long',
    year: 'numeric',
  });
}

export const learnerApi = {
  async login(email: string, password: string) {
    const res = await request<{
      access_token: string;
      user: { id: string; full_name: string; initials: string; email: string; role: string };
    }>(
      '/auth/login',
      { method: 'POST', body: JSON.stringify({ email, password }) },
      false
    );
    setStoredToken(res.access_token);
    return res;
  },

  async register(payload: {
    full_name: string;
    email: string;
    password: string;
    phone?: string;
    hub_zone?: string;
  }) {
    const res = await request<{
      access_token: string;
      user: { id: string; full_name: string; initials: string; email: string; role: string };
    }>(
      '/auth/register',
      { method: 'POST', body: JSON.stringify(payload) },
      false
    );
    setStoredToken(res.access_token);
    return res;
  },

  async dashboard(): Promise<{
    learner: LearnerIdentity;
    enrolledSlugs: string[];
    certBySlug: Record<string, string>;
  }> {
    const data = await request<{
      learner: {
        id: string;
        full_name: string;
        initials: string;
        email: string;
        learner_status_badge: string;
        hub_zone: string;
        rolling_merit_score: number;
        incubation_eligible: boolean;
        target_hub: string;
      };
      kpis: {
        merit_status_label: string;
      };
      in_progress_count: number;
      sidebar_active_courses: { slug: string }[];
      course_progress_cards: { slug: string; certificate_hash?: string | null }[];
    }>('/learner/dashboard');

    const hubParts = parseTargetHub(data.learner.target_hub);
    const certBySlug: Record<string, string> = {};
    for (const card of data.course_progress_cards) {
      if (card.certificate_hash) certBySlug[card.slug] = card.certificate_hash;
    }

    return {
      learner: {
        id: data.learner.id,
        full_name: data.learner.full_name,
        initials: data.learner.initials,
        email: data.learner.email,
        learner_status_badge: data.learner.learner_status_badge,
        hub_zone: data.learner.hub_zone,
        rolling_merit_score: Math.round(data.learner.rolling_merit_score),
        merit_status_label: data.kpis.merit_status_label,
        incubation_eligible: data.learner.incubation_eligible,
        target_hub: data.learner.target_hub,
        target_hub_name: hubParts.name,
        target_hub_badge: hubParts.badge,
        in_progress_count: data.in_progress_count,
      },
      enrolledSlugs: data.sidebar_active_courses.map((s) => s.slug),
      certBySlug,
    };
  },

  async courses(certBySlug: Record<string, string> = {}): Promise<Course[]> {
    const list = await request<ApiCourseSummary[]>('/courses');
    return list.map((item) => adaptCourseSummary(item, certBySlug[item.slug]));
  },

  async courseBySlug(slug: string): Promise<CourseDetail> {
    const raw = await request<
      ApiCourseSummary & {
        lessons: CourseDetail['lessons'];
        rubric_criteria: CourseDetail['rubric_criteria'];
      }
    >(`/courses/${encodeURIComponent(slug)}`);
    return {
      ...adaptCourseSummary(raw),
      compliance_disclaimer: raw.compliance_disclaimer,
      pass_threshold: raw.pass_threshold,
      base_threshold: raw.base_threshold,
      lessons: raw.lessons || [],
      rubric_criteria: raw.rubric_criteria || [],
    };
  },

  enrolCourse: (slug: string) =>
    request<{
      enrolment_id: string;
      course_slug: string;
      progress_percent: number;
      status: string;
    }>(`/courses/${encodeURIComponent(slug)}/enrol`, { method: 'POST' }),

  assignments: () => request<Assignment[]>('/learner/assignments'),

  funderReadiness: () => request<Funder[]>('/learner/funder-readiness'),

  saveFunderReadiness: (funders: Funder[]) =>
    request<Funder[]>('/learner/funder-readiness', {
      method: 'PUT',
      body: JSON.stringify(funders),
    }),

  eligibility: () => request<EligibilityData>('/learner/eligibility'),

  async portfolio(): Promise<Certificate[]> {
    const rows = await request<
      {
        certificate_id: string;
        verification_hash: string;
        course_slug: string;
        course_title: string;
        total_score: number | null;
        issued_at: string;
        incubation_eligible: boolean;
        compliance_disclaimer: string;
      }[]
    >('/learner/portfolio');

    return rows.map((row) => ({
      id: row.verification_hash,
      title: row.course_title,
      issued: formatIssuedDate(row.issued_at),
      hash: row.verification_hash,
      score: row.total_score ?? 100,
      course_slug: row.course_slug,
      compliance_disclaimer: row.compliance_disclaimer,
      incubation_eligible: row.incubation_eligible,
    }));
  },

  async uploadProof(formData: FormData) {
    return request<{
      uploaded: boolean;
      submission_id: string;
      course_slug: string;
      course_title: string;
      status: string;
      public_url: string;
    }>('/learner/proof', {
      method: 'POST',
      body: formData,
    });
  },

  async verifyCertificate(hash: string): Promise<PublicVerification | null> {
    try {
      return await request<PublicVerification>(
        `/verify/${encodeURIComponent(hash)}`,
        undefined,
        false
      );
    } catch {
      return null;
    }
  },
};
