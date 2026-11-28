'use client';

import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { Activity, BarChart3, BookOpen, Check, ChevronDown, CircleHelp, FileCheck2, Folder, Home, Layers3, Leaf, Menu, Search, Settings, Upload, UserRound, X, QrCode } from 'lucide-react';
import { useState } from 'react';
import { courses } from '@/lib/mock-data';

const base = '/dashboard/learner';
const sections = [
  { label: 'My Dashboard', href: base, icon: Home },
  { label: 'Tiered Catalogue', href: `${base}/courses`, icon: Layers3 },
  { label: 'Field Uploads', href: `${base}/assignments`, icon: Upload },
  { label: 'QR Portfolios', href: `${base}/portfolio`, icon: QrCode },
  { label: 'Resource Hub', href: `${base}/eligibility`, icon: Folder },
];
const tabs = [
  { label: 'Dashboard', href: base }, { label: 'My Courses', href: `${base}/courses` },
  { label: 'Practical Assignments', href: `${base}/assignments` }, { label: 'Merit & Hub Eligibility', href: `${base}/eligibility` }, { label: 'Funder Checklist', href: `${base}/checklist` },
];
const icons = [Home, Search, Activity, BarChart3, FileCheck2, UserRound, QrCode];

export function DashboardShell({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const [mobileOpen, setMobileOpen] = useState(false);
  const isActive = (href: string) => href === base ? pathname === base : pathname.startsWith(href);
  return <div className="dashboard-frame">
    <aside className={`sidebar ${mobileOpen ? 'sidebar-open' : ''}`}>
      <div className="icon-rail">
        <Link href={base} className="brand-mark" aria-label="pulaBase home"><Leaf size={25} strokeWidth={2.6}/></Link>
        <nav className="rail-nav" aria-label="Quick navigation">{icons.map((Icon, i) => <Link key={i} href={tabs[Math.min(i, tabs.length - 1)].href} className={`rail-link ${i === 0 && pathname === base ? 'rail-active' : ''}`} aria-label={['Dashboard','Search','Activity','Analytics','Submissions','Profile','Certificates'][i]}><Icon size={21}/></Link>)}</nav>
        <div className="rail-bottom"><button className="rail-link" aria-label="Help"><CircleHelp size={21}/></button><button className="rail-link" aria-label="Settings"><Settings size={21}/></button></div>
      </div>
      <div className="context-sidebar">
        <div className="wordmark"><span>pula</span><b>Base</b></div>
        <div className="section-heading">Agricultural Skills <ChevronDown size={17}/></div>
        <nav className="context-nav" aria-label="Learner workspace">{sections.map(({ label, href, icon: Icon }) => <Link key={label} href={href} onClick={() => setMobileOpen(false)} className={`context-link ${isActive(href) ? 'context-active' : ''}`}><Icon size={19}/><span>{label}</span></Link>)}</nav>
        <div className="sidebar-rule"/>
        <div className="eyebrow side-eyebrow">Active courses</div>
        <div className="active-courses">{courses.filter((course) => ['intro','spinach','compost','business'].includes(course.id)).sort((a, b) => ['intro','spinach','compost','business'].indexOf(a.id) - ['intro','spinach','compost','business'].indexOf(b.id)).map((course) => <Link key={course.id} href={`${base}/courses/${course.slug}`} className="side-course"><span><b>{course.title}</b><small>{course.tier} · {course.progress}%</small></span><span className={`mini-ring ${course.progress === 100 ? 'ring-done' : ''}`} style={{ '--progress': `${course.progress}%` } as React.CSSProperties}>{course.progress === 100 ? <Check size={13}/> : `${course.progress}%`}</span></Link>)}</div>
        <div className="promo-card"><div className="promo-icon"><Leaf size={20}/></div><b>Get Base-Eligible!</b><p>Explore physical stalls & delivery networks.</p><Link href={`${base}/eligibility`} className="promo-link">Explore Bases <span>↗</span></Link><div className="promo-land" aria-hidden="true"><span>⌂</span><span>▰</span></div></div>
      </div>
      <button className="mobile-close" onClick={() => setMobileOpen(false)} aria-label="Close menu"><X size={19}/></button>
    </aside>
    {mobileOpen && <button className="mobile-scrim" onClick={() => setMobileOpen(false)} aria-label="Close navigation"/>}
    <main className="main-area">
      <header className="top-header"><button className="mobile-menu" onClick={() => setMobileOpen(true)} aria-label="Open menu"><Menu size={22}/></button><div className="learner-identity"><div className="avatar">TM</div><div><h1>Thabo Molefe</h1><span className="status-badge"><span>✓</span> Status: Basic Learner</span></div></div><div className="header-actions"><Link href={`${base}/assignments`} className="button button-outline"><Upload size={17}/> Upload Proof</Link><Link href={`${base}/courses/spinach-production`} className="button button-primary"><BookOpen size={17}/> Next Lesson <span>→</span></Link></div></header>
      <nav className="tab-bar" aria-label="Learner sections">{tabs.map((tab) => <Link key={tab.href} href={tab.href} className={`tab-link ${isActive(tab.href) ? 'tab-current' : ''}`}>{tab.label}</Link>)}</nav>
      <div className="page-content">{children}</div>
    </main>
  </div>;
}
