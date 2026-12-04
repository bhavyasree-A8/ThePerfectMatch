"use client";

import Link from "next/link";
import {
  formatExperienceLevel,
  formatRoleCategory,
  formatWorkMode,
  isSafeHttpUrl,
  MatchScoreBadge,
  VerificationBadge,
} from "@/components/JobMatchUi";
import type { JobSummaryResponse } from "@/lib/types";

interface JobCardProps {
  job: JobSummaryResponse;
  savingPending: boolean;
  onToggleSave: (job: JobSummaryResponse) => void;
}

export function JobCard({ job, savingPending, onToggleSave }: JobCardProps) {
  const { match } = job;
  const breakdown = match.breakdown;
  const safeApplyUrl = isSafeHttpUrl(job.external_apply_url) ? job.external_apply_url : null;

  return (
    <article className="flex flex-col justify-between rounded-2xl border border-[#E6E4F2] bg-white p-5 shadow-xs transition hover:border-[#CFC8F0] hover:shadow-sm">
      <div>
        <div className="flex items-start justify-between gap-4">
          <div className="min-w-0 space-y-1.5">
            <div className="flex flex-wrap items-center gap-2">
              <span className="rounded-md bg-[#EDE9FF] px-2 py-0.5 text-[11px] font-semibold text-[#6C55E8]">
                {formatWorkMode(job.work_mode)} &middot;{" "}
                {formatExperienceLevel(job.experience_level)}
              </span>
              <span className="rounded-md border border-[#E6E4F2] bg-[#F8F8FC] px-2 py-0.5 text-[11px] font-medium text-[#4B4869]">
                {formatRoleCategory(job.role_category)}
              </span>
              <VerificationBadge status={job.verification_status} />
            </div>

            <h2 className="text-base font-semibold text-[#17152D] sm:text-lg">
              <Link
                href={`/jobs/detail?id=${job.id}`}
                className="transition hover:text-[#6C55E8]"
              >
                {job.title}
              </Link>
            </h2>

            <p className="text-sm text-[#4B4869]">
              <span className="font-medium text-[#17152D]">{job.company}</span> &middot;{" "}
              {job.location} &middot; {job.min_experience_years}
              {job.max_experience_years !== null ? `–${job.max_experience_years}` : "+"} yrs
            </p>
          </div>

          <MatchScoreBadge match={match} size="sm" />
        </div>

        <p className="mt-3 text-sm leading-relaxed text-[#4B4869]">{job.summary}</p>

        {/* Compact 4-component breakdown bar when profile is available */}
        {match.profile_available && breakdown && (
          <div className="mt-4 grid grid-cols-2 gap-2 rounded-xl border border-[#F0EEF8] bg-[#F8F8FC] p-3 text-[11px] sm:grid-cols-4">
            <div>
              <span className="text-[#5E5A7B]">Required</span>
              <div className="font-mono font-semibold text-[#17152D]">
                {breakdown.required_skills_score}/55
              </div>
            </div>
            <div>
              <span className="text-[#5E5A7B]">Preferred</span>
              <div className="font-mono font-semibold text-[#17152D]">
                {breakdown.preferred_skills_score}/15
              </div>
            </div>
            <div>
              <span className="text-[#5E5A7B]">Experience</span>
              <div className="font-mono font-semibold text-[#17152D]">
                {breakdown.experience_score}/15
              </div>
            </div>
            <div>
              <span className="text-[#5E5A7B]">Role Fit</span>
              <div className="font-mono font-semibold text-[#17152D]">
                {breakdown.role_relevance_score}/15
              </div>
            </div>
          </div>
        )}

        {/* Matched & Missing skill indicators */}
        <div className="mt-4 space-y-2">
          {match.matched_skills.length > 0 && (
            <div className="flex flex-wrap items-center gap-1.5">
              <span className="text-[11px] font-semibold text-[#4B4869] uppercase">Matched:</span>
              {match.matched_skills.slice(0, 5).map((skill) => (
                <span
                  key={skill}
                  className="inline-flex items-center gap-1 rounded-md border border-emerald-200 bg-emerald-50 px-2 py-0.5 text-xs font-medium text-emerald-800"
                >
                  <span className="h-1.5 w-1.5 rounded-full bg-emerald-500" aria-hidden="true" />
                  {skill}
                </span>
              ))}
              {match.matched_skills.length > 5 && (
                <span className="text-xs text-[#5E5A7B]">
                  +{match.matched_skills.length - 5} more
                </span>
              )}
            </div>
          )}

          {match.missing_skills.length > 0 && (
            <div className="flex flex-wrap items-center gap-1.5">
              <span className="text-[11px] font-semibold text-[#4B4869] uppercase">
                {match.profile_available ? "Missing:" : "Required:"}
              </span>
              {match.missing_skills.slice(0, 5).map((skill) => (
                <span
                  key={skill}
                  className="rounded-md border border-[#DCD8EE] bg-[#F8F8FC] px-2 py-0.5 text-xs font-medium text-[#4B4869]"
                >
                  {skill}
                </span>
              ))}
              {match.missing_skills.length > 5 && (
                <span className="text-xs text-[#5E5A7B]">
                  +{match.missing_skills.length - 5} more
                </span>
              )}
            </div>
          )}
        </div>
      </div>

      {/* Actions */}
      <div className="mt-5 flex flex-wrap items-center justify-between gap-2.5 border-t border-[#F0EEF8] pt-4">
        <div className="flex flex-wrap items-center gap-2">
          <Link
            href={`/jobs/detail?id=${job.id}`}
            className="rounded-xl bg-[#6C55E8] px-3.5 py-2 text-xs font-semibold text-white shadow-xs transition hover:bg-[#5943D3]"
          >
            View Match Details
          </Link>

          <button
            type="button"
            disabled={savingPending}
            onClick={() => onToggleSave(job)}
            aria-pressed={job.is_saved}
            className={`rounded-xl border px-3.5 py-2 text-xs font-semibold transition disabled:cursor-not-allowed disabled:opacity-50 ${
              job.is_saved
                ? "border-[#CFC8F0] bg-[#EDE9FF] text-[#4E3AB8] hover:bg-[#E1DAFF]"
                : "border-[#D9D5EE] bg-white text-[#17152D] hover:bg-[#F8F8FC]"
            }`}
          >
            {savingPending ? "Updating..." : job.is_saved ? "Saved" : "Save Job"}
          </button>
        </div>

        {safeApplyUrl && (
          <a
            href={safeApplyUrl}
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex items-center gap-1 text-xs font-semibold text-[#6C55E8] transition hover:text-[#5943D3]"
          >
            Company Careers
            <svg className="h-3.5 w-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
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
    </article>
  );
}
