import type { Assignment, Course, Funder } from './types';

const API_BASE = process.env.NEXT_PUBLIC_API_URL ?? '/api/v1';
async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, { ...init, headers: { 'Content-Type': 'application/json', ...init?.headers } });
  if (!response.ok) throw new Error(`Request failed (${response.status})`);
  return response.json() as Promise<T>;
}
export const learnerApi = {
  courses: () => request<Course[]>('/courses'),
  assignments: () => request<Assignment[]>('/learner/assignments'),
  funderReadiness: () => request<Funder[]>('/learner/funder-readiness'),
  uploadProof: (formData: FormData) => fetch(`${API_BASE}/learner/proof`, { method: 'POST', body: formData }).then(async (r) => { if (!r.ok) throw new Error(`Upload failed (${r.status})`); return r.json(); }),
};
