'use client';

import { useState } from 'react';
import { Check, ChevronDown, Circle, Info, ListChecks } from 'lucide-react';
import { useLearner } from '@/components/layout/learner-context';

export default function ChecklistPage() {
  const { funders, updateFunders } = useLearner();
  const [open, setOpen] = useState('OneSEDFA');

  const totalReadyItems = funders.reduce(
    (sum, f) => sum + f.items.filter((it) => it.complete).length,
    0
  );

  function toggleMilestone(funderName: string, itemLabel: string) {
    const nextFunders = funders.map((funder) => {
      if (funder.name !== funderName) return funder;
      const nextItems = funder.items.map((it) =>
        it.label === itemLabel ? { ...it, complete: !it.complete } : it
      );
      const done = nextItems.filter((it) => it.complete).length;
      const progress =
        nextItems.length > 0 ? Math.round((done / nextItems.length) * 100) : 0;
      return { ...funder, progress, items: nextItems };
    });
    void updateFunders(nextFunders);
  }

  return (
    <>
      <div className="view-heading">
        <div>
          <span className="eyebrow">Get application ready</span>
          <h2>Funder checklist</h2>
          <p>
            Track the documents and details commonly requested by local funders.
          </p>
        </div>
        <div className="readiness-chip">
          <ListChecks size={17} />
          <b>{totalReadyItems} items ready</b>
        </div>
      </div>

      <div className="checklist-note">
        <Info size={17} />
        <p>
          This checklist is a planning aid. Requirements can change, so confirm
          details with each funder before applying.
        </p>
      </div>

      <div className="funder-list">
        {funders.map((funder) => {
          const isOpen = open === funder.name;
          const count = funder.items.filter((item) => item.complete).length;
          const total = funder.items.length;
          const percent = total > 0 ? Math.round((count / total) * 100) : 0;

          return (
            <section className="funder-card" key={funder.name}>
              <button
                className="funder-heading"
                onClick={() => setOpen(isOpen ? '' : funder.name)}
              >
                <div className="funder-monogram">{funder.name.slice(0, 2)}</div>
                <div className="funder-title">
                  <h3>{funder.name}</h3>
                  <p>{funder.description}</p>
                </div>
                <div className="funder-progress">
                  <div>
                    <b>{percent}%</b>
                    <span>
                      {count}/{total} ready
                    </span>
                  </div>
                  <div className="progress-track">
                    <span style={{ width: `${percent}%` }} />
                  </div>
                </div>
                <ChevronDown
                  size={18}
                  className={isOpen ? 'rotate-icon' : ''}
                />
              </button>

              {isOpen && (
                <div className="funder-items">
                  {funder.items.map((item) => {
                    const id = `${funder.name}:${item.label}`;
                    return (
                      <label key={id} className="checklist-item">
                        <input
                          type="checkbox"
                          checked={item.complete}
                          onChange={() =>
                            toggleMilestone(funder.name, item.label)
                          }
                        />
                        <span
                          className={`check-box ${
                            item.complete ? 'check-box-on' : ''
                          }`}
                        >
                          {item.complete && <Check size={13} />}
                        </span>
                        <span>{item.label}</span>
                        {item.complete && <small>Saved</small>}
                      </label>
                    );
                  })}
                  <div className="funder-footer">
                    <Circle size={13} /> Keep your documents in one safe place
                    so they’re ready when applications open.
                  </div>
                </div>
              )}
            </section>
          );
        })}
      </div>
    </>
  );
}
