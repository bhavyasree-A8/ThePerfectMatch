"use client";

import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import { useMemo, useState, type FormEvent } from "react";
import { useAuth } from "@/components/AuthProvider";
import { BrandSymbol } from "@/components/BrandMark";
import { sanitizeNextPath } from "@/lib/authRedirect";

type AuthTab = "signin" | "signup";

const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

export function AuthPageClient() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const safeNext = useMemo(() => sanitizeNextPath(searchParams.get("next"), "/"), [searchParams]);

  const {
    authMode,
    authReady,
    isAuthenticated,
    user,
    authNotice,
    clearAuthNotice,
    signInWithPassword,
    signUpWithPassword,
    signOut,
  } = useAuth();

  const [activeTab, setActiveTab] = useState<AuthTab>("signin");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [formError, setFormError] = useState<string | null>(null);
  const [confirmationMessage, setConfirmationMessage] = useState<string | null>(null);

  const switchTab = (tab: AuthTab) => {
    setActiveTab(tab);
    setFormError(null);
    setConfirmationMessage(null);
  };

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setFormError(null);
    setConfirmationMessage(null);
    clearAuthNotice();

    const trimmedEmail = email.trim();
    if (!EMAIL_RE.test(trimmedEmail)) {
      setFormError("Please enter a valid email address.");
      return;
    }
    if (!password) {
      setFormError("Please enter your password.");
      return;
    }

    if (activeTab === "signup") {
      if (password.length < 8) {
        setFormError("Password must be at least 8 characters long.");
        return;
      }
      if (password !== confirmPassword) {
        setFormError("Passwords do not match.");
        return;
      }
    }

    setSubmitting(true);
    try {
      const result =
        activeTab === "signin"
          ? await signInWithPassword(trimmedEmail, password)
          : await signUpWithPassword(trimmedEmail, password);

      if (!result.ok) {
        setFormError(result.error ?? "Authentication failed. Please try again.");
        return;
      }

      if (activeTab === "signup" && result.needsEmailConfirmation) {
        setConfirmationMessage(
          `Account created for ${trimmedEmail}. Please check your inbox to confirm your email address before signing in.`,
        );
        setPassword("");
        setConfirmPassword("");
        setActiveTab("signin");
        return;
      }

      router.replace(safeNext);
    } finally {
      setSubmitting(false);
    }
  };

  if (!authReady) {
    return (
      <div className="mx-auto max-w-md rounded-2xl border border-[#E6E4F2] bg-white p-8 shadow-sm">
        <div className="space-y-4">
          <div className="h-9 w-9 animate-pulse rounded-xl bg-[#EDE9FF]" />
          <div className="h-6 w-48 animate-pulse rounded-md bg-[#EDE9FF]" />
          <div className="h-4 w-full animate-pulse rounded-md bg-[#F2F1FA]" />
          <div className="h-11 w-full animate-pulse rounded-xl bg-[#F2F1FA]" />
          <div className="h-11 w-full animate-pulse rounded-xl bg-[#F2F1FA]" />
        </div>
      </div>
    );
  }

  if (authMode === "local_dev") {
    return (
      <div className="mx-auto max-w-xl space-y-6">
        <section className="rounded-2xl border border-[#E6E4F2] bg-white p-6 shadow-sm sm:p-8">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div className="flex items-center gap-3">
              <span className="flex h-11 w-11 items-center justify-center rounded-xl bg-[#EDE9FF]">
                <BrandSymbol className="h-7 w-7" />
              </span>
              <div>
                <h1 className="text-xl font-bold tracking-tight text-[#17152D]">
                  Local Development Workspace
                </h1>
                <p className="text-xs text-[#5E5A7B]">
                  ThePerfectMatch<span className="text-[#6C55E8]">.</span> &middot; Authentication
                  Status
                </p>
              </div>
            </div>

            <span className="inline-flex items-center gap-1.5 rounded-lg border border-amber-200 bg-amber-50 px-3 py-1 text-xs font-semibold text-amber-900">
              <span className="h-1.5 w-1.5 rounded-full bg-amber-500" aria-hidden="true" />
              AUTH_MODE=local_dev
            </span>
          </div>

          <div className="mt-6 rounded-xl border border-[#E6E4F2] bg-[#F8F8FC] p-4 text-sm leading-relaxed text-[#3A3759]">
            <p className="font-semibold text-[#17152D]">
              Sign-in and registration are disabled in local development mode.
            </p>
            <p className="mt-1.5">
              Supabase browser credentials (<code className="font-mono text-xs">NEXT_PUBLIC_SUPABASE_URL</code>{" "}
              and <code className="font-mono text-xs">NEXT_PUBLIC_SUPABASE_ANON_KEY</code>) are not
              configured, so ThePerfectMatch will not simulate fake registration or login. API
              requests run directly against the local FastAPI backend under the{" "}
              <code className="rounded bg-white px-1.5 py-0.5 font-mono text-xs text-[#17152D]">
                local-dev-user
              </code>{" "}
              workspace.
            </p>
          </div>

          {authNotice && (
            <div
              role="alert"
              className="mt-4 rounded-xl border border-amber-200 bg-amber-50 p-4 text-xs leading-relaxed text-amber-900"
            >
              {authNotice}
            </div>
          )}

          <div className="mt-6 flex flex-wrap items-center gap-3">
            <Link
              href={safeNext === "/" ? "/profile" : safeNext}
              className="inline-flex items-center justify-center gap-2 rounded-xl bg-[#6C55E8] px-5 py-2.5 text-sm font-semibold text-white shadow-xs transition hover:bg-[#5943D3]"
            >
              {safeNext === "/" ? "Go to Profile & Resume" : `Continue to ${safeNext}`}
            </Link>
            <Link
              href="/"
              className="rounded-xl border border-[#D9D5EE] bg-white px-4 py-2.5 text-sm font-semibold text-[#17152D] transition hover:bg-[#F8F8FC]"
            >
              Back to Home
            </Link>
          </div>
        </section>

        <section className="rounded-2xl border border-[#E6E4F2] bg-white p-6 shadow-xs">
          <h2 className="text-sm font-semibold text-[#17152D]">
            Enabling Real Supabase Authentication
          </h2>
          <p className="mt-1.5 text-xs leading-relaxed text-[#5E5A7B]">
            To test real user accounts and JWT verification locally, configure Supabase public keys
            in <code className="font-mono text-[#3A3759]">frontend/.env.local</code> and set{" "}
            <code className="font-mono text-[#3A3759]">AUTH_MODE=supabase</code> on the backend:
          </p>
          <ul className="mt-3 space-y-1.5 text-xs text-[#3A3759]">
            <li>
              <code className="font-mono text-[#17152D]">NEXT_PUBLIC_SUPABASE_URL</code> — Your
              Supabase project URL
            </li>
            <li>
              <code className="font-mono text-[#17152D]">NEXT_PUBLIC_SUPABASE_ANON_KEY</code> —
              Public anonymous client key (never place service-role keys in frontend env vars)
            </li>
          </ul>
        </section>
      </div>
    );
  }

  if (isAuthenticated && user) {
    return (
      <div className="mx-auto max-w-md rounded-2xl border border-[#E6E4F2] bg-white p-8 text-center shadow-sm">
        <div className="mx-auto mb-4 flex h-12 w-12 items-center justify-center rounded-xl bg-emerald-50 text-emerald-700">
          <svg className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M5 13l4 4L19 7"
            />
          </svg>
        </div>

        <h1 className="text-xl font-bold tracking-tight text-[#17152D]">You&apos;re signed in</h1>
        <p className="mt-2 text-sm text-[#4B4869]">
          Active account:{" "}
          <span className="font-semibold text-[#17152D]">{user.email ?? user.displayName}</span>
        </p>

        <div className="mt-6 flex flex-wrap justify-center gap-3">
          <Link
            href={safeNext}
            className="rounded-xl bg-[#6C55E8] px-5 py-2.5 text-sm font-semibold text-white shadow-xs transition hover:bg-[#5943D3]"
          >
            Continue
          </Link>
          <button
            type="button"
            onClick={() => void signOut()}
            className="rounded-xl border border-[#D9D5EE] bg-white px-4 py-2.5 text-sm font-semibold text-[#17152D] transition hover:bg-[#F8F8FC]"
          >
            Sign Out
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="mx-auto max-w-md">
      <div className="rounded-2xl border border-[#E6E4F2] bg-white p-6 shadow-sm sm:p-8">
        <div className="flex items-center gap-3">
          <span className="flex h-10 w-10 items-center justify-center rounded-xl bg-[#EDE9FF]">
            <BrandSymbol className="h-6 w-6" />
          </span>
          <div>
            <h1 className="text-xl font-bold tracking-tight text-[#17152D]">
              {activeTab === "signin" ? "Sign in to ThePerfectMatch." : "Create your account"}
            </h1>
            <p className="text-xs text-[#5E5A7B]">
              Secured with Supabase Auth &middot; Private candidate data
            </p>
          </div>
        </div>

        {/* Mode Tabs */}
        <div
          role="tablist"
          aria-label="Authentication mode"
          className="mt-6 grid grid-cols-2 rounded-xl border border-[#E6E4F2] bg-[#F8F8FC] p-1"
        >
          <button
            type="button"
            role="tab"
            aria-selected={activeTab === "signin"}
            onClick={() => switchTab("signin")}
            className={`rounded-lg py-2 text-sm font-semibold transition ${
              activeTab === "signin"
                ? "bg-white text-[#17152D] shadow-xs"
                : "text-[#5E5A7B] hover:text-[#17152D]"
            }`}
          >
            Sign In
          </button>
          <button
            type="button"
            role="tab"
            aria-selected={activeTab === "signup"}
            onClick={() => switchTab("signup")}
            className={`rounded-lg py-2 text-sm font-semibold transition ${
              activeTab === "signup"
                ? "bg-white text-[#17152D] shadow-xs"
                : "text-[#5E5A7B] hover:text-[#17152D]"
            }`}
          >
            Sign Up
          </button>
        </div>

        {(authNotice || formError) && (
          <div
            role="alert"
            aria-live="polite"
            className="mt-5 rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-800"
          >
            {formError ?? authNotice}
          </div>
        )}

        {confirmationMessage && (
          <div
            role="status"
            aria-live="polite"
            className="mt-5 rounded-xl border border-emerald-200 bg-emerald-50 px-4 py-3 text-sm text-emerald-800"
          >
            {confirmationMessage}
          </div>
        )}

        <form onSubmit={(e) => void handleSubmit(e)} noValidate className="mt-6 space-y-4">
          <div>
            <label htmlFor="auth-email" className="block text-xs font-semibold text-[#3A3759]">
              Email address
            </label>
            <input
              id="auth-email"
              name="email"
              type="email"
              autoComplete="email"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="you@example.com"
              className="mt-1.5 w-full rounded-xl border border-[#D9D5EE] bg-white px-3.5 py-2.5 text-sm text-[#17152D] placeholder:text-[#8E8AA8] focus:border-[#6C55E8] focus:ring-2 focus:ring-[#EDE9FF] focus:outline-none"
            />
          </div>

          <div>
            <div className="flex items-center justify-between">
              <label
                htmlFor="auth-password"
                className="block text-xs font-semibold text-[#3A3759]"
              >
                Password
              </label>
              <button
                type="button"
                onClick={() => setShowPassword((prev) => !prev)}
                className="text-xs font-medium text-[#6C55E8] hover:text-[#5943D3]"
              >
                {showPassword ? "Hide" : "Show"}
              </button>
            </div>
            <input
              id="auth-password"
              name="password"
              type={showPassword ? "text" : "password"}
              autoComplete={activeTab === "signin" ? "current-password" : "new-password"}
              required
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder={activeTab === "signup" ? "At least 8 characters" : "Enter your password"}
              className="mt-1.5 w-full rounded-xl border border-[#D9D5EE] bg-white px-3.5 py-2.5 text-sm text-[#17152D] placeholder:text-[#8E8AA8] focus:border-[#6C55E8] focus:ring-2 focus:ring-[#EDE9FF] focus:outline-none"
            />
          </div>

          {activeTab === "signup" && (
            <div>
              <label
                htmlFor="auth-confirm-password"
                className="block text-xs font-semibold text-[#3A3759]"
              >
                Confirm password
              </label>
              <input
                id="auth-confirm-password"
                name="confirmPassword"
                type={showPassword ? "text" : "password"}
                autoComplete="new-password"
                required
                value={confirmPassword}
                onChange={(e) => setConfirmPassword(e.target.value)}
                placeholder="Re-enter your password"
                className="mt-1.5 w-full rounded-xl border border-[#D9D5EE] bg-white px-3.5 py-2.5 text-sm text-[#17152D] placeholder:text-[#8E8AA8] focus:border-[#6C55E8] focus:ring-2 focus:ring-[#EDE9FF] focus:outline-none"
              />
            </div>
          )}

          <button
            type="submit"
            disabled={submitting}
            className="mt-2 flex w-full items-center justify-center gap-2 rounded-xl bg-[#6C55E8] px-4 py-2.5 text-sm font-semibold text-white shadow-xs transition hover:bg-[#5943D3] disabled:cursor-not-allowed disabled:opacity-60"
          >
            {submitting
              ? activeTab === "signin"
                ? "Signing in..."
                : "Creating account..."
              : activeTab === "signin"
                ? "Sign In"
                : "Create Account"}
          </button>
        </form>
      </div>
    </div>
  );
}
