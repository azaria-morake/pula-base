import Link from 'next/link';
import { BadgeCheck, Check, Leaf, ShieldCheck } from 'lucide-react';
import { certificates } from '@/lib/mock-data';

export default async function VerifyPage({ params }: { params: { hash: string } }) {
  const certificate = certificates.find((item) => item.hash === params.hash);
  const hubEligible = !!certificate && certificate.score >= 80;
  return <main className="verify-page"><div className="verify-card">
    <Link href="/" className="wordmark public-wordmark"><span>pula</span><b>Base</b></Link>
    {certificate ? <>
      <div className="verify-icon"><ShieldCheck size={30}/></div>
      <span className="eyebrow">Public certificate verification</span>
      <h1>Achievement verified</h1>
      <p className="verify-intro">This pulaBase certificate is valid and belongs to a verified learner record.</p>
      {hubEligible && <span className="hub-status verify-hub"><span/> Hub Eligible</span>}
      <div className="verified-record"><span className="verified"><Check size={13}/> Verified</span><h2>{certificate.title}</h2><p>Awarded to <b>Thabo Molefe</b></p>
        <div className="record-row"><span>Certificate ID</span><b>{certificate.id}</b></div>
        <div className="record-row"><span>Date issued</span><b>{certificate.issued}</b></div>
        <div className="record-row"><span>Assessment score</span><b>{certificate.score}%</b></div>
      </div>
      <p className="compliance-note">This certificate records facilitator-verified practical competency. It is not a nationally accredited NQF qualification.</p>
    </> : <>
      <div className="verify-icon verify-icon-muted"><BadgeCheck size={30}/></div>
      <span className="eyebrow">Public certificate verification</span>
      <h1>Certificate not found</h1>
      <p className="verify-intro">We couldn’t find a pulaBase certificate with this verification code.</p>
    </>}
    <Link href="/dashboard/learner" className="verify-back"><Leaf size={15}/> Explore pulaBase</Link>
  </div><footer>Verified by pulaBase · Skills for a growing future</footer></main>;
}
