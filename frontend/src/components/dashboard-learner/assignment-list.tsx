'use client';

import { useState } from 'react';
import { ArrowUpRight, Camera, Check, Clock3, X } from 'lucide-react';
import { useLearner } from '@/components/layout/learner-context';
import { ProofUpload } from '@/components/upload/proof-upload';
import type { Assignment } from '@/lib/types';

export function AssignmentList() {
  const { assignments, refresh } = useLearner();
  const [uploadOpen, setUploadOpen] = useState(false);
  const [selectedAssignmentId, setSelectedAssignmentId] = useState<string | undefined>(
    undefined
  );
  const [feedbackItem, setFeedbackItem] = useState<Assignment | null>(null);

  const needsProofCount = assignments.filter((a) => a.status === 'Needs proof').length;
  const underReviewCount = assignments.filter((a) => a.status === 'Under review').length;
  const approvedCount = assignments.filter((a) => a.status === 'Approved').length;

  function openUploadFor(id?: string) {
    setSelectedAssignmentId(id);
    setUploadOpen(true);
  }

  return (
    <>
      <div className="view-heading">
        <div>
          <span className="eyebrow">Learn by doing</span>
          <h2>Practical assignments</h2>
          <p>Capture your work in the field and build a portfolio of verified skills.</p>
        </div>
        <button className="button button-primary" onClick={() => openUploadFor()}>
          <Camera size={17} /> Upload proof
        </button>
      </div>

      <div className="assignment-summary">
        <div>
          <strong>{needsProofCount}</strong>
          <span>To complete</span>
        </div>
        <div>
          <strong>{underReviewCount}</strong>
          <span>Under review</span>
        </div>
        <div>
          <strong>{approvedCount}</strong>
          <span>Approved</span>
        </div>
        <div className="assignment-summary-note">
          <b>Tip for great proof</b>
          <p>Use good daylight and include the full activity in your photo.</p>
        </div>
      </div>

      <div className="assignment-list">
        {assignments.map((item) => (
          <article className="assignment-card" key={item.id}>
            <div className="assignment-icon">
              <Camera size={20} />
            </div>
            <div className="assignment-main">
              <div className="assignment-course">
                {item.course} <span>·</span> {item.id}
              </div>
              <h3>{item.lesson}</h3>
              <p>{item.description}</p>
              <small>
                <Clock3 size={14} />
                {item.due}
              </small>
            </div>
            <div className="assignment-right">
              <span
                className={`status-tag status-${item.status
                  .toLowerCase()
                  .replaceAll(' ', '-')}`}
              >
                {item.status === 'Approved' && <Check size={13} />} {item.status}
              </span>
              {item.status === 'Needs proof' ? (
                <button
                  className="text-action"
                  onClick={() => openUploadFor(item.id)}
                >
                  Add proof <ArrowUpRight size={15} />
                </button>
              ) : item.status === 'Under review' ? (
                <span className="muted-note">Usually reviewed in 2 days</span>
              ) : (
                <button
                  className="text-action"
                  onClick={() => setFeedbackItem(item)}
                >
                  View feedback <ArrowUpRight size={15} />
                </button>
              )}
            </div>
          </article>
        ))}
      </div>

      {uploadOpen && (
        <ProofUpload
          assignments={assignments}
          defaultAssignmentId={selectedAssignmentId}
          onUploaded={refresh}
          onClose={() => setUploadOpen(false)}
        />
      )}

      {feedbackItem && (
        <div
          className="modal-backdrop"
          role="presentation"
          onMouseDown={(event) => {
            if (event.target === event.currentTarget) setFeedbackItem(null);
          }}
        >
          <section className="upload-dialog" role="dialog" aria-modal="true">
            <button
              className="modal-close"
              onClick={() => setFeedbackItem(null)}
              aria-label="Close feedback"
            >
              <X size={19} />
            </button>
            <div className="dialog-eyebrow">Facilitator verification</div>
            <h2>{feedbackItem.lesson}</h2>
            <p className="dialog-copy">
              {feedbackItem.course} · {feedbackItem.due}
            </p>
            <div className="lesson-callout">
              <b>Facilitator notes</b>
              <p>
                {feedbackItem.feedback_notes || feedbackItem.description}
              </p>
            </div>
            <button
              onClick={() => setFeedbackItem(null)}
              className="button button-primary button-wide"
            >
              Done
            </button>
          </section>
        </div>
      )}
    </>
  );
}
