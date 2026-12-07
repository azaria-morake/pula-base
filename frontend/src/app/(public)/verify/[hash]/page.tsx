import Link from 'next/link';
import { BadgeCheck, Check, Leaf, ShieldCheck } from 'lucide-react';
import { formatIssuedDate, learnerApi } from '@/lib/api';
import { certificates as fallbackCertificates } from '@/lib/mock-data';

export const dynamic = 'force-dynamic';

export default async function VerifyPage({
  params,
}: {
  params: { hash: string };
}) {
  const liveRecord = await learnerApi.verifyCertificate(params.hash);
  const mockMatch = !liveRecord
    ? fallbackCertificates.find(
        (item) =>
          item.hash.toLowerCase() === params.hash.toLowerCase() ||
          item.id.toLowerCase() === params.hash.toLowerCase()
      )
    : undefined;

  const resolved = liveRecord
    ? {
        id: liveRecord.verification_hash,
        title: liveRecord.course_title,
        learnerName: liveRecord.learner_name,
        issued: formatIssuedDate(liveRecord.issued_at),
        score: liveRecord.score ?? Math.round(liveRecord.rolling_merit_score),
        hubEligible: liveRecord.incubation_eligible,
        disclaimer: liveRecord.compliance_disclaimer,
      }
    : mockMatch
      ? {
          id: mockMatch.id,
          title: mockMatch.title,
          learnerName: 'Thabo Molefe',
          issued: mockMatch.issued,
          score: mockMatch.score,
          hubEligible: mockMatch.score >= 80,
          disclaimer:
            'This certificate records facilitator-verified practical competency. It is not a nationally accredited NQF qualification.',
        }
      : null;

  return (
    <main className="verify-page">
      <div className="verify-card">
        <Link href="/" className="wordmark public-wordmark">
          <span>pula</span>
          <b>Base</b>
        </Link>
        {resolved ? (
          <>
            <div className="verify-icon">
              <ShieldCheck size={30} />
            </div>
            <span className="eyebrow">Public certificate verification</span>
            <h1>Achievement verified</h1>
            <p className="verify-intro">
              This pulaBase certificate is valid and belongs to a verified
              learner record.
            </p>
            {resolved.hubEligible && (
              <span className="hub-status verify-hub">
                <span /> Hub Eligible
              </span>
            )}
            <div className="verified-record">
              <span className="verified">
                <Check size={13} /> Verified
              </span>
              <h2>{resolved.title}</h2>
              <p>
                Awarded to <b>{resolved.learnerName}</b>
              </p>
              <div className="record-row">
                <span>Certificate ID</span>
                <b>{resolved.id}</b>
              </div>
              <div className="record-row">
                <span>Date issued</span>
                <b>{resolved.issued}</b>
              </div>
              <div className="record-row">
                <span>Assessment score</span>
                <b>{resolved.score}%</b>
              </div>
            </div>
            <p className="compliance-note">{resolved.disclaimer}</p>
          </>
        ) : (
          <>
            <div className="verify-icon verify-icon-muted">
              <BadgeCheck size={30} />
            </div>
            <span className="eyebrow">Public certificate verification</span>
            <h1>Certificate not found</h1>
            <p className="verify-intro">
              We couldn’t find a pulaBase certificate with this verification
              code.
            </p>
          </>
        )}
        <Link href="/dashboard/learner" className="verify-back">
          <Leaf size={15} /> Explore pulaBase
        </Link>
      </div>
      <footer>Verified by pulaBase · Skills for a growing future</footer>
    </main>
  );
}
