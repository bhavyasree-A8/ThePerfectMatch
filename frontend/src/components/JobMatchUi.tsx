import type { JobMatchResponse } from "@/lib/types";

export function isSafeHttpUrl(rawUrl: string | null | undefined): boolean {
  if (!rawUrl) {
    return false;
  }
  const trimmed = rawUrl.trim();
  return trimmed.startsWith("https://") || trimmed.startsWith("http://");
}

export function formatWorkMode(value: string): string {
  const normalized = value.trim().toLowerCase();
  if (normalized === "remote") return "Remote";
  if (normalized === "hybrid") return "Hybrid";
  if (normalized === "onsite") return "On-site";
  return value;
}

export function formatExperienceLevel(value: string): string {
  const normalized = value.trim().toLowerCase();
  if (normalized === "internship") return "Internship";
  if (normalized === "entry") return "Entry Level";
  if (normalized === "mid") return "Mid-Level";
  if (normalized === "senior") return "Senior";
  return value;
}

export function formatRoleCategory(value: string): string {
  return value
    .split("_")
    .map((part) => (part === "ml" ? "ML" : part === "qa" ? "QA" : part.charAt(0).toUpperCase() + part.slice(1)))
    .join(" / ");
}

export function VerificationBadge({ status }: { status: string }) {
  const normalized = status.trim().toLowerCase();
  if (normalized === "verified") {
    return (
      <span className="inline-flex items-center gap-1 rounded-md border border-emerald-200 bg-emerald-50 px-2 py-0.5 text-[11px] font-semibold text-emerald-700">
        <span className="h-1.5 w-1.5 rounded-full bg-emerald-500" aria-hidden="true" />
        Verified Listing
      </span>
    );
  }
  if (normalized === "unverified") {
    return (
      <span className="inline-flex items-center gap-1 rounded-md border border-amber-200 bg-amber-50 px-2 py-0.5 text-[11px] font-semibold text-amber-800">
        Unverified Listing
      </span>
    );
  }
  return (
    <span className="inline-flex items-center gap-1 rounded-md border border-[#E6E4F2] bg-[#F8F8FC] px-2 py-0.5 text-[11px] font-medium text-[#5E5A7B]">
      Demo Dataset
    </span>
  );
}

export function MatchScoreBadge({
  match,
  size = "md",
}: {
  match: JobMatchResponse;
  size?: "sm" | "md";
}) {
  if (!match.profile_available || match.match_score === null) {
    return (
      <div className="shrink-0 rounded-xl border border-[#E6E4F2] bg-[#F8F8FC] px-3 py-2 text-center">
        <div className="text-xs font-semibold text-[#4B4869]">No Profile</div>
        <div className="mt-0.5 text-[10px] text-[#5E5A7B]">Add resume</div>
      </div>
    );
  }

  const score = match.match_score;
  const isStrong = score >= 60;
  const containerClasses = isStrong
    ? "border-emerald-200 bg-emerald-50 text-emerald-700"
    : "border-[#DDD8F5] bg-[#EDE9FF]/70 text-[#4E3AB8]";

  const scoreClass = size === "sm" ? "text-lg" : "text-xl";

  return (
    <div className={`shrink-0 rounded-xl border px-3 py-2 text-center ${containerClasses}`}>
      <div className={`${scoreClass} font-bold leading-none`}>{score}%</div>
      <div className="mt-1 text-[10px] font-semibold tracking-wide uppercase">Match</div>
    </div>
  );
}

