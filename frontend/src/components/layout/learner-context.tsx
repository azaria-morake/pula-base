'use client';

import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
} from 'react';
import { clearStoredToken, learnerApi } from '@/lib/api';
import {
  assignments as fallbackAssignments,
  certificates as fallbackCertificates,
  courses as fallbackCourses,
  funders as fallbackFunders,
} from '@/lib/mock-data';
import type {
  Assignment,
  Certificate,
  Course,
  EligibilityData,
  Funder,
  LearnerIdentity,
} from '@/lib/types';

const DEFAULT_LEARNER: LearnerIdentity = {
  id: 'demo-thabo',
  full_name: 'Thabo Molefe',
  initials: 'TM',
  email: 'thabo@pulabase.co.za',
  learner_status_badge: 'Basic Learner',
  hub_zone: 'Thembisa',
  rolling_merit_score: 82,
  merit_status_label: 'High / Green',
  incubation_eligible: true,
  target_hub: 'Thembisa Base (waitlist)',
  target_hub_name: 'Thembisa Base',
  target_hub_badge: 'Waitlist',
  in_progress_count: 3,
};

const DEFAULT_ELIGIBILITY: EligibilityData = {
  learner_status_badge: 'Basic Learner',
  rolling_merit_score: 82,
  merit_band: 'High / Green',
  incubation_eligible: true,
  skills_in_progress: 3,
  hub_zone: 'Thembisa',
  bases: [
    {
      name: 'Thembisa Base',
      status_tag: 'Waitlist open',
      featured: true,
      description:
        'Hands-on support for local growers, from growing space to market access.',
      next_intake: 'February 2027',
      readiness_summary: 'Eligible · 82 merit points',
    },
    {
      name: 'Johannesburg East',
      status_tag: 'Coming soon',
      featured: false,
      description:
        'New growing and enterprise support location planned for your region.',
      current_status: 'Planning stage',
    },
  ],
};

type LearnerContextValue = {
  learner: LearnerIdentity;
  courses: Course[];
  sidebarCourses: Course[];
  assignments: Assignment[];
  certificates: Certificate[];
  funders: Funder[];
  eligibility: EligibilityData;
  loading: boolean;
  refresh: () => Promise<void>;
  updateFunders: (next: Funder[]) => Promise<void>;
  signOut: () => void;
};

const LearnerContext = createContext<LearnerContextValue | null>(null);

const SIDEBAR_PRIORITY = [
  'intro-to-agriculture',
  'introduction-to-agriculture',
  'spinach-production',
  'compost-production-organic-fertilisation',
  'compost-production',
  'agricultural-business-planning',
];

export function LearnerProvider({ children }: { children: React.ReactNode }) {
  const [learner, setLearner] = useState<LearnerIdentity>(DEFAULT_LEARNER);
  const [courses, setCourses] = useState<Course[]>(fallbackCourses);
  const [enrolledSlugs, setEnrolledSlugs] = useState<string[]>([
    'intro-to-agriculture',
    'spinach-production',
    'compost-production-organic-fertilisation',
    'understanding-land-ownership-tenure',
    'agricultural-business-planning',
  ]);
  const [assignments, setAssignments] =
    useState<Assignment[]>(fallbackAssignments);
  const [certificates, setCertificates] =
    useState<Certificate[]>(fallbackCertificates);
  const [funders, setFunders] = useState<Funder[]>(fallbackFunders);
  const [eligibility, setEligibility] =
    useState<EligibilityData>(DEFAULT_ELIGIBILITY);
  const [loading, setLoading] = useState<boolean>(true);

  const refresh = useCallback(async () => {
    try {
      const dash = await learnerApi.dashboard();
      const [
        liveCourses,
        liveAssignments,
        liveCerts,
        liveFunders,
        liveEligibility,
      ] = await Promise.all([
        learnerApi.courses(dash.certBySlug),
        learnerApi.assignments(),
        learnerApi.portfolio(),
        learnerApi.funderReadiness(),
        learnerApi.eligibility(),
      ]);

      setLearner(dash.learner);
      setEnrolledSlugs(dash.enrolledSlugs);
      setCourses(liveCourses);
      setAssignments(liveAssignments);
      setCertificates(liveCerts);
      setFunders(liveFunders);
      setEligibility(liveEligibility);
    } catch {
      // Keep fallback data if backend server is unreachable
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void refresh();
  }, [refresh]);

  const updateFunders = useCallback(async (next: Funder[]) => {
    setFunders(next);
    try {
      const saved = await learnerApi.saveFunderReadiness(next);
      setFunders(saved);
    } catch {
      // Optimistic local state preserved if offline
    }
  }, []);

  const signOut = useCallback(() => {
    clearStoredToken();
    window.location.href = '/login';
  }, []);

  const sidebarCourses = useMemo(() => {
    const enrolled = courses.filter(
      (c) => c.enrolled || enrolledSlugs.includes(c.slug)
    );
    const list = enrolled.length > 0 ? enrolled : courses.slice(0, 4);
    return [...list]
      .filter((c) => !c.slug.includes('tenure') || list.length <= 4)
      .sort((a, b) => {
        const ia = SIDEBAR_PRIORITY.indexOf(a.slug);
        const ib = SIDEBAR_PRIORITY.indexOf(b.slug);
        if (ia === -1 && ib === -1) return 0;
        if (ia === -1) return 1;
        if (ib === -1) return -1;
        return ia - ib;
      })
      .slice(0, 4);
  }, [courses, enrolledSlugs]);

  const value = useMemo<LearnerContextValue>(
    () => ({
      learner,
      courses,
      sidebarCourses,
      assignments,
      certificates,
      funders,
      eligibility,
      loading,
      refresh,
      updateFunders,
      signOut,
    }),
    [
      learner,
      courses,
      sidebarCourses,
      assignments,
      certificates,
      funders,
      eligibility,
      loading,
      refresh,
      updateFunders,
      signOut,
    ]
  );

  return (
    <LearnerContext.Provider value={value}>{children}</LearnerContext.Provider>
  );
}

export function useLearner(): LearnerContextValue {
  const ctx = useContext(LearnerContext);
  if (!ctx) {
    throw new Error('useLearner must be used within a LearnerProvider');
  }
  return ctx;
}

