import type { Metadata } from 'next';
import './globals.css';

export const metadata: Metadata = { title: 'pulaBase | Learner Workspace', description: 'Agricultural skills, practical learning and incubation readiness.' };

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return <html lang="en"><body>{children}</body></html>;
}
