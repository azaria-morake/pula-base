'use client';

import { useState } from 'react';
import { Award, Check, Copy, Download, ExternalLink, QrCode, X } from 'lucide-react';
import { useLearner } from '@/components/layout/learner-context';
import type { Certificate } from '@/lib/types';

export default function PortfolioPage() {
  const { learner, certificates } = useLearner();
  const [selected, setSelected] = useState<Certificate | null>(null);
  const [copied, setCopied] = useState('');

  async function copyLink(hash: string) {
    const url = `${window.location.origin}/verify/${hash}`;
    try {
      await navigator.clipboard.writeText(url);
      setCopied(hash);
      setTimeout(() => setCopied(''), 1800);
    } catch {
      setCopied('');
    }
  }

  return (
    <>
      <div className="view-heading">
        <div>
          <span className="eyebrow">Skills you can share</span>
          <h2>QR portfolios</h2>
          <p>
            Your verified learning achievements, ready to show an employer or
            partner.
          </p>
        </div>
        <div className="portfolio-count">
          <Award size={18} />
          <b>
            {certificates.length}{' '}
            {certificates.length === 1 ? 'certificate' : 'certificates'}
          </b>
        </div>
      </div>

      <div className="portfolio-banner">
        <div className="portfolio-banner-mark">
          <QrCode size={28} />
        </div>
        <div>
          <b>Your skills, verified</b>
          <p>
            Each certificate has a unique public link and QR code that anyone
            can check.
          </p>
        </div>
      </div>

      {certificates.length === 0 ? (
        <div className="empty-state">
          No verified certificates yet. Submit field proof on any course to earn
          your first QR competency certificate.
        </div>
      ) : (
        <div className="certificate-grid">
          {certificates.map((certificate) => (
            <article className="certificate-card" key={certificate.id}>
              <div className="certificate-top">
                <div className="certificate-seal">
                  <Award size={22} />
                </div>
                <span className="verified">
                  <Check size={13} /> Verified
                </span>
              </div>
              <span className="eyebrow">pulaBase certificate</span>
              <h3>{certificate.title}</h3>
              <p>Issued {certificate.issued}</p>
              <div className="certificate-score">
                <span>Assessment score</span>
                <b>{certificate.score}%</b>
              </div>
              <div className="certificate-actions">
                <button
                  onClick={() => setSelected(certificate)}
                  className="button button-primary"
                >
                  View certificate
                </button>
                <button
                  onClick={() => copyLink(certificate.hash)}
                  className="icon-button"
                  aria-label="Copy verification link"
                >
                  {copied === certificate.hash ? (
                    <Check size={17} />
                  ) : (
                    <Copy size={17} />
                  )}
                </button>
              </div>
            </article>
          ))}
        </div>
      )}

      {selected && (
        <div
          className="modal-backdrop"
          onMouseDown={(event) => {
            if (event.target === event.currentTarget) setSelected(null);
          }}
        >
          <section
            className="certificate-dialog"
            role="dialog"
            aria-modal="true"
            aria-label="Verified certificate"
          >
            <button
              className="modal-close"
              onClick={() => setSelected(null)}
              aria-label="Close"
            >
              <X size={19} />
            </button>
            <div className="certificate-art">
              <div className="certificate-art-logo">
                <span>pula</span>
                <b>Base</b>
              </div>
              <div className="certificate-art-seal">
                <Award size={30} />
              </div>
              <span className="eyebrow">Certificate of achievement</span>
              <p>This certifies that</p>
              <h2>{learner.full_name}</h2>
              <p>has successfully completed</p>
              <h3>{selected.title}</h3>
              <div className="certificate-art-foot">
                <span>
                  Score <b>{selected.score}%</b>
                </span>
                <span>{selected.issued}</span>
              </div>
            </div>
            <div className="verify-link">
              <QrCode size={22} />
              <div>
                <b>Public verification</b>
                <small>/verify/{selected.hash}</small>
              </div>
              <a
                href={`/verify/${selected.hash}`}
                target="_blank"
                rel="noreferrer"
                aria-label="Open verification"
              >
                <ExternalLink size={16} />
              </a>
            </div>
            <div className="certificate-dialog-actions">
              <button
                className="button button-primary"
                onClick={() => window.print()}
              >
                <Download size={16} /> Save certificate
              </button>
              <button
                className="button button-outline"
                onClick={() => copyLink(selected.hash)}
              >
                <Copy size={16} />{' '}
                {copied === selected.hash ? 'Copied!' : 'Copy share link'}
              </button>
            </div>
          </section>
        </div>
      )}
    </>
  );
}
