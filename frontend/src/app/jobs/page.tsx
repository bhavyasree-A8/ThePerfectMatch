import { Suspense } from "react";
import { AppShell } from "@/components/AppShell";
import { JobsWorkspace } from "@/components/JobsWorkspace";
import { ProtectedGate } from "@/components/ProtectedGate";

function JobsFallback() {
  return (
    <div className="space-y-6">
      <div className="h-16 w-72 animate-pulse rounded-xl bg-white" />
      <div className="h-36 w-full animate-pulse rounded-2xl border border-[#E6E4F2] bg-white" />
      <div className="grid gap-4 md:grid-cols-2">
        <div className="h-56 animate-pulse rounded-2xl border border-[#E6E4F2] bg-white" />
        <div className="h-56 animate-pulse rounded-2xl border border-[#E6E4F2] bg-white" />
      </div>
    </div>
  );
}

export default function JobsPage() {
  return (
    <AppShell>
      <ProtectedGate
        title="Sign in to explore matched jobs"
        description="Your personalized match scores and saved opportunities are scoped to your account."
      >
        <Suspense fallback={<JobsFallback />}>
          <JobsWorkspace />
        </Suspense>
      </ProtectedGate>
    </AppShell>
  );
}
