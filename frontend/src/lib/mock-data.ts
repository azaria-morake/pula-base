import type { Assignment, Certificate, Course, Funder } from './types';

export const courses: Course[] = [
  { id: 'spinach', slug: 'spinach-production', title: 'Spinach Production', tier: 'Basic', track: 'Practical', image: 'https://images.unsplash.com/photo-1576045057995-568f588f82fb?auto=format&fit=crop&w=1000&q=85', tags: ['Site Prep', 'Continuous Harvesting'], progress: 60, updated: 'Edited 2h ago', action: 'View Uploaded Proof', detail: 'Step 3 of 5 · Reviewing harvest evidence', review: true },
  { id: 'compost', slug: 'compost-production', title: 'Compost Production & Organic Fertilisation', tier: 'Basic', track: 'Practical', image: 'https://images.unsplash.com/photo-1589923188900-85dae523342b?auto=format&fit=crop&w=1000&q=85', tags: ['Organic Waste', 'Soil Health'], progress: 20, updated: 'Edited 1 day ago', action: 'Resume Draft', detail: 'Continue: Material Mixing (Lesson 3)' },
  { id: 'tenure', slug: 'land-ownership-tenure', title: 'Understanding Land Ownership & Tenure', tier: 'Freemium', track: 'Foundational', image: 'https://images.unsplash.com/photo-1500382017468-9049fed747ef?auto=format&fit=crop&w=1000&q=85', tags: ['Land Rights', 'Leasing'], progress: 100, updated: 'Edited 3 days ago', action: 'View Certificate', detail: 'All lessons complete', verified: true },
  { id: 'business', slug: 'agricultural-business-planning', title: 'Agricultural Business Planning', tier: 'Premium', track: 'Business', image: 'https://images.unsplash.com/photo-1497250681960-ef046c08a56e?auto=format&fit=crop&w=1000&q=85', tags: ['Business Model', 'Market Access'], progress: 0, updated: 'Not started', action: 'Explore Course', detail: 'Build your farm business plan' },
  { id: 'intro', slug: 'introduction-to-agriculture', title: 'Intro to Agriculture', tier: 'Freemium', track: 'Foundational', image: 'https://images.unsplash.com/photo-1500937386664-56d1dfef3854?auto=format&fit=crop&w=1000&q=85', tags: ['Getting Started', 'Growing'], progress: 100, updated: 'Completed', action: 'View Certificate', detail: 'Course completed', verified: true },
];

export const assignments: Assignment[] = [
  { id: 'A-1042', course: 'Spinach Production', lesson: 'Harvest quality check', status: 'Under review', due: 'Submitted today', description: 'Upload a clear photo of your latest spinach harvest and the weighing scale.' },
  { id: 'A-1038', course: 'Compost Production', lesson: 'Prepare your compost bay', status: 'Needs proof', due: 'Due in 3 days', description: 'Show your compost bay before adding the first layer of organic material.' },
  { id: 'A-1021', course: 'Spinach Production', lesson: 'Seedling establishment', status: 'Approved', due: 'Approved 18 Nov', description: 'Evidence accepted by your facilitator.' },
];

export const certificates: Certificate[] = [
  { id: 'PB-2025-1048', title: 'Introduction to Agriculture', issued: '12 November 2025', hash: 'pb7f2d9a1048', score: 96 },
  { id: 'PB-2025-0981', title: 'Understanding Land Ownership & Tenure', issued: '3 October 2025', hash: 'pb3c8a1e0981', score: 100 },
];

export const funders: Funder[] = [
  { name: 'OneSEDFA', description: 'Small enterprise development readiness', progress: 60, items: [{ label: 'South African ID or permit', complete: true }, { label: 'Business plan', complete: true }, { label: 'Proof of address', complete: false }, { label: 'Recent bank confirmation', complete: false }] },
  { name: 'NYDA', description: 'Youth business support', progress: 75, items: [{ label: 'Age eligibility confirmed', complete: true }, { label: 'Training certificate', complete: true }, { label: 'Business concept note', complete: true }, { label: 'Proof of residence', complete: false }] },
  { name: 'GEP', description: 'Gauteng enterprise support', progress: 50, items: [{ label: 'Gauteng residency', complete: true }, { label: 'Business registration', complete: false }, { label: 'Cost quotations', complete: false }, { label: 'Business bank account', complete: true }] },
  { name: 'COA', description: 'Certificate of Acceptability', progress: 33, items: [{ label: 'Food premises identified', complete: true }, { label: 'Water quality report', complete: false }, { label: 'Application form', complete: false }] },
];
