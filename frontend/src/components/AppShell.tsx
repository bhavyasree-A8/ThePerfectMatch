"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useState, type ReactNode } from "react";
import { useAuth } from "@/components/AuthProvider";
import { BrandMark } from "@/components/BrandMark";

interface NavItem {
  href: string;
  label: string;
  matchPrefix?: string;
}

const NAV_ITEMS: NavItem[] = [
  { href: "/", label: "Overview" },
  { href: "/jobs", label: "Discover Jobs", matchPrefix: "/jobs" },
  { href: "/jobs?saved=true", label: "Saved" },
  { href: "/profile", label: "Profile & Resume", matchPrefix: "/profile" },
  { href: "/auth", label: "Workspace & Auth" },
];

export function AppShell({
  children,
  fullWidth = false,
}: {
  children: ReactNode;
  fullWidth?: boolean;
}) {
  const pathname = usePathname();
  const { authMode, authReady, isAuthenticated, user, authNotice, clearAuthNotice, signOut } =
    useAuth();
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  const isActive = (item: NavItem): boolean => {
    if (item.href === "/") {
      return pathname === "/";
    }
    if (item.href.includes("?")) {
      return false;
    }
    if (item.matchPrefix) {
      return pathname.startsWith(item.matchPrefix);
    }
    return pathname === item.href;
  };

  return (
    <div className="flex min-h-screen flex-col bg-[#F8F8FC] text-[#17152D]">
      <header className="sticky top-0 z-30 border-b border-[#E6E4F2] bg-white/85 backdrop-blur-md">
        <div className="mx-auto flex h-16 max-w-6xl items-center justify-between gap-4 px-4 sm:px-6">
          <div className="flex items-center gap-7">
            <Link href="/" className="group inline-flex items-center">
              <BrandMark size="md" />
            </Link>

            <nav className="hidden items-center gap-1 md:flex" aria-label="Primary navigation">
              {NAV_ITEMS.map((item) => {
                const active = isActive(item);
                return (
                  <Link
                    key={item.href}
                    href={item.href}
                    className={`rounded-lg px-3 py-1.5 text-sm font-medium transition ${
                      active
                        ? "bg-[#EDE9FF] text-[#6C55E8]"
                        : "text-[#4B4869] hover:bg-[#F2F1FA] hover:text-[#17152D]"
                    }`}
                  >
                    {item.label}
                  </Link>
                );
              })}
            </nav>
          </div>

          <div className="hidden items-center gap-3 md:flex">
            {authMode === "local_dev" ? (
              <Link
                href="/auth"
                title="Running with backend AUTH_MODE=local_dev (authentication disabled locally)"
                className="inline-flex items-center gap-1.5 rounded-lg border border-amber-200/90 bg-amber-50/90 px-3 py-1.5 text-xs font-medium text-amber-900 transition hover:bg-amber-100/80"
              >
                <span className="h-1.5 w-1.5 rounded-full bg-amber-500" aria-hidden="true" />
                Local Dev Mode
              </Link>
            ) : !authReady ? (
              <span className="h-8 w-28 animate-pulse rounded-lg bg-[#EDE9FF]" />
            ) : isAuthenticated && user ? (
              <div className="flex items-center gap-2.5">
                <Link
                  href="/auth"
                  className="max-w-48 truncate rounded-lg border border-[#E6E4F2] bg-[#F8F8FC] px-3 py-1.5 text-xs font-medium text-[#3A3759] transition hover:border-[#CFC8F0]"
                >
                  {user.email ?? user.displayName}
                </Link>
                <button
                  type="button"
                  onClick={() => void signOut()}
                  className="rounded-lg border border-[#D9D5EE] bg-white px-3 py-1.5 text-xs font-medium text-[#17152D] transition hover:bg-[#F8F8FC]"
                >
                  Sign Out
                </button>
              </div>
            ) : (
              <Link
                href="/auth"
                className="rounded-lg bg-[#6C55E8] px-4 py-1.5 text-sm font-medium text-white shadow-xs transition hover:bg-[#5943D3]"
              >
                Sign In
              </Link>
            )}
          </div>

          <button
            type="button"
            onClick={() => setMobileMenuOpen((prev) => !prev)}
            aria-expanded={mobileMenuOpen}
            aria-label="Toggle navigation menu"
            className="inline-flex items-center justify-center rounded-lg border border-[#E6E4F2] bg-white p-2 text-[#17152D] transition hover:bg-[#F8F8FC] md:hidden"
          >
            <svg className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              {mobileMenuOpen ? (
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth={2}
                  d="M6 18L18 6M6 6l12 12"
                />
              ) : (
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth={2}
                  d="M4 6h16M4 12h16M4 18h16"
                />
              )}
            </svg>
          </button>
        </div>

        {mobileMenuOpen && (
          <div className="border-t border-[#E6E4F2] bg-white px-4 py-3 md:hidden">
            <nav className="flex flex-col gap-1" aria-label="Mobile navigation">
              {NAV_ITEMS.map((item) => {
                const active = isActive(item);
                return (
                  <Link
                    key={item.href}
                    href={item.href}
                    onClick={() => setMobileMenuOpen(false)}
                    className={`rounded-lg px-3 py-2 text-sm font-medium ${
                      active
                        ? "bg-[#EDE9FF] text-[#6C55E8]"
                        : "text-[#3A3759] hover:bg-[#F8F8FC]"
                    }`}
                  >
                    {item.label}
                  </Link>
                );
              })}
            </nav>

            <div className="mt-3 border-t border-[#F0EEF8] pt-3">
              {authMode === "local_dev" ? (
                <Link
                  href="/auth"
                  onClick={() => setMobileMenuOpen(false)}
                  className="inline-flex items-center gap-1.5 rounded-lg border border-amber-200 bg-amber-50 px-3 py-1.5 text-xs font-medium text-amber-900"
                >
                  <span className="h-1.5 w-1.5 rounded-full bg-amber-500" aria-hidden="true" />
                  Local Dev Mode
                </Link>
              ) : isAuthenticated && user ? (
                <div className="flex items-center justify-between gap-2">
                  <span className="truncate text-xs font-medium text-[#3A3759]">
                    {user.email ?? user.displayName}
                  </span>
                  <button
                    type="button"
                    onClick={() => {
                      setMobileMenuOpen(false);
                      void signOut();
                    }}
                    className="rounded-lg border border-[#D9D5EE] bg-white px-3 py-1.5 text-xs font-medium text-[#17152D]"
                  >
                    Sign Out
                  </button>
                </div>
              ) : (
                <Link
                  href="/auth"
                  onClick={() => setMobileMenuOpen(false)}
                  className="block rounded-lg bg-[#6C55E8] px-3.5 py-2 text-center text-sm font-medium text-white"
                >
                  Sign In
                </Link>
              )}
            </div>
          </div>
        )}
      </header>

      {authNotice && (
        <div
          role="alert"
          className="border-b border-amber-200 bg-amber-50 px-4 py-2.5 text-sm text-amber-900"
        >
          <div className="mx-auto flex max-w-6xl items-center justify-between gap-4">
            <p>{authNotice}</p>
            <button
              type="button"
              onClick={clearAuthNotice}
              className="shrink-0 rounded-md px-2 py-1 text-xs font-semibold text-amber-900 hover:bg-amber-100"
            >
              Dismiss
            </button>
          </div>
        </div>
      )}

      <main className={fullWidth ? "w-full flex-1" : "mx-auto w-full max-w-6xl flex-1 px-4 py-8 sm:px-6"}>
        {children}
      </main>

      <footer className="border-t border-[#E6E4F2] bg-white py-6 text-xs text-[#5E5A7B]">
        <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-3 px-4 sm:px-6">
          <div className="flex items-center gap-2.5">
            <BrandMark size="sm" />
            <span>&middot;</span>
            <span>Find the job that&apos;s the perfect match for you.</span>
          </div>
          <span>Explainable deterministic matching &middot; Candidate-controlled applications</span>
        </div>
      </footer>
    </div>
  );
}
