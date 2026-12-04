import { Suspense } from "react";
import { AppShell } from "@/components/AppShell";
import { JobDetailWorkspace } from "@/components/JobDetailWorkspace";
import { ProtectedGate } from "@/components/ProtectedGate";

function JobDetailFallback() {
  return (
    <div className="space-y-6">
      <div className="h-6 w-36 animate-pulse rounded bg-white" />
      <div className="h-44 animate-pulse rounded-2xl border border-[#E6E4F2] bg-white" />
      <div className="h-64 animate-pulse rounded-2xl border border-[#E6E4F2] bg-white" />
    </div>
  );
}

export default function JobDetailPage() {
  return (
    <AppShell>
      <ProtectedGate
        title="Sign in to view match details"
        description="Job match scores and explanations are computed privately against your saved profile."
      >
        <Suspense fallback={<JobDetailFallback />}>
          <JobDetailWorkspace />
        </Suspense>
      </ProtectedGate>
    </AppShell>
  );
}
