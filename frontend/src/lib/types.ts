export type CourseTier = 'Freemium' | 'Basic' | 'Premium';
export type Course = { id: string; slug: string; title: string; tier: CourseTier; track: 'Practical' | 'Foundational' | 'Business'; image: string; tags: string[]; progress: number; updated: string; action: string; detail: string; verified?: boolean; review?: boolean };
export type Assignment = { id: string; course: string; lesson: string; status: 'Needs proof' | 'Under review' | 'Approved'; due: string; description: string };
export type Certificate = { id: string; title: string; issued: string; hash: string; score: number };
export type Funder = { name: string; description: string; progress: number; items: { label: string; complete: boolean }[] };