export function MatchExplanationCard({ match }: { match: JobMatchResponse }) {
  if (!match.profile_available || match.match_score === null || !match.breakdown) {
    return (
      <section className="rounded-2xl border border-[#E6E4F2] bg-white p-6 shadow-xs">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 className="text-lg font-semibold text-[#17152D]">Match Score Breakdown</h2>
            <p className="mt-1 text-sm text-[#4B4869]">
              Upload a resume or save your candidate profile to compute a personalized 0–100 score.
            </p>
          </div>
          <MatchScoreBadge match={match} />
        </div>

        {match.missing_skills.length > 0 && (
          <div className="mt-5 border-t border-[#F0EEF8] pt-4">
            <p className="text-xs font-semibold tracking-wide text-[#4B4869] uppercase">
              Required Skills ({match.missing_skills.length})
            </p>
            <div className="mt-2 flex flex-wrap gap-1.5">
              {match.missing_skills.map((skill) => (
                <span
                  key={skill}
                  className="rounded-md border border-[#E6E4F2] bg-[#F8F8FC] px-2.5 py-1 text-xs font-medium text-[#3A3759]"
                >
                  {skill}
                </span>
              ))}
            </div>
          </div>
        )}
      </section>
    );
  }

  const components = [
    {
      label: "Required Skills",
      value: match.breakdown.required_skills_score,
      max: 55,
    },
    {
      label: "Preferred Skills",
      value: match.breakdown.preferred_skills_score,
      max: 15,
    },
    {
      label: "Experience Alignment",
      value: match.breakdown.experience_score,
      max: 15,
    },
    {
      label: "Role Relevance",
      value: match.breakdown.role_relevance_score,
      max: 15,
    },
  ];

  return (
    <section className="rounded-2xl border border-[#E6E4F2] bg-white p-6 shadow-xs">
      <div className="flex flex-wrap items-start justify-between gap-4 border-b border-[#F0EEF8] pb-4">
        <div>
          <h2 className="text-lg font-semibold text-[#17152D]">Explainable Match Score</h2>
          <p className="mt-0.5 text-sm text-[#4B4869]">
            Deterministic 100-point evaluation based on your saved skills, projects, and experience.
          </p>
          {match.estimated_experience_years !== null && (
            <p className="mt-1 text-xs text-[#5E5A7B]">
              Estimated listed experience:{" "}
              <span className="font-semibold text-[#17152D]">
                {match.estimated_experience_years.toFixed(1)} years
              </span>
            </p>
          )}
        </div>
        <MatchScoreBadge match={match} />
      </div>

      {/* Four scoring components */}
      <div className="mt-5 grid gap-4 sm:grid-cols-2">
        {components.map((item) => {
          const pct = Math.round((item.value / item.max) * 100);
          return (
            <div
              key={item.label}
              className="rounded-xl border border-[#EFEDF8] bg-[#F8F8FC] p-3.5"
            >
              <div className="flex items-center justify-between text-xs">
                <span className="font-semibold text-[#17152D]">{item.label}</span>
                <span className="font-mono font-semibold text-[#6C55E8]">
                  {item.value}/{item.max}
                </span>
              </div>
              <div className="mt-2 h-2 w-full overflow-hidden rounded-full bg-[#EDE9FF]">
                <div
                  className="h-full rounded-full bg-[#6C55E8]"
                  style={{ width: `${pct}%` }}
                />
              </div>
            </div>
          );
        })}
      </div>

      {/* Matched, Missing & Preferred skills */}
      <div className="mt-5 grid gap-4 md:grid-cols-3">
        <div className="rounded-xl border border-[#E6E4F2] bg-[#F8F8FC] p-4">
          <p className="text-xs font-semibold tracking-wide text-[#4B4869] uppercase">
            Matched Required ({match.matched_skills.length})
          </p>
          <div className="mt-2.5 flex flex-wrap gap-1.5">
            {match.matched_skills.length === 0 ? (
              <span className="text-xs text-[#5E5A7B]">None matched yet.</span>
            ) : (
              match.matched_skills.map((skill) => (
                <span
                  key={skill}
                  className="inline-flex items-center gap-1 rounded-md border border-emerald-200 bg-emerald-50 px-2.5 py-1 text-xs font-medium text-emerald-800"
                >
                  <span className="h-1.5 w-1.5 rounded-full bg-emerald-500" aria-hidden="true" />
                  {skill}
                </span>
              ))
            )}
          </div>
        </div>

        <div className="rounded-xl border border-[#E6E4F2] bg-[#F8F8FC] p-4">
          <p className="text-xs font-semibold tracking-wide text-[#4B4869] uppercase">
            Missing Required ({match.missing_skills.length})
          </p>
          <div className="mt-2.5 flex flex-wrap gap-1.5">
            {match.missing_skills.length === 0 ? (
              <span className="text-xs font-medium text-emerald-700">
                All required skills matched.
              </span>
            ) : (
              match.missing_skills.map((skill) => (
                <span
                  key={skill}
                  className="rounded-md border border-[#DCD8EE] bg-white px-2.5 py-1 text-xs font-medium text-[#3A3759]"
                >
                  {skill}
                </span>
              ))
            )}
          </div>
        </div>

        <div className="rounded-xl border border-[#E6E4F2] bg-[#F8F8FC] p-4">
          <p className="text-xs font-semibold tracking-wide text-[#4B4869] uppercase">
            Matched Preferred ({match.matched_preferred_skills.length})
          </p>
          <div className="mt-2.5 flex flex-wrap gap-1.5">
            {match.matched_preferred_skills.length === 0 ? (
              <span className="text-xs text-[#5E5A7B]">No preferred bonus skills matched.</span>
            ) : (
              match.matched_preferred_skills.map((skill) => (
                <span
                  key={skill}
                  className="inline-flex items-center gap-1 rounded-md border border-emerald-200 bg-emerald-50 px-2.5 py-1 text-xs font-medium text-emerald-800"
                >
                  {skill}
                </span>
              ))
            )}
          </div>
        </div>
      </div>

      {/* Explanation bullets */}
      {match.explanation.length > 0 && (
        <div className="mt-5 border-t border-[#F0EEF8] pt-4">
          <p className="text-xs font-semibold tracking-wide text-[#4B4869] uppercase">
            Why This Score Was Assigned
          </p>
          <ul className="mt-2.5 list-disc space-y-1.5 pl-5 text-sm text-[#3A3759]">
            {match.explanation.map((line) => (
              <li key={line}>{line}</li>
            ))}
          </ul>
        </div>
      )}
    </section>
  );
}
