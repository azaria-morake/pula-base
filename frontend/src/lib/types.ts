export type CourseTier = 'Freemium' | 'Basic' | 'Premium';
export type CourseTrack = 'Practical' | 'Foundational' | 'Business';

export type Course = {
  id: string;
  slug: string;
  title: string;
  tier: CourseTier;
  track: CourseTrack;
  image: string;
  tags: string[];
  progress: number;
  updated: string;
  action: string;
  detail: string;
  verified?: boolean;
  review?: boolean;
  enrolled?: boolean;
  certificateHash?: string | null;
};

export type CourseLesson = {
  id: string;
  order_index: number;
  title: string;
  content_markdown: string;
  video_url?: string | null;
};

export type CourseRubricCriterion = {
  id: string;
  criterion_code: string;
  label: string;
  max_points: number;
  observable_standard: string;
};

export type CourseDetail = Course & {
  compliance_disclaimer: string;
  pass_threshold: number;
  base_threshold: number;
  lessons: CourseLesson[];
  rubric_criteria: CourseRubricCriterion[];
};

export type Assignment = {
  id: string;
  course: string;
  course_slug?: string;
  lesson: string;
  status: 'Needs proof' | 'Under review' | 'Approved';
  due: string;
  description: string;
  feedback_notes?: string | null;
  media_urls?: string[];
};

export type Certificate = {
  id: string;
  title: string;
  issued: string;
  hash: string;
  score: number;
  course_slug?: string;
  compliance_disclaimer?: string;
  incubation_eligible?: boolean;
};

export type Funder = {
  name: string;
  description: string;
  progress: number;
  items: { label: string; complete: boolean }[];
};

export type LearnerIdentity = {
  id: string;
  full_name: string;
  initials: string;
  email: string;
  learner_status_badge: string;
  hub_zone: string;
  rolling_merit_score: number;
  merit_status_label: string;
  incubation_eligible: boolean;
  target_hub: string;
  target_hub_name: string;
  target_hub_badge: string;
  in_progress_count: number;
};

export type EligibilityBase = {
  name: string;
  status_tag: string;
  featured: boolean;
  description: string;
  next_intake?: string | null;
  readiness_summary?: string | null;
  current_status?: string | null;
};

export type EligibilityData = {
  learner_status_badge: string;
  rolling_merit_score: number;
  merit_band: string;
  incubation_eligible: boolean;
  skills_in_progress: number;
  hub_zone: string;
  bases: EligibilityBase[];
};

export type PublicVerification = {
  verified: boolean;
  verification_hash: string;
  learner_name: string;
  hub_zone: string;
  course_title: string;
  course_slug: string;
  course_tier: string;
  score: number | null;
  rolling_merit_score: number;
  issued_at: string;
  incubation_eligible: boolean;
  compliance_disclaimer: string;
};
