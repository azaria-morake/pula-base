'use client';

import Link from 'next/link';
import { usePathname } from 'next/navigation';
import {
  Activity,
  BarChart3,
  BookOpen,
  Check,
  ChevronDown,
  CircleHelp,
  FileCheck2,
  Folder,
  Home,
  Layers3,
  Leaf,
  LogOut,
  Menu,
  QrCode,
  Search,
  Upload,
  UserRound,
  X,
} from 'lucide-react';
import { useState } from 'react';
import { useLearner } from './learner-context';

const base = '/dashboard/learner';
const sections = [
  { label: 'My Dashboard', href: base, icon: Home },
  { label: 'Tiered Catalogue', href: `${base}/courses`, icon: Layers3 },
  { label: 'Field Uploads', href: `${base}/assignments`, icon: Upload },
  { label: 'QR Portfolios', href: `${base}/portfolio`, icon: QrCode },
  { label: 'Resource Hub', href: `${base}/eligibility`, icon: Folder },
];
const tabs = [
  { label: 'Dashboard', href: base },
  { label: 'My Courses', href: `${base}/courses` },
  { label: 'Practical Assignments', href: `${base}/assignments` },
  { label: 'Merit & Hub Eligibility', href: `${base}/eligibility` },
  { label: 'Funder Checklist', href: `${base}/checklist` },
];
const railItems = [
  { label: 'Dashboard', href: base, icon: Home },
  { label: 'Catalogue', href: `${base}/courses`, icon: Search },
  { label: 'Practical Assignments', href: `${base}/assignments`, icon: Activity },
  { label: 'Merit & Hub Eligibility', href: `${base}/eligibility`, icon: BarChart3 },
  { label: 'Funder Checklist', href: `${base}/checklist`, icon: FileCheck2 },
  { label: 'Learner Profile', href: `${base}/eligibility`, icon: UserRound },
  { label: 'Certificates', href: `${base}/portfolio`, icon: QrCode },
];

