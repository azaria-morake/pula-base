'use client';

import { useState } from 'react';
import { ArrowUpRight, Camera, Check, Clock3 } from 'lucide-react';
import { assignments } from '@/lib/mock-data';
import { ProofUpload } from '@/components/upload/proof-upload';

export function AssignmentList() {
  const [uploadOpen, setUploadOpen] = useState(false);
  return <><div className="view-heading"><div><span className="eyebrow">Learn by doing</span><h2>Practical assignments</h2><p>Capture your work in the field and build a portfolio of verified skills.</p></div><button className="button button-primary" onClick={() => setUploadOpen(true)}><Camera size={17}/> Upload proof</button></div><div className="assignment-summary"><div><strong>2</strong><span>To complete</span></div><div><strong>1</strong><span>Under review</span></div><div><strong>1</strong><span>Approved</span></div><div className="assignment-summary-note"><b>Tip for great proof</b><p>Use good daylight and include the full activity in your photo.</p></div></div><div className="assignment-list">{assignments.map((item) => <article className="assignment-card" key={item.id}><div className="assignment-icon"><Camera size={20}/></div><div className="assignment-main"><div className="assignment-course">{item.course} <span>·</span> {item.id}</div><h3>{item.lesson}</h3><p>{item.description}</p><small><Clock3 size={14}/>{item.due}</small></div><div className="assignment-right"><span className={`status-tag status-${item.status.toLowerCase().replaceAll(' ', '-')}`}>{item.status === 'Approved' && <Check size={13}/>} {item.status}</span>{item.status === 'Needs proof' ? <button className="text-action" onClick={() => setUploadOpen(true)}>Add proof <ArrowUpRight size={15}/></button> : item.status === 'Under review' ? <span className="muted-note">Usually reviewed in 2 days</span> : <button className="text-action">View feedback <ArrowUpRight size={15}/></button>}</div></article>)}</div>{uploadOpen && <ProofUpload onClose={() => setUploadOpen(false)}/>}</>;
}
