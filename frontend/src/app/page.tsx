import Link from "next/link";
import { AppShell } from "@/components/AppShell";
import { BrandSymbol } from "@/components/BrandMark";
import { LandingHeroCtas } from "@/components/LandingHeroCtas";
import { LandingPreview } from "@/components/LandingPreview";
import { SystemStatusCard } from "@/components/SystemStatusCard";

const WORKFLOW_STEPS = [
  {
    step: "01",
    title: "Upload & Parse Your Resume",
    description:
      "Upload a PDF or DOCX resume. We validate file integrity, preserve your original document privately, and extract structured skills, projects, and experience without inventing facts.",
  },
  {
    step: "02",
    title: "Review & Refine Your Profile",
    description:
      "Every extracted field is editable. Add missing skills, adjust role descriptions, or fine-tune project technologies while keeping your saved edits protected across uploads.",
  },
  {
    step: "03",
    title: "Discover Explainable Matches",
    description:
      "Search and filter curated opportunities, inspect transparent 0–100 match breakdowns, pinpoint missing skills, bookmark favorites, and apply directly on company career pages.",
  },
];

const SCORING_WEIGHTS = [
  {
    title: "Required Skills Overlap",
    points: "55 pts",
    detail:
      "Canonicalized skill matching (including common aliases like JS, TS, Postgres, and K8s) against core role requirements.",
  },
  {
    title: "Preferred Bonus Skills",
    points: "15 pts",
    detail:
      "Credits nice-to-have technologies present in your skills or project stack without penalizing missing bonus items harshly.",
  },
  {
    title: "Experience Alignment",
    points: "15 pts",
    detail:
      "Estimates non-overlapping work history directly from resume date ranges and compares it against the role’s target years.",
  },
  {
    title: "Role & Domain Relevance",
    points: "15 pts",
    detail:
      "Measures keyword alignment across your summary, job titles, and project descriptions for the role category.",
  },
];

const TRUST_PILLARS = [
  {
    title: "Zero-Fabrication Parsing",
    description:
      "Conservative deterministic extraction never hallucinates employers, degrees, dates, or skills you did not list.",
  },
  {
    title: "Clear Data Provenance",
    description:
      "Every listing explicitly displays its career source URL and verification status so demo records are never disguised as live requisitions.",
  },
  {
    title: "You Stay in Control",
    description:
      "Save promising roles and open official company career portals when you choose—never automated submissions.",
  },
];

