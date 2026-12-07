'use client';

import { ArrowRight, Check, MapPin, Sprout } from 'lucide-react';
import { useLearner } from '@/components/layout/learner-context';

export default function EligibilityPage() {
  const { eligibility } = useLearner();
  const score = Math.round(eligibility.rolling_merit_score);
  const clamped = Math.min(100, Math.max(0, score));

  return (
    <>
      <div className="view-heading">
        <div>
          <span className="eyebrow">Your next step</span>
          <h2>Merit & hub eligibility</h2>
          <p>
            See how your learning progress connects to local incubation support.
          </p>
        </div>
        <span className="hub-status">
          <span /> {eligibility.learner_status_badge}
        </span>
      </div>

      <section className="eligibility-hero">
        <div
          className="merit-gauge"
          style={{
            background: `conic-gradient(#6b914f 0 ${clamped}%, #dce5d4 ${clamped}%)`,
          }}
        >
          <div>
            <strong>{score}</strong>
            <small>/ 100</small>
          </div>
        </div>
        <div className="eligibility-copy">
          <span className="eyebrow">Rolling merit score</span>
          <h3>
            {eligibility.incubation_eligible
              ? 'You’re qualified for an Incubation Base'
              : 'You’re on your way to a Base'}
          </h3>
          <p>
            Your activity, course progress and practical evidence add up to your
            rolling merit score. Keep your learning momentum going to strengthen
            your application.
          </p>
          <div className="eligibility-facts">
            <span>
              <Check size={15} />{' '}
              {eligibility.incubation_eligible
                ? 'Incubation eligible'
                : 'Target: 2 Basic courses at 80%+'}
            </span>
            <span>
              <Sprout size={15} /> {eligibility.skills_in_progress} skills in
              progress
            </span>
          </div>
        </div>
        <div className="eligibility-rank">
          <span>Readiness level</span>
          <b>{eligibility.merit_band}</b>
          <small>Live merit engine</small>
        </div>
      </section>

      <div className="hub-heading">
        <div>
          <span className="eyebrow">Local support</span>
          <h3>Incubation bases near you</h3>
        </div>
        <span className="zone-chip">
          <MapPin size={14} /> {eligibility.hub_zone} zone
        </span>
      </div>

      <div className="hub-grid">
        {eligibility.bases.map((hub) => (
          <article
            key={hub.name}
            className={`hub-card ${
              hub.featured ? 'hub-card-featured' : 'hub-card-muted'
            }`}
          >
            <div className="hub-card-icon">
              {hub.featured ? <Sprout size={21} /> : <MapPin size={21} />}
            </div>
            <span
              className={`waitlist-tag ${
                hub.featured ? '' : 'waitlist-later'
              }`}
            >
              {hub.status_tag}
            </span>
            <h3>{hub.name}</h3>
            <p>{hub.description}</p>
            {hub.next_intake && (
              <div className="hub-detail">
                <span>Next intake</span>
                <b>{hub.next_intake}</b>
              </div>
            )}
            {hub.readiness_summary && (
              <div className="hub-detail">
                <span>Your readiness</span>
                <b>{hub.readiness_summary}</b>
              </div>
            )}
            {hub.current_status && (
              <div className="hub-detail">
                <span>Current status</span>
                <b>{hub.current_status}</b>
              </div>
            )}
            <button className="text-action" type="button">
              {hub.featured ? 'View Base details' : 'Notify me when open'}{' '}
              <ArrowRight size={15} />
            </button>
          </article>
        ))}
      </div>
    </>
  );
}
