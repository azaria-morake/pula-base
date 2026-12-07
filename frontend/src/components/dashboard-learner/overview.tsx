'use client';

import { useMemo, useState } from 'react';
import { ChevronDown, Info, Search } from 'lucide-react';
import { useLearner } from '@/components/layout/learner-context';
import { CourseCard } from './course-card';

const FEATURED_SLUGS = new Set([
  'spinach-production',
  'compost-production-organic-fertilisation',
  'compost-production',
  'understanding-land-ownership-tenure',
  'land-ownership-tenure',
]);

export function Overview() {
  const { learner, courses } = useLearner();
  const [query, setQuery] = useState('');
  const [show, setShow] = useState('In Progress');

  const visible = useMemo(() => {
    const enrolledActive = courses.filter((c) => c.enrolled && c.progress > 0);
    const useFeaturedSubset =
      show === 'In Progress' &&
      !query.trim() &&
      courses.some((c) => FEATURED_SLUGS.has(c.slug) && c.enrolled);

    return courses
      .filter((course) => {
        if (show === 'All Courses') return true;
        if (show === 'Completed') return course.progress === 100 || Boolean(course.verified);
        if (useFeaturedSubset && enrolledActive.length > 3) {
          return FEATURED_SLUGS.has(course.slug) && course.enrolled;
        }
        return course.enrolled ? course.progress > 0 : false;
      })
      .filter((course) => {
        if (!query.trim()) return true;
        return `${course.title} ${course.tags.join(' ')}`
          .toLowerCase()
          .includes(query.toLowerCase());
      });
  }, [courses, query, show]);

  const inProgressHeadingCount =
    learner.in_progress_count > 0 ? visible.length || learner.in_progress_count : visible.length;

  return (
    <>
      <div className="filter-row">
        <button className="select-button" type="button">
          Zone: <b>{learner.hub_zone}</b>
          <ChevronDown size={15} />
        </button>
        <label className="select-button">
          Show:{' '}
          <select value={show} onChange={(event) => setShow(event.target.value)}>
            <option>In Progress</option>
            <option>Completed</option>
            <option>All Courses</option>
          </select>
          <ChevronDown size={15} />
        </label>
      </div>

      <section className="kpi-grid" aria-label="Learner summary">
        <article className="kpi-card">
          <div className="kpi-label">
            Rolling Merit Score <Info size={15} />
          </div>
          <div className="kpi-value-row">
            <strong>{learner.rolling_merit_score}%</strong>
            <span className="merit-high">{learner.merit_status_label}</span>
          </div>
          <div className="kpi-meter">
            <span
              style={{
                width: `${Math.min(100, Math.max(4, learner.rolling_merit_score))}%`,
              }}
            />
          </div>
        </article>

        <article className="kpi-card">
          <div className="kpi-label">
            Incubation Eligible <Info size={15} />
          </div>
          <div className="kpi-value-row">
            <strong>{learner.incubation_eligible ? 'YES' : 'NOT YET'}</strong>
            <span className="eligible-pill">
              {learner.incubation_eligible ? '✓ Check' : '80% Goal'}
            </span>
          </div>
          <small className="kpi-note">
            {learner.incubation_eligible
              ? 'You meet the learner readiness threshold'
              : 'Complete 2 Basic courses with 80%+ merit'}
          </small>
        </article>

        <article className="kpi-card">
          <div className="kpi-label">
            Target Hub <Info size={15} />
          </div>
          <div className="kpi-value-row hub-value">
            <strong>{learner.target_hub_name}</strong>
            <span className="waitlist">{learner.target_hub_badge}</span>
          </div>
          <small className="kpi-note">Your local incubation hub</small>
        </article>
      </section>

      <section className="course-section">
        <div className="course-section-heading">
          <div>
            <span className="eyebrow">Your learning journey</span>
            <h2>
              {show === 'In Progress'
                ? `${inProgressHeadingCount} courses in progress`
                : `${visible.length} ${show.toLowerCase()}`}
            </h2>
          </div>
          <label className="search-field">
            <Search size={18} />
            <input
              value={query}
              onChange={(event) => setQuery(event.target.value)}
              placeholder="Search your courses..."
              aria-label="Search courses"
            />
            <kbd>⌘ K</kbd>
          </label>
        </div>
        <div className="course-grid">
          {visible.map((course) => (
            <CourseCard key={course.id} course={course} />
          ))}
        </div>
        {visible.length === 0 && (
          <div className="empty-state">
            No courses match that search. Try switching filter to All Courses or explore the Tiered Catalogue.
          </div>
        )}
      </section>
    </>
  );
}
