'use client';

import Link from 'next/link';
import { useEffect, useState } from 'react';
import { ArrowLeft, Check, Play, Sprout, Upload } from 'lucide-react';
import { learnerApi } from '@/lib/api';
import { courses as fallbackCourses } from '@/lib/mock-data';
import { useLearner } from '@/components/layout/learner-context';
import { ProofUpload } from '@/components/upload/proof-upload';
import type { CourseDetail } from '@/lib/types';

export default function CourseDetailPage({
  params,
}: {
  params: { slug: string };
}) {
  const { assignments, refresh } = useLearner();
  const [course, setCourse] = useState<CourseDetail | null>(null);
  const [notFoundErr, setNotFoundErr] = useState(false);
  const [activeLessonIdx, setActiveLessonIdx] = useState(0);
  const [enrolling, setEnrolling] = useState(false);
  const [uploadOpen, setUploadOpen] = useState(false);

  useEffect(() => {
    let active = true;
    learnerApi
      .courseBySlug(params.slug)
      .then((detail) => {
        if (!active) return;
        setCourse(detail);
        const total = detail.lessons.length || 1;
        const completedCount = Math.floor((detail.progress / 100) * total);
        setActiveLessonIdx(Math.min(completedCount, Math.max(0, total - 1)));
      })
      .catch(() => {
        if (!active) return;
        const mock = fallbackCourses.find((c) => c.slug === params.slug);
        if (mock) {
          setCourse({
            ...mock,
            compliance_disclaimer:
              'Attests to facilitator-verified practical competency; not a nationally accredited NQF qualification.',
            pass_threshold: 70,
            base_threshold: 80,
            lessons: [
              { id: '1', order_index: 1, title: 'Getting started', content_markdown: 'Prepare your growing space and tools.' },
              { id: '2', order_index: 2, title: 'Prepare your site', content_markdown: 'Clear weeds and loosen topsoil evenly.' },
              { id: '3', order_index: 3, title: 'Material mixing & planting', content_markdown: 'Apply organic matter and establish healthy spacing.' },
            ],
            rubric_criteria: [],
          });
        } else {
          setNotFoundErr(true);
        }
      });

    return () => {
      active = false;
    };
  }, [params.slug]);

  async function handleEnrol() {
    if (!course) return;
    setEnrolling(true);
    try {
      await learnerApi.enrolCourse(course.slug);
      const updated = await learnerApi.courseBySlug(course.slug);
      setCourse(updated);
      await refresh();
    } finally {
      setEnrolling(false);
    }
  }

  if (notFoundErr) {
    return (
      <div className="empty-state">
        Course not found.{' '}
        <Link href="/dashboard/learner/courses" style={{ textDecoration: 'underline' }}>
          Return to catalogue
        </Link>
      </div>
    );
  }

  if (!course) {
    return <div className="empty-state">Loading course syllabus...</div>;
  }

  const lessons = course.lessons;
  const activeLesson = lessons[activeLessonIdx] ?? {
    id: 'default',
    order_index: 1,
    title: 'Put your learning into practice',
    content_markdown:
      'Apply the techniques from this module to your own growing space and upload clear field evidence.',
  };

  const completedCount = Math.floor(
    (course.progress / 100) * Math.max(1, lessons.length)
  );
  const cleanParagraphs = activeLesson.content_markdown
    .replace(/^#+\s*/gm, '')
    .split('\n')
    .filter((line) => line.trim().length > 0);

  return (
    <div className="lesson-page">
      <Link href="/dashboard/learner/courses" className="back-link">
        <ArrowLeft size={16} /> Course catalogue
      </Link>

      <div
        className="lesson-hero"
        style={{
          backgroundImage: `linear-gradient(90deg, rgba(20,44,31,.84),rgba(20,44,31,.12)),url('${course.image}')`,
        }}
      >
        <span className="course-tier">
          {course.tier.toUpperCase()} · {course.track}
        </span>
        <h2>{course.title}</h2>
        <p>{course.tags.join(' · ')}</p>
      </div>

      <div className="lesson-layout">
        <section className="lesson-content">
          <span className="eyebrow">
            Lesson {activeLesson.order_index} of {Math.max(1, lessons.length)}
          </span>
          <h3>{activeLesson.title}</h3>
          {cleanParagraphs.map((para, i) => (
            <p key={i}>{para}</p>
          ))}

          {course.rubric_criteria.length > 0 && (
            <div className="lesson-callout">
              <b>
                Facilitator verification rubric (Pass {course.pass_threshold}% ·
                Base-Eligible {course.base_threshold}%)
              </b>
              {course.rubric_criteria.map((rc) => (
                <p key={rc.id}>
                  • <strong>{rc.label} ({rc.max_points} pts):</strong>{' '}
                  {rc.observable_standard}
                </p>
              ))}
            </div>
          )}

          <div style={{ display: 'flex', gap: 10, flexWrap: 'wrap' }}>
            {!course.enrolled && (
              <button
                onClick={handleEnrol}
                disabled={enrolling}
                className="button button-outline"
              >
                <Sprout size={17} />{' '}
                {enrolling ? 'Enrolling...' : 'Enrol in course'}
              </button>
            )}
            <button
              onClick={() => setUploadOpen(true)}
              className="button button-primary"
            >
              <Upload size={17} /> Upload field proof
            </button>
          </div>
          <p className="compliance-note" style={{ marginTop: 18 }}>
            {course.compliance_disclaimer}
          </p>
        </section>

        <aside className="lesson-outline">
          <h3>
            Course outline <span>{course.progress}%</span>
          </h3>
          {lessons.map((lesson, index) => {
            const isDone = index < completedCount || Boolean(course.verified);
            const isCurrent = index === activeLessonIdx;
            return (
              <div
                key={lesson.id}
                onClick={() => setActiveLessonIdx(index)}
                style={{ cursor: 'pointer' }}
                className={`outline-row ${
                  isDone ? 'outline-done' : isCurrent ? 'outline-current' : ''
                }`}
              >
                <span className="outline-check">
                  {isDone ? <Check size={13} /> : index + 1}
                </span>
                <div>
                  <b>{lesson.title}</b>
                  <small>
                    {isCurrent
                      ? 'Current lesson'
                      : isDone
                        ? 'Completed'
                        : 'Select to preview'}
                  </small>
                </div>
                {isCurrent && <Play size={14} />}
              </div>
            );
          })}
        </aside>
      </div>

      {uploadOpen && (
        <ProofUpload
          assignments={assignments}
          defaultCourseSlug={course.slug}
          onUploaded={async () => {
            const updated = await learnerApi.courseBySlug(course.slug);
            setCourse(updated);
            await refresh();
          }}
          onClose={() => setUploadOpen(false)}
        />
      )}
    </div>
  );
}
