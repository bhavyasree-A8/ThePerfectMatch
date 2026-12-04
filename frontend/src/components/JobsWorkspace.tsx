"use client";

import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import { useCallback, useEffect, useState, type FormEvent, type KeyboardEvent } from "react";
import { useAuth } from "@/components/AuthProvider";
import { BrandSymbol } from "@/components/BrandMark";
import { JobCard } from "@/components/JobCard";
import {
  formatExperienceLevel,
  formatRoleCategory,
  formatWorkMode,
} from "@/components/JobMatchUi";
import {
  ApiRequestError,
  fetchJobs,
  fetchSavedJobs,
  saveJob,
  unsaveJob,
} from "@/lib/api";
import type {
  ExperienceLevelOption,
  JobFacetsResponse,
  JobListResponse,
  JobSortOption,
  JobSummaryResponse,
  WorkModeOption,
} from "@/lib/types";

const PAGE_SIZE = 10;

const EMPTY_FACETS: JobFacetsResponse = {
  companies: [],
  locations: [],
  role_categories: [],
  work_modes: ["remote", "hybrid", "onsite"],
  experience_levels: ["internship", "entry", "mid", "senior"],
};

export function JobsWorkspace() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const isSavedTab = searchParams.get("saved") === "true";

  const { authMode, authReady, isAuthenticated, accessToken, handleUnauthorized } = useAuth();

  // Discovery filter states
  const [searchInput, setSearchInput] = useState("");
  const [appliedQuery, setAppliedQuery] = useState("");
  const [roleFilter, setRoleFilter] = useState("");
  const [companyFilter, setCompanyFilter] = useState("");
  const [locationFilter, setLocationFilter] = useState("");
  const [workModeFilter, setWorkModeFilter] = useState<WorkModeOption | "">("");
  const [experienceFilter, setExperienceFilter] = useState<ExperienceLevelOption | "">("");
  const [skillInput, setSkillInput] = useState("");
  const [selectedSkills, setSelectedSkills] = useState<string[]>([]);
  const [sortBy, setSortBy] = useState<JobSortOption>("match_score");
  const [savedSortBy, setSavedSortBy] = useState<JobSortOption>("newest");
  const [page, setPage] = useState(1);

  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [actionError, setActionError] = useState<string | null>(null);
  const [data, setData] = useState<JobListResponse | null>(null);
  const [facets, setFacets] = useState<JobFacetsResponse>(EMPTY_FACETS);
  const [savingJobIds, setSavingJobIds] = useState<number[]>([]);

  const loadList = useCallback(async () => {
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
      const response = isSavedTab
        ? await fetchSavedJobs(
            {
              sort_by: savedSortBy,
              page,
              page_size: PAGE_SIZE,
            },
            {
              token: accessToken,
              onUnauthorized: handleUnauthorized,
            },
          )
        : await fetchJobs(
            {
              q: appliedQuery || undefined,
              role: roleFilter || undefined,
              company: companyFilter || undefined,
              location: locationFilter || undefined,
              work_mode: workModeFilter || undefined,
              experience_level: experienceFilter || undefined,
              skills: selectedSkills,
              sort_by: sortBy,
              page,
              page_size: PAGE_SIZE,
            },
            {
              token: accessToken,
              onUnauthorized: handleUnauthorized,
            },
          );

      setData(response);
      if (response.available_filters) {
        setFacets(response.available_filters);
      }
    } catch (error) {
      if (error instanceof ApiRequestError) {
        setLoadError(error.detail);
      } else {
        setLoadError("Unable to load job listings.");
      }
    } finally {
      setLoading(false);
    }
  }, [
    accessToken,
    appliedQuery,
    authMode,
    authReady,
    companyFilter,
    experienceFilter,
    handleUnauthorized,
    isAuthenticated,
    isSavedTab,
    locationFilter,
    page,
    roleFilter,
    savedSortBy,
    selectedSkills,
    sortBy,
    workModeFilter,
  ]);

  useEffect(() => {
    let active = true;
    const timer = setTimeout(() => {
      if (active) {
        void loadList();
      }
    }, 0);
    return () => {
      active = false;
      clearTimeout(timer);
    };
  }, [loadList]);

  const switchTab = (saved: boolean) => {
    setPage(1);
    setActionError(null);
    router.push(saved ? "/jobs?saved=true" : "/jobs");
  };

  const handleSearchSubmit = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setPage(1);
    setAppliedQuery(searchInput.trim());
  };

  const addSkillChips = () => {
    const parts = skillInput
      .split(",")
      .map((item) => item.trim())
      .filter(Boolean);
    if (parts.length === 0) {
      return;
    }
    setSelectedSkills((prev) => {
      const seen = new Set(prev.map((s) => s.toLowerCase()));
      const next = [...prev];
      for (const part of parts) {
        const key = part.toLowerCase();
        if (!seen.has(key)) {
          seen.add(key);
          next.push(part);
        }
      }
      return next;
    });
    setSkillInput("");
    setPage(1);
  };

  const handleSkillKeyDown = (event: KeyboardEvent<HTMLInputElement>) => {
    if (event.key === "Enter" || event.key === ",") {
      event.preventDefault();
      addSkillChips();
    }
  };

  const clearAllFilters = () => {
    setSearchInput("");
    setAppliedQuery("");
    setRoleFilter("");
    setCompanyFilter("");
    setLocationFilter("");
    setWorkModeFilter("");
    setExperienceFilter("");
    setSkillInput("");
    setSelectedSkills([]);
    setSortBy("match_score");
    setPage(1);
  };

  const hasActiveFilters = Boolean(
    appliedQuery ||
      roleFilter ||
      companyFilter ||
      locationFilter ||
      workModeFilter ||
      experienceFilter ||
      selectedSkills.length > 0,
  );

  const handleToggleSave = async (job: JobSummaryResponse) => {
    setActionError(null);
    setSavingJobIds((prev) => [...prev, job.id]);

    try {
      const result = job.is_saved
        ? await unsaveJob(job.id, { token: accessToken, onUnauthorized: handleUnauthorized })
        : await saveJob(job.id, { token: accessToken, onUnauthorized: handleUnauthorized });

      if (isSavedTab && !result.is_saved) {
        if (data && data.items.length === 1 && page > 1) {
          setPage((prev) => Math.max(1, prev - 1));
        } else {
          void loadList();
        }
        return;
      }

      setData((prev) => {
        if (!prev) return prev;
        return {
          ...prev,
          items: prev.items.map((item) =>
            item.id === job.id
              ? { ...item, is_saved: result.is_saved, saved_at: result.saved_at }
              : item,
          ),
        };
      });
    } catch (error) {
      if (error instanceof ApiRequestError) {
        setActionError(error.detail);
      } else {
        setActionError("Unable to update saved job status.");
      }
    } finally {
      setSavingJobIds((prev) => prev.filter((id) => id !== job.id));
    }
  };

  const items = data?.items ?? [];
  const total = data?.total ?? 0;
  const totalPages = data?.total_pages ?? 0;

  return (
    <div className="space-y-6">
      {/* Header & Mode Switcher */}
      <header className="flex flex-wrap items-end justify-between gap-4">
        <div className="space-y-1">
          <div className="inline-flex items-center gap-2 text-xs font-semibold tracking-wider text-[#6C55E8] uppercase">
            <BrandSymbol className="h-4 w-4" />
            <span>Curated Opportunities</span>
          </div>
          <h1 className="text-2xl font-bold tracking-tight text-[#17152D] sm:text-3xl">
            {isSavedTab ? "Saved Jobs" : "Job Discovery Dashboard"}
          </h1>
          <p className="text-sm text-[#4B4869]">
            {isSavedTab
              ? "Review bookmarked roles, compare match breakdowns, and open company career links."
              : "Search curated roles, filter by requirements, and inspect explainable match scores."}
          </p>
        </div>

        <div
          role="tablist"
          aria-label="Job view mode"
          className="inline-flex rounded-xl border border-[#E6E4F2] bg-white p-1 shadow-xs"
        >
          <button
            type="button"
            role="tab"
            aria-selected={!isSavedTab}
            onClick={() => switchTab(false)}
            className={`rounded-lg px-4 py-2 text-xs font-semibold transition ${
              !isSavedTab
                ? "bg-[#6C55E8] text-white shadow-xs"
                : "text-[#4B4869] hover:text-[#17152D]"
            }`}
          >
            All Curated Jobs
          </button>
          <button
            type="button"
            role="tab"
            aria-selected={isSavedTab}
            onClick={() => switchTab(true)}
            className={`rounded-lg px-4 py-2 text-xs font-semibold transition ${
              isSavedTab
                ? "bg-[#6C55E8] text-white shadow-xs"
                : "text-[#4B4869] hover:text-[#17152D]"
            }`}
          >
            Saved Jobs
          </button>
        </div>
      </header>

      {/* Profile status banner when user has no saved profile yet */}
      {data && !data.profile_available && (
        <div className="flex flex-wrap items-center justify-between gap-4 rounded-2xl border border-[#DDD8F5] bg-[#EDE9FF]/65 p-4 text-sm text-[#17152D]">
          <div>
            <p className="font-semibold">Personalize your match scores</p>
            <p className="mt-0.5 text-xs text-[#3A3759]">
              Upload a resume or save your candidate profile to calculate 0–100 match percentages
              and matched/missing skill indicators.
            </p>
          </div>
          <Link
            href="/profile"
            className="shrink-0 rounded-xl bg-[#6C55E8] px-4 py-2 text-xs font-semibold text-white shadow-xs transition hover:bg-[#5943D3]"
          >
            Go to Profile &amp; Resume
          </Link>
        </div>
      )}

      {/* Search & Filters (Discovery Mode) or Sort Bar (Saved Mode) */}
      {isSavedTab ? (
        <div className="flex flex-wrap items-center justify-between gap-3 rounded-2xl border border-[#E6E4F2] bg-white px-5 py-3.5 shadow-xs">
          <p className="text-sm text-[#4B4869]">
            {loading ? "Loading saved jobs..." : `${total} saved ${total === 1 ? "job" : "jobs"}`}
          </p>

          <div className="flex items-center gap-2">
            <label htmlFor="saved-sort-by" className="text-xs font-semibold text-[#3A3759]">
              Sort by
            </label>
            <select
              id="saved-sort-by"
              value={savedSortBy}
              onChange={(e) => {
                setSavedSortBy(e.target.value as JobSortOption);
                setPage(1);
              }}
              className="rounded-xl border border-[#D9D5EE] bg-white px-3 py-1.5 text-xs font-medium text-[#17152D] focus:border-[#6C55E8] focus:outline-none"
            >
              <option value="newest">Recently Saved</option>
              <option value="match_score">Highest Match Score</option>
              <option value="title">Title (A–Z)</option>
            </select>
          </div>
        </div>
      ) : (
        <section
          aria-label="Job search and filters"
          className="space-y-4 rounded-2xl border border-[#E6E4F2] bg-white p-5 shadow-xs"
        >
          <form onSubmit={handleSearchSubmit} className="flex flex-col gap-2.5 sm:flex-row">
            <div className="relative flex-1">
              <label htmlFor="jobs-search-input" className="sr-only">
                Search jobs by title, company, skill, or keyword
              </label>
              <input
                id="jobs-search-input"
                type="search"
                value={searchInput}
                onChange={(e) => {
                  const val = e.target.value;
                  setSearchInput(val);
                  if (val === "" && appliedQuery !== "") {
                    setAppliedQuery("");
                    setPage(1);
                  }
                }}
                placeholder="Search by title, company, location, or keyword (e.g. FastAPI, observability)..."
                className="w-full rounded-xl border border-[#D9D5EE] bg-white px-4 py-2.5 text-sm text-[#17152D] placeholder:text-[#8E8AA8] focus:border-[#6C55E8] focus:ring-2 focus:ring-[#EDE9FF] focus:outline-none"
              />
            </div>

            <div className="flex gap-2">
              <button
                type="submit"
                className="rounded-xl bg-[#6C55E8] px-5 py-2.5 text-sm font-semibold text-white shadow-xs transition hover:bg-[#5943D3]"
              >
                Search
              </button>
              {hasActiveFilters && (
                <button
                  type="button"
                  onClick={clearAllFilters}
                  className="rounded-xl border border-[#D9D5EE] bg-white px-4 py-2.5 text-xs font-semibold text-[#17152D] transition hover:bg-[#F8F8FC]"
                >
                  Clear All
                </button>
              )}
            </div>
          </form>

          {/* Facet dropdowns */}
          <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-6">
            <div>
              <label htmlFor="filter-role" className="block text-[11px] font-semibold text-[#4B4869]">
                Role Category
              </label>
              <select
                id="filter-role"
                value={roleFilter}
                onChange={(e) => {
                  setRoleFilter(e.target.value);
                  setPage(1);
                }}
                className="mt-1 w-full rounded-xl border border-[#D9D5EE] bg-white px-3 py-2 text-xs font-medium text-[#17152D] focus:border-[#6C55E8] focus:outline-none"
              >
                <option value="">All Roles</option>
                {facets.role_categories.map((cat) => (
                  <option key={cat} value={cat}>
                    {formatRoleCategory(cat)}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label
                htmlFor="filter-company"
                className="block text-[11px] font-semibold text-[#4B4869]"
              >
                Company
              </label>
              <select
                id="filter-company"
                value={companyFilter}
                onChange={(e) => {
                  setCompanyFilter(e.target.value);
                  setPage(1);
                }}
                className="mt-1 w-full rounded-xl border border-[#D9D5EE] bg-white px-3 py-2 text-xs font-medium text-[#17152D] focus:border-[#6C55E8] focus:outline-none"
              >
                <option value="">All Companies</option>
                {facets.companies.map((company) => (
                  <option key={company} value={company}>
                    {company}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label
                htmlFor="filter-location"
                className="block text-[11px] font-semibold text-[#4B4869]"
              >
                Location
              </label>
              <select
                id="filter-location"
                value={locationFilter}
                onChange={(e) => {
                  setLocationFilter(e.target.value);
                  setPage(1);
                }}
                className="mt-1 w-full rounded-xl border border-[#D9D5EE] bg-white px-3 py-2 text-xs font-medium text-[#17152D] focus:border-[#6C55E8] focus:outline-none"
              >
                <option value="">All Locations</option>
                {facets.locations.map((loc) => (
                  <option key={loc} value={loc}>
                    {loc}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label
                htmlFor="filter-work-mode"
                className="block text-[11px] font-semibold text-[#4B4869]"
              >
                Work Mode
              </label>
              <select
                id="filter-work-mode"
                value={workModeFilter}
                onChange={(e) => {
                  setWorkModeFilter(e.target.value as WorkModeOption | "");
                  setPage(1);
                }}
                className="mt-1 w-full rounded-xl border border-[#D9D5EE] bg-white px-3 py-2 text-xs font-medium text-[#17152D] focus:border-[#6C55E8] focus:outline-none"
              >
                <option value="">Any Work Mode</option>
                {facets.work_modes.map((mode) => (
                  <option key={mode} value={mode}>
                    {formatWorkMode(mode)}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label
                htmlFor="filter-exp-level"
                className="block text-[11px] font-semibold text-[#4B4869]"
              >
                Experience Level
              </label>
              <select
                id="filter-exp-level"
                value={experienceFilter}
                onChange={(e) => {
                  setExperienceFilter(e.target.value as ExperienceLevelOption | "");
                  setPage(1);
                }}
                className="mt-1 w-full rounded-xl border border-[#D9D5EE] bg-white px-3 py-2 text-xs font-medium text-[#17152D] focus:border-[#6C55E8] focus:outline-none"
              >
                <option value="">All Levels</option>
                {facets.experience_levels.map((level) => (
                  <option key={level} value={level}>
                    {formatExperienceLevel(level)}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label htmlFor="jobs-sort-by" className="block text-[11px] font-semibold text-[#4B4869]">
                Sort Results
              </label>
              <select
                id="jobs-sort-by"
                value={sortBy}
                onChange={(e) => {
                  setSortBy(e.target.value as JobSortOption);
                  setPage(1);
                }}
                className="mt-1 w-full rounded-xl border border-[#D9D5EE] bg-white px-3 py-2 text-xs font-medium text-[#17152D] focus:border-[#6C55E8] focus:outline-none"
              >
                <option value="match_score">Best Match Score</option>
                <option value="newest">Newest</option>
                <option value="title">Title (A–Z)</option>
              </select>
            </div>
          </div>

          {/* Skill chips filter */}
          <div className="border-t border-[#F0EEF8] pt-3">
            <div className="flex flex-col gap-2 sm:flex-row sm:items-center">
              <div className="flex flex-1 gap-2">
                <input
                  id="filter-skills-input"
                  type="text"
                  value={skillInput}
                  onChange={(e) => setSkillInput(e.target.value)}
                  onKeyDown={handleSkillKeyDown}
                  placeholder="Filter by required/preferred skills (e.g. Python, PostgreSQL, React)"
                  aria-label="Filter by skills"
                  className="w-full rounded-xl border border-[#D9D5EE] bg-white px-3.5 py-2 text-xs text-[#17152D] placeholder:text-[#8E8AA8] focus:border-[#6C55E8] focus:outline-none"
                />
                <button
                  type="button"
                  onClick={addSkillChips}
                  className="shrink-0 rounded-xl border border-[#D9D5EE] bg-[#F8F8FC] px-3.5 py-2 text-xs font-semibold text-[#17152D] transition hover:bg-[#EDE9FF]/60"
                >
                  Add Skill
                </button>
              </div>

              {selectedSkills.length > 0 && (
                <div className="flex flex-wrap items-center gap-1.5">
                  {selectedSkills.map((skill) => (
                    <span
                      key={skill}
                      className="inline-flex items-center gap-1 rounded-md border border-[#CFC8F0] bg-[#EDE9FF] px-2.5 py-1 text-xs font-medium text-[#4E3AB8]"
                    >
                      {skill}
                      <button
                        type="button"
                        aria-label={`Remove skill filter ${skill}`}
                        onClick={() => {
                          setSelectedSkills((prev) => prev.filter((item) => item !== skill));
                          setPage(1);
                        }}
                        className="rounded px-0.5 hover:bg-white"
                      >
                        &times;
                      </button>
                    </span>
                  ))}
                </div>
              )}
            </div>
          </div>
        </section>
      )}

      {/* Results count & provenance reminder */}
      {!loading && !loadError && (
        <div className="flex flex-wrap items-center justify-between gap-2 text-xs text-[#5E5A7B]">
          <span>
            Showing <span className="font-semibold text-[#17152D]">{items.length}</span> of{" "}
            <span className="font-semibold text-[#17152D]">{total}</span>{" "}
            {isSavedTab ? "saved" : "matching"} {total === 1 ? "role" : "roles"}
            {totalPages > 0 ? ` (Page ${page} of ${totalPages})` : ""}
          </span>
          <span>
            Listings marked <strong className="font-medium text-[#3A3759]">Demo Dataset</strong>{" "}
            link to official company career portals; verify live openings directly.
          </span>
        </div>
      )}

      {actionError && (
        <div
          role="alert"
          className="rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-800"
        >
          {actionError}
        </div>
      )}

      {/* Main Content Area: Loading / Error / Empty / Job Cards */}
      {loading ? (
        <div className="grid gap-4 md:grid-cols-2">
          {Array.from({ length: 4 }).map((_, idx) => (
            <div
              key={idx}
              className="h-64 animate-pulse rounded-2xl border border-[#E6E4F2] bg-white p-5"
            >
              <div className="h-4 w-32 rounded bg-[#EDE9FF]" />
              <div className="mt-3 h-5 w-2/3 rounded bg-[#F2F1FA]" />
              <div className="mt-2 h-4 w-1/2 rounded bg-[#F2F1FA]" />
              <div className="mt-5 h-16 w-full rounded-xl bg-[#F8F8FC]" />
            </div>
          ))}
        </div>
      ) : loadError ? (
        <div
          role="alert"
          className="rounded-2xl border border-rose-200 bg-rose-50 p-6 text-sm text-rose-800"
        >
          <p className="font-semibold">Unable to load jobs</p>
          <p className="mt-1">{loadError}</p>
          <button
            type="button"
            onClick={() => void loadList()}
            className="mt-4 rounded-xl bg-rose-700 px-4 py-2 text-xs font-semibold text-white transition hover:bg-rose-800"
          >
            Retry
          </button>
        </div>
      ) : items.length === 0 ? (
        <div className="rounded-2xl border border-[#E6E4F2] bg-white p-10 text-center shadow-xs">
          <h2 className="text-base font-semibold text-[#17152D]">
            {isSavedTab ? "No saved jobs yet" : "No jobs matched your filters"}
          </h2>
          <p className="mx-auto mt-2 max-w-md text-sm text-[#4B4869]">
            {isSavedTab
              ? "Bookmark promising opportunities from the Job Discovery Dashboard to review and compare them here."
              : "Try broadening your search keywords, clearing skill filters, or switching work modes."}
          </p>
          <div className="mt-5 flex justify-center gap-3">
            {isSavedTab ? (
              <button
                type="button"
                onClick={() => switchTab(false)}
                className="rounded-xl bg-[#6C55E8] px-4 py-2 text-sm font-semibold text-white shadow-xs transition hover:bg-[#5943D3]"
              >
                Browse Curated Jobs
              </button>
            ) : (
              hasActiveFilters && (
                <button
                  type="button"
                  onClick={clearAllFilters}
                  className="rounded-xl bg-[#6C55E8] px-4 py-2 text-sm font-semibold text-white shadow-xs transition hover:bg-[#5943D3]"
                >
                  Reset All Filters
                </button>
              )
            )}
          </div>
        </div>
      ) : (
        <div className="grid gap-5 md:grid-cols-2">
          {items.map((job) => (
            <JobCard
              key={job.id}
              job={job}
              savingPending={savingJobIds.includes(job.id)}
              onToggleSave={(target) => void handleToggleSave(target)}
            />
          ))}
        </div>
      )}

      {/* Pagination */}
      {!loading && !loadError && totalPages > 1 && (
        <nav
          aria-label="Job list pagination"
          className="flex items-center justify-between rounded-2xl border border-[#E6E4F2] bg-white px-5 py-3.5 shadow-xs"
        >
          <button
            type="button"
            disabled={page <= 1}
            onClick={() => setPage((prev) => Math.max(1, prev - 1))}
            className="rounded-xl border border-[#D9D5EE] bg-white px-4 py-2 text-xs font-semibold text-[#17152D] transition hover:bg-[#F8F8FC] disabled:cursor-not-allowed disabled:opacity-45"
          >
            Previous
          </button>

          <span className="text-xs font-medium text-[#4B4869]">
            Page <strong className="text-[#17152D]">{page}</strong> of{" "}
            <strong className="text-[#17152D]">{totalPages}</strong>
          </span>

          <button
            type="button"
            disabled={page >= totalPages}
            onClick={() => setPage((prev) => Math.min(totalPages, prev + 1))}
            className="rounded-xl border border-[#D9D5EE] bg-white px-4 py-2 text-xs font-semibold text-[#17152D] transition hover:bg-[#F8F8FC] disabled:cursor-not-allowed disabled:opacity-45"
          >
            Next
          </button>
        </nav>
      )}
    </div>
  );
}
