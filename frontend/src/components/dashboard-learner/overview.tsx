'use client';

import { useMemo, useState } from 'react';
import { ChevronDown, Info, Search } from 'lucide-react';
import { courses } from '@/lib/mock-data';
import { CourseCard } from './course-card';

export function Overview() {
  const [query, setQuery] = useState('');
  const [show, setShow] = useState('In Progress');
  const visible = useMemo(() => courses.filter((course) => show === 'All Courses' || ['spinach','compost','tenure'].includes(course.id)).filter((course) => {
    const matches = `${course.title} ${course.tags.join(' ')}`.toLowerCase().includes(query.toLowerCase());
    const status = show === 'All Courses' || (show === 'In Progress' ? course.progress > 0 : course.progress === 100);
    return matches && status;
  }), [query, show]);
  return <>
    <div className="filter-row"><button className="select-button">Zone: <b>Thembisa</b><ChevronDown size={15}/></button><label className="select-button">Show: <select value={show} onChange={(event) => setShow(event.target.value)}><option>In Progress</option><option>Completed</option><option>All Courses</option></select><ChevronDown size={15}/></label></div>
    <section className="kpi-grid" aria-label="Learner summary"><article className="kpi-card"><div className="kpi-label">Rolling Merit Score <Info size={15}/></div><div className="kpi-value-row"><strong>82%</strong><span className="merit-high">High / Green</span></div><div className="kpi-meter"><span/></div></article><article className="kpi-card"><div className="kpi-label">Incubation Eligible <Info size={15}/></div><div className="kpi-value-row"><strong>YES</strong><span className="eligible-pill">✓ Check</span></div><small className="kpi-note">You meet the learner readiness threshold</small></article><article className="kpi-card"><div className="kpi-label">Target Hub <Info size={15}/></div><div className="kpi-value-row hub-value"><strong>Thembisa Base</strong><span className="waitlist">Waitlist</span></div><small className="kpi-note">Your local incubation hub</small></article></section>
    <section className="course-section"><div className="course-section-heading"><div><span className="eyebrow">Your learning journey</span><h2>{show === 'In Progress' ? '3 courses in progress' : `${visible.length} ${show.toLowerCase()}`}</h2></div><label className="search-field"><Search size={18}/><input value={query} onChange={(event) => setQuery(event.target.value)} placeholder="Search your courses..." aria-label="Search courses"/><kbd>⌘ K</kbd></label></div><div className="course-grid">{visible.map((course) => <CourseCard key={course.id} course={course}/>)}</div>{visible.length === 0 && <div className="empty-state">No courses match that search. Try another course or skill.</div>}</section>
  </>;
}
