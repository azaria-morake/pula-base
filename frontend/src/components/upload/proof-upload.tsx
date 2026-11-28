'use client';

import { useState } from 'react';
import { Check, CloudUpload, ImagePlus, LoaderCircle, X } from 'lucide-react';
import { compressImage } from '@/lib/compress';
import { learnerApi } from '@/lib/api';

export function ProofUpload({ onClose }: { onClose: () => void }) {
  const [file, setFile] = useState<File | null>(null);
  const [note, setNote] = useState('');
  const [assignmentId, setAssignmentId] = useState('A-1042');
  const [busy, setBusy] = useState(false);
  const [done, setDone] = useState(false);
  const [error, setError] = useState('');
  async function submit() {
    if (!file) { setError('Choose a photo or video to continue.'); return; }
    setBusy(true); setError('');
    try {
      const prepared = file.type.startsWith('image/') ? await compressImage(file) : file;
      if (process.env.NEXT_PUBLIC_API_URL) {
        const formData = new FormData();
        formData.append('assignment_id', assignmentId);
        formData.append('file', prepared);
        formData.append('note', note);
        await learnerApi.uploadProof(formData);
      } else {
        await new Promise((resolve) => setTimeout(resolve, 650));
      }
      setDone(true);
    } catch { setError('We could not prepare that file. Please try a different one.'); }
    finally { setBusy(false); }
  }
  return <div className="modal-backdrop" role="presentation" onMouseDown={(event) => { if (event.target === event.currentTarget) onClose(); }}><section className="upload-dialog" role="dialog" aria-modal="true" aria-labelledby="upload-title"><button className="modal-close" onClick={onClose} aria-label="Close upload"><X size={19}/></button>{done ? <div className="success-message"><span className="success-icon"><Check/></span><h2>Proof saved</h2><p>Your field evidence is ready for facilitator review.</p><button onClick={onClose} className="button button-primary">Back to assignments</button></div> : <><div className="dialog-eyebrow">Practical learning</div><h2 id="upload-title">Upload field proof</h2><p className="dialog-copy">Add a photo or short video to show what you practised in the field.</p><label className="dropzone"><input type="file" accept="image/*,video/*" capture="environment" onChange={(event) => setFile(event.target.files?.[0] ?? null)}/>{file ? <><ImagePlus size={25}/><b>{file.name}</b><small>{(file.size / 1024 / 1024).toFixed(1)} MB · Images are compressed on your device</small></> : <><CloudUpload size={28}/><b>Tap to add a photo or video</b><small>JPG, PNG, HEIC or MP4 · Max 50 MB</small></>}</label><label className="field-label">Assignment<select value={assignmentId} onChange={(event) => setAssignmentId(event.target.value)}><option value="A-1042">Harvest quality check</option><option value="A-1038">Prepare your compost bay</option><option value="A-1021">Seedling establishment</option></select></label><label className="field-label">Note for your facilitator<textarea value={note} onChange={(event) => setNote(event.target.value)} placeholder="What should your facilitator know about this proof?" rows={3}/></label>{error && <p className="form-error">{error}</p>}<button onClick={submit} disabled={busy} className="button button-primary button-wide">{busy ? <><LoaderCircle size={17} className="spin"/> Preparing evidence...</> : 'Submit field proof'}</button></>}</section></div>;
}
