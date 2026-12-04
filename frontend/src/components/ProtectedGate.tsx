"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import type { ReactNode } from "react";
import { useAuth } from "@/components/AuthProvider";

interface ProtectedGateProps {
  children: ReactNode;
  title?: string;
  description?: string;
}

export function ProtectedGate({
  children,
  title = "Sign in to continue",
  description = "Your resume, candidate profile, and saved jobs are private to your account.",
}: ProtectedGateProps) {
  const pathname = usePathname();
  const { authMode, authReady, isAuthenticated, authNotice } = useAuth();

  if (!authReady) {
    return (
      <div className="mx-auto max-w-2xl rounded-2xl border border-zinc-200 bg-white p-8 shadow-xs">
        <div className="space-y-4">
          <div className="h-5 w-40 animate-pulse rounded bg-zinc-200" />
          <div className="h-4 w-3/4 animate-pulse rounded bg-zinc-100" />
          <div className="h-24 w-full animate-pulse rounded-xl bg-zinc-100" />
        </div>
      </div>
    );
  }

  if (authMode === "supabase" && !isAuthenticated) {
    const redirectTarget = pathname ? `?next=${encodeURIComponent(pathname)}` : "";
    return (
      <div className="mx-auto max-w-lg rounded-2xl border border-zinc-200 bg-white p-8 text-center shadow-sm">
        <div className="mx-auto mb-4 flex h-12 w-12 items-center justify-center rounded-full bg-indigo-50 text-indigo-600">
          <svg className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={1.8}
              d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z"
            />
          </svg>
        </div>
        <h1 className="text-xl font-semibold text-zinc-950">{title}</h1>
        <p className="mt-2 text-sm text-zinc-600">{description}</p>
        {authNotice && (
          <p className="mt-4 rounded-lg border border-amber-200 bg-amber-50 px-3 py-2 text-xs text-amber-800">
            {authNotice}
          </p>
        )}
        <div className="mt-6 flex justify-center gap-3">
          <Link
            href={`/auth${redirectTarget}`}
            className="rounded-lg bg-indigo-600 px-5 py-2.5 text-sm font-medium text-white shadow-xs transition hover:bg-indigo-700"
          >
            Sign In or Create Account
          </Link>
          <Link
            href="/"
            className="rounded-lg border border-zinc-300 bg-white px-4 py-2.5 text-sm font-medium text-zinc-700 transition hover:bg-zinc-50"
          >
            Back Home
          </Link>
        </div>
      </div>
    );
  }

  return <>{children}</>;
}
