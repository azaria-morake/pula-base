'use client';

import Link from 'next/link';
import { useMemo, useState } from 'react';
import { ArrowUpRight, Search } from 'lucide-react';
import { CourseCard } from '@/components/dashboard-learner/course-card';
import { useLearner } from '@/components/layout/learner-context';
import type { CourseTier } from '@/lib/types';

const filters: (CourseTier | 'All')[] = ['All', 'Freemium', 'Basic', 'Premium'];

export default function CataloguePage() {
  const { courses } = useLearner();
  const [tier, setTier] = useState<CourseTier | 'All'>('All');
  const [query, setQuery] = useState('');

  const visible = useMemo(
    () =>
      courses.filter(
        (course) =>
          (tier === 'All' || course.tier === tier) &&
          `${course.title} ${course.tags.join(' ')}`
            .toLowerCase()
            .includes(query.toLowerCase())
      ),
    [courses, tier, query]
  );

  return (
    <>
      <div className="view-heading">
        <div>
          <span className="eyebrow">Keep growing</span>
          <h2>Course catalogue</h2>
          <p>Explore practical skills and learning paths for your next step.</p>
        </div>
        <div className="catalogue-count">
          <b>{courses.length}</b>
          <span>courses available</span>
        </div>
      </div>

      <div className="catalogue-tools">
        <div className="filter-pills">
          {filters.map((filter) => (
            <button
              key={filter}
              onClick={() => setTier(filter)}
              className={`filter-pill ${
                tier === filter ? 'filter-pill-active' : ''
              }`}
            >
              {filter === 'All' ? 'All courses' : filter}
            </button>
          ))}
        </div>
        <label className="search-field">
          <Search size={18} />
          <input
            value={query}
            onChange={(event) => setQuery(event.target.value)}
            placeholder="Find a course"
          />
        </label>
      </div>

      <div className="course-grid catalogue-grid">
        {visible.map((course) => (
          <div key={course.id}>
            <CourseCard course={course} />
            <Link
              className="catalogue-link"
              href={`/dashboard/learner/courses/${course.slug}`}
            >
              View course <ArrowUpRight size={14} />
            </Link>
          </div>
        ))}
      </div>
    </>
  );
}
