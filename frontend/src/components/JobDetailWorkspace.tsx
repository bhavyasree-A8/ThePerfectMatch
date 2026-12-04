"use client";

import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { useCallback, useEffect, useMemo, useState } from "react";
import { useAuth } from "@/components/AuthProvider";
import { BrandSymbol } from "@/components/BrandMark";
import {
  formatExperienceLevel,
  formatRoleCategory,
  formatWorkMode,
  isSafeHttpUrl,
  MatchExplanationCard,
  VerificationBadge,
} from "@/components/JobMatchUi";
import { ApiRequestError, fetchJobDetail, saveJob, unsaveJob } from "@/lib/api";
import type { JobDetailResponse } from "@/lib/types";

function parseJobId(raw: string | null): number | null {
  if (!raw) return null;
  const trimmed = raw.trim();
  if (!/^\d+$/.test(trimmed)) return null;
  const parsed = Number.parseInt(trimmed, 10);
  return Number.isSafeInteger(parsed) && parsed > 0 ? parsed : null;
}

export function JobDetailWorkspace() {
  const searchParams = useSearchParams();
  const jobId = useMemo(() => parseJobId(searchParams.get("id")), [searchParams]);

  const { authMode, authReady, isAuthenticated, accessToken, handleUnauthorized } = useAuth();

  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [job, setJob] = useState<JobDetailResponse | null>(null);
  const [savingPending, setSavingPending] = useState(false);
  const [actionError, setActionError] = useState<string | null>(null);

  const loadDetail = useCallback(async () => {
    if (jobId === null) {
      setLoading(false);
      setLoadError("No valid job ID was specified.");
      return;
    }
    if (!authReady) {
      return;
    }
    if (authMode === "supabase" && !isAuthenticated) {
      return;
    }

    setLoading(true);
    setLoadError(null);
    setActionError(null);

    try {
      const detail = await fetchJobDetail(jobId, {
        token: accessToken,
        onUnauthorized: handleUnauthorized,
      });
      setJob(detail);
    } catch (error) {
      if (error instanceof ApiRequestError) {
        setLoadError(error.detail);
      } else {
        setLoadError("Unable to load job details.");
      }
    } finally {
      setLoading(false);
    }
  }, [accessToken, authMode, authReady, handleUnauthorized, isAuthenticated, jobId]);

  useEffect(() => {
    let active = true;
    const timer = setTimeout(() => {
      if (active) {
        void loadDetail();
      }
    }, 0);
    return () => {
      active = false;
      clearTimeout(timer);
    };
  }, [loadDetail]);

  const handleToggleSave = async () => {
    if (!job) return;
    setActionError(null);
    setSavingPending(true);
    try {
      const result = job.is_saved
        ? await unsaveJob(job.id, { token: accessToken, onUnauthorized: handleUnauthorized })
        : await saveJob(job.id, { token: accessToken, onUnauthorized: handleUnauthorized });
      setJob((prev) =>
        prev ? { ...prev, is_saved: result.is_saved, saved_at: result.saved_at } : prev,
      );
    } catch (error) {
      if (error instanceof ApiRequestError) {
        setActionError(error.detail);
      } else {
        setActionError("Unable to update saved status.");
      }
    } finally {
      setSavingPending(false);
    }
  };

  if (loading) {
    return (
      <div className="space-y-6">
        <div className="h-8 w-40 animate-pulse rounded-lg bg-white" />
        <div className="h-48 animate-pulse rounded-2xl border border-[#E6E4F2] bg-white" />
        <div className="h-64 animate-pulse rounded-2xl border border-[#E6E4F2] bg-white" />
      </div>
    );
  }

  if (loadError || !job) {
    return (
      <div
        role="alert"
        className="mx-auto max-w-xl rounded-2xl border border-rose-200 bg-rose-50 p-6 text-sm text-rose-800"
      >
        <h1 className="text-base font-semibold">Unable to display job</h1>
        <p className="mt-1">{loadError ?? "Job listing not found."}</p>
        <div className="mt-4 flex flex-wrap gap-3">
          {jobId !== null && (
            <button
              type="button"
              onClick={() => void loadDetail()}
              className="rounded-xl bg-rose-700 px-4 py-2 text-xs font-semibold text-white transition hover:bg-rose-800"
            >
              Retry
            </button>
          )}
          <Link
            href="/jobs"
            className="rounded-xl border border-rose-300 bg-white px-4 py-2 text-xs font-semibold text-rose-800 transition hover:bg-rose-100"
          >
            Back to Job Discovery
          </Link>
        </div>
      </div>
    );
  }

  const safeApplyUrl = isSafeHttpUrl(job.external_apply_url) ? job.external_apply_url : null;
  const safeSourceUrl = isSafeHttpUrl(job.source_url) ? job.source_url : null;

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <Link
          href="/jobs"
          className="inline-flex items-center gap-1.5 text-sm font-semibold text-[#4B4869] transition hover:text-[#6C55E8]"
        >
          <svg className="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M15 19l-7-7 7-7"
            />
          </svg>
          Back to Job Discovery
        </Link>

        <Link
          href="/jobs?saved=true"
          className="text-xs font-semibold text-[#6C55E8] hover:text-[#5943D3]"
        >
          View Saved Jobs
        </Link>
      </div>

      {/* Header card */}
      <section className="rounded-2xl border border-[#E6E4F2] bg-white p-6 shadow-xs sm:p-8">
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div className="space-y-2">
            <div className="flex flex-wrap items-center gap-2">
              <span className="inline-flex items-center gap-1.5 text-xs font-semibold text-[#6C55E8]">
                <BrandSymbol className="h-4 w-4" />
                {formatRoleCategory(job.role_category)}
              </span>
              <span className="rounded-md bg-[#EDE9FF] px-2.5 py-0.5 text-xs font-semibold text-[#6C55E8]">
                {formatWorkMode(job.work_mode)}
              </span>
              <span className="rounded-md border border-[#E6E4F2] bg-[#F8F8FC] px-2.5 py-0.5 text-xs font-medium text-[#4B4869]">
                {formatExperienceLevel(job.experience_level)}
              </span>
              <VerificationBadge status={job.verification_status} />
            </div>

            <h1 className="text-2xl font-bold tracking-tight text-[#17152D] sm:text-3xl">
              {job.title}
            </h1>

            <p className="text-sm text-[#4B4869] sm:text-base">
              <span className="font-semibold text-[#17152D]">{job.company}</span> &middot;{" "}
              {job.location} &middot;{" "}
              <span>
                {job.min_experience_years}
                {job.max_experience_years !== null ? `–${job.max_experience_years}` : "+"} years
                experience
              </span>
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-2.5">
            <button
              type="button"
              disabled={savingPending}
              onClick={() => void handleToggleSave()}
              aria-pressed={job.is_saved}
              className={`rounded-xl border px-4 py-2.5 text-sm font-semibold transition disabled:cursor-not-allowed disabled:opacity-50 ${
                job.is_saved
                  ? "border-[#CFC8F0] bg-[#EDE9FF] text-[#4E3AB8] hover:bg-[#E1DAFF]"
                  : "border-[#D9D5EE] bg-white text-[#17152D] hover:bg-[#F8F8FC]"
              }`}
            >
              {savingPending ? "Updating..." : job.is_saved ? "Saved" : "Save Job"}
            </button>

            {safeApplyUrl && (
              <a
                href={safeApplyUrl}
                target="_blank"
                rel="noopener noreferrer"
                className="inline-flex items-center gap-2 rounded-xl bg-[#6C55E8] px-5 py-2.5 text-sm font-semibold text-white shadow-xs transition hover:bg-[#5943D3]"
              >
                Apply on Company Careers
                <svg className="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M14 5h5m0 0v5m0-5L10 14M5 10v9a1 1 0 001 1h9"
                  />
                </svg>
              </a>
            )}
          </div>
        </div>

        {actionError && (
          <div
            role="alert"
            className="mt-4 rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-800"
          >
            {actionError}
          </div>
        )}

        <p className="mt-5 text-sm leading-relaxed text-[#3A3759] sm:text-base">{job.summary}</p>
      </section>

      {/* Match Score & Skill Explanation */}
      <MatchExplanationCard match={job.match} />

      {/* Full Description & Required/Preferred Skills */}
      <div className="grid gap-6 lg:grid-cols-12">
        <section className="rounded-2xl border border-[#E6E4F2] bg-white p-6 shadow-xs lg:col-span-8">
          <h2 className="text-lg font-semibold text-[#17152D]">Role Description</h2>
          <p className="mt-3 whitespace-pre-line text-sm leading-relaxed text-[#3A3759]">
            {job.description}
          </p>

          <div className="mt-6 grid gap-4 border-t border-[#F0EEF8] pt-5 sm:grid-cols-2">
            <div>
              <h3 className="text-xs font-semibold tracking-wide text-[#4B4869] uppercase">
                All Required Skills
              </h3>
              <div className="mt-2 flex flex-wrap gap-1.5">
                {job.required_skills.map((skill) => (
                  <span
                    key={skill}
                    className="rounded-md border border-[#E6E4F2] bg-[#F8F8FC] px-2.5 py-1 text-xs font-medium text-[#17152D]"
                  >
                    {skill}
                  </span>
                ))}
              </div>
            </div>

            <div>
              <h3 className="text-xs font-semibold tracking-wide text-[#4B4869] uppercase">
                Preferred Skills
              </h3>
              <div className="mt-2 flex flex-wrap gap-1.5">
                {job.preferred_skills.length === 0 ? (
                  <span className="text-xs text-[#5E5A7B]">None specified.</span>
                ) : (
                  job.preferred_skills.map((skill) => (
                    <span
                      key={skill}
                      className="rounded-md border border-[#E6E4F2] bg-[#F8F8FC] px-2.5 py-1 text-xs font-medium text-[#4B4869]"
                    >
                      {skill}
                    </span>
                  ))
                )}
              </div>
            </div>
          </div>
        </section>

        {/* Provenance & Candidate Control */}
        <aside className="space-y-4 rounded-2xl border border-[#E6E4F2] bg-white p-6 shadow-xs lg:col-span-4">
          <h2 className="text-base font-semibold text-[#17152D]">Listing Provenance</h2>

          <dl className="space-y-3 text-xs">
            <div>
              <dt className="font-semibold text-[#4B4869]">Verification Status</dt>
              <dd className="mt-1">
                <VerificationBadge status={job.verification_status} />
              </dd>
            </div>

            <div>
              <dt className="font-semibold text-[#4B4869]">Verified Date</dt>
              <dd className="mt-0.5 text-[#17152D]">
                {job.verified_at ?? "Not live-verified (curated evaluation data)"}
              </dd>
            </div>

            {job.verification_notes && (
              <div>
                <dt className="font-semibold text-[#4B4869]">Notes</dt>
                <dd className="mt-0.5 leading-relaxed text-[#3A3759]">{job.verification_notes}</dd>
              </div>
            )}

            {safeSourceUrl && (
              <div>
                <dt className="font-semibold text-[#4B4869]">Official Career Source</dt>
                <dd className="mt-1 break-all">
                  <a
                    href={safeSourceUrl}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="font-medium text-[#6C55E8] underline hover:text-[#5943D3]"
                  >
                    {safeSourceUrl}
                  </a>
                </dd>
              </div>
            )}
          </dl>

          <div className="rounded-xl border border-[#EFEDF8] bg-[#F8F8FC] p-3.5 text-xs leading-relaxed text-[#4B4869]">
            ThePerfectMatch never submits applications automatically. Review requirements above and
            apply directly on the company&apos;s official career site.
          </div>
        </aside>
      </div>
    </div>
  );
}
