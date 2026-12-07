'use client';

import Link from 'next/link';
import { useRouter } from 'next/navigation';
import { useState } from 'react';
import { ArrowRight, Leaf, LoaderCircle } from 'lucide-react';
import { learnerApi } from '@/lib/api';

export default function LoginPage() {
  const router = useRouter();
  const [mode, setMode] = useState<'login' | 'register'>('login');
  const [fullName, setFullName] = useState('');
  const [email, setEmail] = useState('thabo@pulabase.co.za');
  const [password, setPassword] = useState('Password123!');
  const [hubZone, setHubZone] = useState('Thembisa');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');

  async function handleSubmit(event: React.FormEvent) {
    event.preventDefault();
    setBusy(true);
    setError('');
    try {
      if (mode === 'login') {
        await learnerApi.login(email.trim(), password);
      } else {
        await learnerApi.register({
          full_name: fullName.trim(),
          email: email.trim(),
          password,
          hub_zone: hubZone.trim() || 'Thembisa',
        });
      }
      router.push('/dashboard/learner');
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : 'Sign in failed. Make sure the FastAPI backend is running on port 8000.'
      );
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="public-page">
      <section className="public-card">
        <Link href="/" className="wordmark public-wordmark">
          <span>pula</span>
          <b>Base</b>
        </Link>
        <span className="eyebrow">
          {mode === 'login' ? 'Welcome back' : 'Start your journey'}
        </span>
        <h1>{mode === 'login' ? 'Continue growing.' : 'Create your account.'}</h1>
        <p>
          {mode === 'login'
            ? 'Sign in to your pulaBase learner workspace.'
            : 'Join pulaBase to practise agricultural skills and earn verified QR certificates.'}
        </p>

        <form onSubmit={handleSubmit}>
          {mode === 'register' && (
            <>
              <label className="field-label">
                Full name
                <input
                  type="text"
                  value={fullName}
                  onChange={(e) => setFullName(e.target.value)}
                  placeholder="Lerato Khumalo"
                  required
                  minLength={2}
                />
              </label>
              <label className="field-label">
                Hub zone
                <input
                  type="text"
                  value={hubZone}
                  onChange={(e) => setHubZone(e.target.value)}
                  placeholder="Thembisa"
                  required
                />
              </label>
            </>
          )}

          <label className="field-label">
            Email address
            <input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="you@example.com"
              required
            />
          </label>
          <label className="field-label">
            Password
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="Your password"
              required
              minLength={8}
            />
          </label>

          {error && <p className="form-error">{error}</p>}

          <button
            className="button button-primary button-wide"
            type="submit"
            disabled={busy}
          >
            {busy ? (
              <>
                <LoaderCircle size={16} className="spin" /> Signing in...
              </>
            ) : (
              <>
                {mode === 'login' ? 'Sign in' : 'Create learner account'}{' '}
                <ArrowRight size={16} />
              </>
            )}
          </button>
        </form>

        <small className="public-footnote">
          {mode === 'login' ? (
            <>
              New to pulaBase?{' '}
              <button
                type="button"
                className="text-action"
                onClick={() => {
                  setMode('register');
                  setEmail('');
                  setPassword('');
                  setError('');
                }}
              >
                Create an account
              </button>
            </>
          ) : (
            <>
              Already have an account?{' '}
              <button
                type="button"
                className="text-action"
                onClick={() => {
                  setMode('login');
                  setEmail('thabo@pulabase.co.za');
                  setPassword('Password123!');
                  setError('');
                }}
              >
                Sign in as demo learner
              </button>
            </>
          )}
        </small>
      </section>

      <div className="public-side-art">
        <div className="public-art-icon">
          <Leaf size={42} />
        </div>
        <h2>
          Build skills.
          <br />
          Grow your future.
        </h2>
        <p>Agricultural learning for the next generation of growers.</p>
      </div>
    </main>
  );
}
