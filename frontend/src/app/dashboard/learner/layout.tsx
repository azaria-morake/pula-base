import { DashboardShell } from '@/components/layout/dashboard-shell';
import { LearnerProvider } from '@/components/layout/learner-context';

export default function LearnerLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <LearnerProvider>
      <DashboardShell>{children}</DashboardShell>
    </LearnerProvider>
  );
}
