import { Suspense } from "react";
import { AppShell } from "@/components/AppShell";
import { AuthPageClient } from "@/components/AuthPageClient";

function AuthFallback() {
  return (
    <div className="mx-auto max-w-md rounded-2xl border border-[#E6E4F2] bg-white p-8 shadow-sm">
      <div className="space-y-4">
        <div className="h-9 w-9 animate-pulse rounded-xl bg-[#EDE9FF]" />
        <div className="h-6 w-48 animate-pulse rounded-md bg-[#EDE9FF]" />
        <div className="h-4 w-full animate-pulse rounded-md bg-[#F2F1FA]" />
        <div className="h-11 w-full animate-pulse rounded-xl bg-[#F2F1FA]" />
      </div>
    </div>
  );
}

export default function AuthPage() {
  return (
    <AppShell>
      <div className="py-4 sm:py-8">
        <Suspense fallback={<AuthFallback />}>
          <AuthPageClient />
        </Suspense>
      </div>
    </AppShell>
  );
}
