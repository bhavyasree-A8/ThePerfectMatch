"use client";

import Link from "next/link";
import { useAuth } from "@/components/AuthProvider";

export function LandingHeroCtas() {
  const { authMode, authReady, isAuthenticated } = useAuth();

  const getStartedHref =
    authReady && authMode === "supabase" && !isAuthenticated
      ? "/auth?next=%2Fprofile"
      : "/profile";

  const primaryLabel = "Get Started";

  return (
    <div className="flex flex-wrap items-center gap-3.5">
      <Link
        href={getStartedHref}
        className="inline-flex items-center justify-center gap-2 rounded-xl bg-[#6C55E8] px-6 py-3 text-sm font-semibold text-white shadow-sm shadow-[#6C55E8]/25 transition hover:bg-[#5943D3] focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[#6C55E8]"
      >
        {primaryLabel}
        <svg className="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
          <path
            strokeLinecap="round"
            strokeLinejoin="round"
            strokeWidth={2}
            d="M13 7l5 5m0 0l-5 5m5-5H6"
          />
        </svg>
      </Link>

      <Link
        href="/jobs"
        className="inline-flex items-center justify-center gap-2 rounded-xl border border-[#D9D5EE] bg-white px-6 py-3 text-sm font-semibold text-[#17152D] shadow-xs transition hover:border-[#6C55E8]/40 hover:bg-[#EDE9FF]/40"
      >
        Explore Jobs
      </Link>
    </div>
  );
}
