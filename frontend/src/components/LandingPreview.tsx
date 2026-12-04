import { BrandSymbol } from "@/components/BrandMark";

const PREVIEW_SKILLS = ["Python", "FastAPI", "PostgreSQL", "TypeScript", "Docker"];

const SCORE_BREAKDOWN = [
  { label: "Required Skills", value: 44, max: 55 },
  { label: "Preferred Skills", value: 14, max: 15 },
  { label: "Experience Fit", value: 15, max: 15 },
  { label: "Role Relevance", value: 15, max: 15 },
];

export function LandingPreview() {
  return (
    <div className="relative mx-auto w-full max-w-lg lg:max-w-none">
      {/* Subtle restrained ambient orb */}
      <div
        aria-hidden="true"
        className="animate-orb-drift pointer-events-none absolute -top-10 -right-8 h-64 w-64 rounded-full bg-gradient-to-br from-[#6C55E8]/22 via-[#EDE9FF] to-transparent blur-3xl"
      />
      <div
        aria-hidden="true"
        className="pointer-events-none absolute -bottom-10 -left-8 h-52 w-52 rounded-full bg-[#EDE9FF]/80 blur-2xl"
      />

      <div className="relative space-y-4">
        {/* Candidate profile snapshot bar */}
        <div className="rounded-2xl border border-[#E6E4F2] bg-white/90 p-4 shadow-sm backdrop-blur-md">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div className="flex items-center gap-2.5">
              <span className="flex h-8 w-8 items-center justify-center rounded-lg bg-[#EDE9FF]">
                <BrandSymbol className="h-5 w-5" />
              </span>
              <div>
                <p className="text-xs font-semibold text-[#17152D]">Parsed Candidate Profile</p>
                <p className="text-[11px] text-[#5E5A7B]">Sample Engine Preview &middot; Deterministic Scoring</p>
              </div>
            </div>
            <span className="rounded-md border border-emerald-200 bg-emerald-50 px-2 py-0.5 text-[11px] font-semibold text-emerald-700">
              Verified Extraction
            </span>
          </div>

          <div className="mt-3 flex flex-wrap gap-1.5">
            {PREVIEW_SKILLS.map((skill) => (
              <span
                key={skill}
                className="rounded-md border border-[#E6E4F2] bg-[#F8F8FC] px-2.5 py-1 text-xs font-medium text-[#17152D]"
              >
                {skill}
              </span>
            ))}
          </div>
        </div>

        {/* Primary featured match card */}
        <div className="animate-card-float rounded-2xl border border-[#DDD8F5] bg-white p-5 shadow-lg shadow-[#17152D]/5">
          <div className="flex items-start justify-between gap-4">
            <div>
              <div className="flex flex-wrap items-center gap-2">
                <span className="rounded-md bg-[#EDE9FF] px-2 py-0.5 text-[11px] font-semibold text-[#6C55E8]">
                  Remote &middot; Mid-Level
                </span>
                <span className="rounded-md border border-[#E6E4F2] bg-[#F8F8FC] px-2 py-0.5 text-[11px] font-medium text-[#5E5A7B]">
                  Demo Dataset
                </span>
              </div>
              <h3 className="mt-2 text-base font-semibold text-[#17152D]">
                Backend Engineer, Developer Platform
              </h3>
              <p className="text-xs text-[#5E5A7B]">Supabase &middot; PostgreSQL &amp; Python APIs</p>
            </div>

            <div className="shrink-0 rounded-xl border border-emerald-200 bg-emerald-50 px-3 py-2 text-center">
              <div className="text-xl font-bold leading-none text-emerald-700">88%</div>
              <div className="mt-1 text-[10px] font-semibold tracking-wide text-emerald-700 uppercase">
                Match
              </div>
            </div>
          </div>

          {/* Matched vs missing skills */}
          <div className="mt-4 grid gap-3 rounded-xl border border-[#F0EEF8] bg-[#F8F8FC] p-3.5 sm:grid-cols-2">
            <div>
              <p className="text-[11px] font-semibold tracking-wide text-[#4B4869] uppercase">
                Matched Skills (4/5)
              </p>
              <div className="mt-2 flex flex-wrap gap-1.5">
                {["Python", "PostgreSQL", "REST APIs", "Docker"].map((skill) => (
                  <span
                    key={skill}
                    className="inline-flex items-center gap-1 rounded-md border border-emerald-200 bg-emerald-50 px-2 py-0.5 text-xs font-medium text-emerald-800"
                  >
                    <span className="h-1.5 w-1.5 rounded-full bg-emerald-500" aria-hidden="true" />
                    {skill}
                  </span>
                ))}
              </div>
            </div>

            <div>
              <p className="text-[11px] font-semibold tracking-wide text-[#4B4869] uppercase">
                Skill Gap (1)
              </p>
              <div className="mt-2 flex flex-wrap gap-1.5">
                <span className="inline-flex items-center gap-1 rounded-md border border-[#DCD8EE] bg-white px-2 py-0.5 text-xs font-medium text-[#4B4869]">
                  JWT
                </span>
              </div>
            </div>
          </div>

          {/* 4-component deterministic breakdown */}
          <div className="mt-4 space-y-2">
            {SCORE_BREAKDOWN.map((item) => {
              const pct = Math.round((item.value / item.max) * 100);
              return (
                <div key={item.label} className="space-y-1">
                  <div className="flex items-center justify-between text-xs">
                    <span className="font-medium text-[#3A3759]">{item.label}</span>
                    <span className="font-mono text-[11px] text-[#5E5A7B]">
                      {item.value}/{item.max}
                    </span>
                  </div>
                  <div className="h-1.5 w-full overflow-hidden rounded-full bg-[#EDE9FF]">
                    <div
                      className="h-full rounded-full bg-[#6C55E8]"
                      style={{ width: `${pct}%` }}
                    />
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        {/* Secondary compact preview card */}
        <div className="flex items-center justify-between gap-4 rounded-xl border border-[#E6E4F2] bg-white/85 px-4 py-3 shadow-xs backdrop-blur-sm">
          <div className="min-w-0">
            <p className="truncate text-sm font-semibold text-[#17152D]">
              Full-Stack Software Engineer
            </p>
            <p className="truncate text-xs text-[#5E5A7B]">
              Sentry &middot; San Francisco, CA &middot; Missing: React
            </p>
          </div>
          <span className="shrink-0 rounded-lg border border-emerald-200 bg-emerald-50 px-2.5 py-1 text-xs font-semibold text-emerald-700">
            74% Match
          </span>
        </div>
      </div>
    </div>
  );
}