export default function HomePage() {
  return (
    <AppShell fullWidth>
      {/* Hero Section */}
      <section className="relative overflow-hidden border-b border-[#E6E4F2] bg-gradient-to-b from-white via-[#F8F8FC] to-[#F8F8FC]">
        <div className="mx-auto grid max-w-6xl items-center gap-12 px-4 py-14 sm:px-6 lg:grid-cols-12 lg:gap-10 lg:py-20">
          <div className="space-y-7 lg:col-span-6">
            <div className="inline-flex items-center gap-2 rounded-lg border border-[#DDD8F5] bg-[#EDE9FF]/70 px-3 py-1.5 text-xs font-semibold text-[#4E3AB8]">
              <BrandSymbol className="h-4 w-4" />
              <span>
                ThePerfectMatch<span className="text-[#6C55E8]">.</span> &middot; Explainable
                Career Matching
              </span>
            </div>

            <div className="space-y-4">
              <h1 className="text-4xl font-bold tracking-tight text-[#17152D] sm:text-5xl sm:leading-[1.1]">
                Find the job that&apos;s the{" "}
                <span className="bg-gradient-to-r from-[#6C55E8] to-[#4330B5] bg-clip-text text-transparent">
                  perfect match
                </span>{" "}
                for you.
              </h1>

              <p className="max-w-xl text-base leading-relaxed text-[#4B4869] sm:text-lg">
                Turn your resume into an editable candidate profile, evaluate curated roles with
                transparent match scores, see exactly which skills match or need work, and apply on
                your own terms.
              </p>
            </div>

            <LandingHeroCtas />

            <dl className="grid grid-cols-3 gap-4 border-t border-[#E6E4F2] pt-6">
              <div>
                <dt className="text-xs font-medium text-[#5E5A7B]">Scoring Model</dt>
                <dd className="mt-1 text-sm font-semibold text-[#17152D]">100% Explainable</dd>
              </div>
              <div>
                <dt className="text-xs font-medium text-[#5E5A7B]">Resume Support</dt>
                <dd className="mt-1 text-sm font-semibold text-[#17152D]">PDF &amp; DOCX</dd>
              </div>
              <div>
                <dt className="text-xs font-medium text-[#5E5A7B]">Applications</dt>
                <dd className="mt-1 text-sm font-semibold text-[#17152D]">Candidate-Controlled</dd>
              </div>
            </dl>
          </div>

          <div className="lg:col-span-6">
            <LandingPreview />
          </div>
        </div>
      </section>

      {/* How It Works */}
      <section id="how-it-works" className="mx-auto max-w-6xl scroll-mt-20 px-4 py-16 sm:px-6">
        <div className="max-w-2xl space-y-2">
          <p className="text-xs font-semibold tracking-wider text-[#6C55E8] uppercase">
            How It Works
          </p>
          <h2 className="text-2xl font-bold tracking-tight text-[#17152D] sm:text-3xl">
            From resume upload to clear job fit in three steps
          </h2>
          <p className="text-sm leading-relaxed text-[#4B4869] sm:text-base">
            Built for clarity over guesswork—no black-box scores and no automated spam applying.
          </p>
        </div>

        <div className="mt-8 grid gap-6 md:grid-cols-3">
          {WORKFLOW_STEPS.map((item) => (
            <article
              key={item.step}
              className="rounded-2xl border border-[#E6E4F2] bg-white p-6 shadow-xs transition hover:border-[#CFC8F0] hover:shadow-sm"
            >
              <div className="inline-flex h-9 w-9 items-center justify-center rounded-lg bg-[#EDE9FF] font-mono text-xs font-bold text-[#6C55E8]">
                {item.step}
              </div>
              <h3 className="mt-4 text-lg font-semibold text-[#17152D]">{item.title}</h3>
              <p className="mt-2 text-sm leading-relaxed text-[#4B4869]">{item.description}</p>
            </article>
          ))}
        </div>
      </section>

      {/* Transparent Matching Breakdown */}
      <section id="transparent-matching" className="scroll-mt-20 border-y border-[#E6E4F2] bg-white py-16">
        <div className="mx-auto max-w-6xl px-4 sm:px-6">
          <div className="grid gap-10 lg:grid-cols-12 lg:items-start">
            <div className="space-y-6 lg:col-span-5">
              <div className="space-y-2">
                <p className="text-xs font-semibold tracking-wider text-[#6C55E8] uppercase">
                  Transparent Matching
                </p>
                <h2 className="text-2xl font-bold tracking-tight text-[#17152D] sm:text-3xl">
                  Every point in your match score has a reason
                </h2>
                <p className="text-sm leading-relaxed text-[#4B4869] sm:text-base">
                  Our deterministic scoring engine evaluates four measurable dimensions directly from
                  your saved profile and shows every matched and missing skill side by side.
                </p>
              </div>

              <div className="space-y-3">
                {TRUST_PILLARS.map((pillar) => (
                  <div
                    key={pillar.title}
                    className="rounded-xl border border-[#E6E4F2] bg-[#F8F8FC] p-4"
                  >
                    <h3 className="text-sm font-semibold text-[#17152D]">{pillar.title}</h3>
                    <p className="mt-1 text-xs leading-relaxed text-[#4B4869]">
                      {pillar.description}
                    </p>
                  </div>
                ))}
              </div>
            </div>

            <div className="grid gap-4 sm:grid-cols-2 lg:col-span-7">
              {SCORING_WEIGHTS.map((weight) => (
                <div
                  key={weight.title}
                  className="flex flex-col justify-between rounded-2xl border border-[#E6E4F2] bg-[#F8F8FC] p-5"
                >
                  <div>
                    <div className="flex items-center justify-between gap-2">
                      <h3 className="text-sm font-semibold text-[#17152D]">{weight.title}</h3>
                      <span className="rounded-md bg-[#EDE9FF] px-2.5 py-0.5 font-mono text-xs font-semibold text-[#6C55E8]">
                        {weight.points}
                      </span>
                    </div>
                    <p className="mt-2.5 text-sm leading-relaxed text-[#4B4869]">
                      {weight.detail}
                    </p>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </section>

      {/* Live System Connectivity + Workspace Entry */}
      <section className="mx-auto max-w-6xl px-4 py-14 sm:px-6">
        <div className="grid gap-6 lg:grid-cols-12 lg:items-stretch">
          <div className="lg:col-span-7">
            <SystemStatusCard />
          </div>

          <div className="flex flex-col justify-between rounded-2xl border border-[#DDD8F5] bg-gradient-to-br from-[#17152D] to-[#26214D] p-6 text-white shadow-sm lg:col-span-5">
            <div>
              <p className="text-xs font-semibold tracking-wider text-[#C7BCFF] uppercase">
                Workspace &amp; Access
              </p>
              <h3 className="mt-2 text-xl font-semibold">
                Upload a resume or inspect workspace status
              </h3>
              <p className="mt-2 text-sm leading-relaxed text-[#D8D4F0]">
                Upload your PDF or DOCX resume to extract and edit your candidate profile, or check
                your authentication and local workspace mode.
              </p>
            </div>

            <div className="mt-6 flex flex-wrap gap-3">
              <Link
                href="/profile"
                className="rounded-lg bg-[#6C55E8] px-4 py-2 text-sm font-semibold text-white transition hover:bg-[#5943D3]"
              >
                Profile &amp; Resume
              </Link>
              <Link
                href="/jobs"
                className="rounded-lg border border-white/20 bg-white/10 px-4 py-2 text-sm font-semibold text-white transition hover:bg-white/15"
              >
                Explore Jobs
              </Link>
            </div>
          </div>
        </div>
      </section>
    </AppShell>
  );
}