export function DashboardShell({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const [mobileOpen, setMobileOpen] = useState(false);
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);
  const { learner, courses, sidebarCourses, signOut } = useLearner();

  const isActive = (href: string) =>
    href === base ? pathname === base : pathname.startsWith(href);
  const activeRailIndex = railItems.findIndex((item) => isActive(item.href));

  const nextCourse =
    courses.find((c) => c.enrolled && c.progress > 0 && !c.verified) ||
    courses.find((c) => c.enrolled && !c.verified) ||
    courses[0];
  const nextSlug = nextCourse?.slug ?? 'spinach-production';

  return (
    <div
      className={`dashboard-frame ${
        sidebarCollapsed ? 'sidebar-collapsed' : ''
      }`}
    >
      <aside className={`sidebar ${mobileOpen ? 'sidebar-open' : ''}`}>
        <div className="icon-rail">
          <button
            type="button"
            className={`brand-mark ${
              sidebarCollapsed ? 'brand-mark-collapsed' : ''
            }`}
            onClick={() => setSidebarCollapsed((prev) => !prev)}
            aria-expanded={!sidebarCollapsed}
            aria-controls="pulabase-context-sidebar"
            aria-label={
              sidebarCollapsed
                ? 'Expand pulaBase side panel'
                : 'Collapse pulaBase side panel'
            }
            title={
              sidebarCollapsed
                ? 'Expand pulaBase menu'
                : 'Collapse pulaBase menu'
            }
          >
            <Leaf size={25} strokeWidth={2.6} />
          </button>
          <nav className="rail-nav" aria-label="Quick navigation">
            {railItems.map(({ label, href, icon: Icon }, i) => (
              <Link
                key={label}
                href={href}
                onClick={() => setMobileOpen(false)}
                className={`rail-link ${
                  i === activeRailIndex ? 'rail-active' : ''
                }`}
                aria-label={label}
                title={label}
              >
                <Icon size={21} />
              </Link>
            ))}
          </nav>
          <div className="rail-bottom">
            <Link
              href={`${base}/checklist`}
              className="rail-link"
              aria-label="Funder help"
              title="Funder checklist"
            >
              <CircleHelp size={21} />
            </Link>
            <button
              onClick={signOut}
              className="rail-link"
              aria-label="Sign out or switch learner"
              title="Switch account / Sign out"
            >
              <LogOut size={20} />
            </button>
          </div>
        </div>
        <div
          id="pulabase-context-sidebar"
          className="context-sidebar"
          aria-hidden={sidebarCollapsed}
        >
          <div className="wordmark">
            <span>pula</span>
            <b>Base</b>
          </div>
          <div className="section-heading">
            Agricultural Skills <ChevronDown size={17} />
          </div>
          <nav className="context-nav" aria-label="Learner workspace">
            {sections.map(({ label, href, icon: Icon }) => (
              <Link
                key={label}
                href={href}
                onClick={() => setMobileOpen(false)}
                className={`context-link ${
                  isActive(href) ? 'context-active' : ''
                }`}
              >
                <Icon size={19} />
                <span>{label}</span>
              </Link>
            ))}
          </nav>
          <div className="sidebar-rule" />
          <div className="eyebrow side-eyebrow">Active courses</div>
          <div className="active-courses">
            {sidebarCourses.map((course) => (
              <Link
                key={course.id}
                href={`${base}/courses/${course.slug}`}
                onClick={() => setMobileOpen(false)}
                className="side-course"
              >
                <span>
                  <b>{course.title}</b>
                  <small>
                    {course.tier} · {course.progress}%
                  </small>
                </span>
                <span
                  className={`mini-ring ${
                    course.progress === 100 ? 'ring-done' : ''
                  }`}
                  style={
                    { '--progress': `${course.progress}%` } as React.CSSProperties
                  }
                >
                  {course.progress === 100 ? (
                    <Check size={13} />
                  ) : (
                    `${course.progress}%`
                  )}
                </span>
              </Link>
            ))}
          </div>
          <div className="promo-card">
            <div className="promo-icon">
              <Leaf size={20} />
            </div>
            <b>Get Base-Eligible!</b>
            <p>Explore physical stalls & delivery networks.</p>
            <Link href={`${base}/eligibility`} className="promo-link">
              Explore Bases <span>↗</span>
            </Link>
            <div className="promo-land" aria-hidden="true">
              <span>⌂</span>
              <span>▰</span>
            </div>
          </div>
        </div>
        <button
          className="mobile-close"
          onClick={() => setMobileOpen(false)}
          aria-label="Close menu"
        >
          <X size={19} />
        </button>
      </aside>
      {mobileOpen && (
        <button
          className="mobile-scrim"
          onClick={() => setMobileOpen(false)}
          aria-label="Close navigation"
        />
      )}
      <main className="main-area">
        <header className="top-header">
          <button
            className="mobile-menu"
            onClick={() => setMobileOpen(true)}
            aria-label="Open menu"
          >
            <Menu size={22} />
          </button>
          <div className="learner-identity">
            <div className="avatar">{learner.initials}</div>
            <div>
              <h1>{learner.full_name}</h1>
              <span className="status-badge">
                <span>✓</span> Status: {learner.learner_status_badge}
              </span>
            </div>
          </div>
          <div className="header-actions">
            <Link href={`${base}/assignments`} className="button button-outline">
              <Upload size={17} /> Upload Proof
            </Link>
            <Link
              href={`${base}/courses/${nextSlug}`}
              className="button button-primary"
            >
              <BookOpen size={17} /> Next Lesson <span>→</span>
            </Link>
          </div>
        </header>
        <nav className="tab-bar" aria-label="Learner sections">
          {tabs.map((tab) => (
            <Link
              key={tab.href}
              href={tab.href}
              className={`tab-link ${
                isActive(tab.href) ? 'tab-current' : ''
              }`}
            >
              {tab.label}
            </Link>
          ))}
        </nav>
        <div className="page-content">{children}</div>
      </main>
    </div>
  );
}
