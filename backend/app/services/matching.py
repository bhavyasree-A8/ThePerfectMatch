import re
from dataclasses import dataclass
from datetime import date

from app.models.candidate import CandidateProfile, utc_now
from app.models.job import Job

_SKILL_ALIASES: dict[str, str] = {
    "py": "python",
    "python3": "python",
    "js": "javascript",
    "ecmascript": "javascript",
    "ts": "typescript",
    "reactjs": "react",
    "react.js": "react",
    "nextjs": "next.js",
    "next": "next.js",
    "next js": "next.js",
    "nodejs": "node.js",
    "node": "node.js",
    "node js": "node.js",
    "postgres": "postgresql",
    "psql": "postgresql",
    "k8s": "kubernetes",
    "amazon web services": "aws",
    "google cloud": "gcp",
    "google cloud platform": "gcp",
    "rest": "rest apis",
    "rest api": "rest apis",
    "restful api": "rest apis",
    "restful apis": "rest apis",
    "ml": "machine learning",
    "natural language processing": "nlp",
    "cicd": "ci/cd",
    "ci cd": "ci/cd",
    "tailwind": "tailwind css",
    "tailwindcss": "tailwind css",
    "html5": "html",
    "css3": "css",
    "golang": "go",
    "oauth2": "oauth",
    "oauth 2.0": "oauth",
    "oidc": "oauth",
    "json web token": "jwt",
    "json web tokens": "jwt",
    "github action": "github actions",
    "gh actions": "github actions",
    "spark": "apache spark",
    "sklearn": "scikit-learn",
    "scikit learn": "scikit-learn",
    "a11y": "accessibility",
}

_CATEGORY_KEYWORDS: dict[str, tuple[str, ...]] = {
    "backend": ("backend", "api", "apis", "server", "microservice", "database", "sql", "rest"),
    "frontend": ("frontend", "front-end", "ui", "ux", "react", "next.js", "css", "accessibility"),
    "fullstack": ("fullstack", "full-stack", "full stack", "frontend", "backend", "web", "api"),
    "data_ml": (
        "data",
        "machine learning",
        "ml",
        "ai",
        "nlp",
        "pipeline",
        "analytics",
        "pytorch",
        "etl",
    ),
    "devops_cloud": (
        "devops",
        "sre",
        "infrastructure",
        "cloud",
        "kubernetes",
        "terraform",
        "docker",
        "ci/cd",
    ),
    "mobile": ("mobile", "ios", "android", "swift", "kotlin", "react native"),
    "qa_security": ("qa", "test", "testing", "automation", "playwright", "pytest", "security"),
    "product_engineering": ("product", "developer", "tooling", "workflow", "fullstack", "web"),
}

_MONTH_MAP: dict[str, int] = {
    "jan": 1,
    "january": 1,
    "feb": 2,
    "february": 2,
    "mar": 3,
    "march": 3,
    "apr": 4,
    "april": 4,
    "may": 5,
    "jun": 6,
    "june": 6,
    "jul": 7,
    "july": 7,
    "aug": 8,
    "august": 8,
    "sep": 9,
    "sept": 9,
    "september": 9,
    "oct": 10,
    "october": 10,
    "nov": 11,
    "november": 11,
    "dec": 12,
    "december": 12,
}

_DATE_TOKEN_PATTERN = (
    r"(?:"
    r"(?:jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|jun(?:e)?|"
    r"jul(?:y)?|aug(?:ust)?|sep(?:t(?:ember)?)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)"
    r"\s+\d{4}"
    r"|\d{1,2}/\d{4}"
    r"|(?:19|20)\d{2}"
    r")"
)
_RANGE_RE = re.compile(
    rf"({_DATE_TOKEN_PATTERN})\s*(?:-|–|—|to)\s*({_DATE_TOKEN_PATTERN}|present|current|now)",
    re.IGNORECASE,
)
_WORD_RE = re.compile(r"[a-z0-9.+#/-]+")

_TITLE_STOPWORDS = {
    "software",
    "engineer",
    "developer",
    "i",
    "ii",
    "iii",
    "senior",
    "associate",
    "intern",
    "early",
    "career",
    "in",
    "and",
    "or",
    "the",
    "of",
    "for",
}


@dataclass(frozen=True)
class MatchScoreBreakdown:
    """Component scores summing to the deterministic 0-100 match score."""

    required_skills_score: int
    preferred_skills_score: int
    experience_score: int
    role_relevance_score: int


@dataclass(frozen=True)
class JobMatchResult:
    """Explainable deterministic match evaluation for a candidate and job."""

    profile_available: bool
    match_score: int | None
    breakdown: MatchScoreBreakdown | None
    matched_skills: list[str]
    missing_skills: list[str]
    matched_preferred_skills: list[str]
    estimated_experience_years: float | None
    explanation: list[str]


def normalize_skill(skill: str) -> str:
    """Canonicalize a skill label for deterministic case- and alias-insensitive matching."""
    cleaned = re.sub(r"\s+", " ", skill.strip().lower())
    return _SKILL_ALIASES.get(cleaned, cleaned)


def _extract_candidate_skill_keys(profile: CandidateProfile) -> set[str]:
    keys: set[str] = set()
    for skill in profile.skills or []:
        if isinstance(skill, str) and skill.strip():
            keys.add(normalize_skill(skill))
    for project in profile.projects or []:
        if not isinstance(project, dict):
            continue
        for tech in project.get("technologies") or []:
            if isinstance(tech, str) and tech.strip():
                keys.add(normalize_skill(tech))
    return keys


def _parse_date_token(token: str, *, is_end: bool, reference_date: date) -> int | None:
    """Convert a date token into an integer month index (year * 12 + (month - 1))."""
    cleaned = token.strip().lower()
    if cleaned in {"present", "current", "now"}:
        return reference_date.year * 12 + (reference_date.month - 1)

    slash_match = re.fullmatch(r"(\d{1,2})/(\d{4})", cleaned)
    if slash_match:
        month = max(1, min(12, int(slash_match.group(1))))
        year = int(slash_match.group(2))
        return year * 12 + (month - 1)

    month_year_match = re.fullmatch(r"([a-z]+)\s+(\d{4})", cleaned)
    if month_year_match:
        month = _MONTH_MAP.get(month_year_match.group(1))
        year = int(month_year_match.group(2))
        if month is not None:
            return year * 12 + (month - 1)

    year_match = re.fullmatch(r"((?:19|20)\d{2})", cleaned)
    if year_match:
        year = int(year_match.group(1))
        month = 12 if is_end else 1
        return year * 12 + (month - 1)

    return None


def estimate_experience_years(
    experience_items: list[dict] | None,
    *,
    reference_date: date | None = None,
) -> tuple[float, bool]:
    """Estimate non-overlapping work experience years from structured date ranges.

    Returns ``(years, had_unparsed_entries)``.
    """
    if not experience_items:
        return 0.0, False

    ref = reference_date or utc_now().date()
    intervals: list[tuple[int, int]] = []
    unparsed_entries = 0

    for item in experience_items:
        if not isinstance(item, dict):
            continue
        raw_dates = item.get("dates")
        if not isinstance(raw_dates, str) or not raw_dates.strip():
            unparsed_entries += 1
            continue
        match = _RANGE_RE.search(raw_dates)
        if not match:
            unparsed_entries += 1
            continue
        start_m = _parse_date_token(match.group(1), is_end=False, reference_date=ref)
        end_m = _parse_date_token(match.group(2), is_end=True, reference_date=ref)
        if start_m is None or end_m is None or end_m < start_m:
            unparsed_entries += 1
            continue
        intervals.append((start_m, end_m + 1))

    if not intervals:
        return 0.0, unparsed_entries > 0

    intervals.sort()
    merged: list[list[int]] = [[intervals[0][0], intervals[0][1]]]
    for start_m, end_m in intervals[1:]:
        if start_m <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], end_m)
        else:
            merged.append([start_m, end_m])

    total_months = sum(end_m - start_m for start_m, end_m in merged)
    return round(total_months / 12.0, 1), unparsed_entries > 0


def _collect_profile_text(profile: CandidateProfile) -> str:
    parts: list[str] = []
    if profile.summary:
        parts.append(profile.summary)
    for skill in profile.skills or []:
        if isinstance(skill, str):
            parts.append(skill)
    for exp in profile.experience or []:
        if isinstance(exp, dict):
            for field in ("role", "organization", "description"):
                val = exp.get(field)
                if isinstance(val, str):
                    parts.append(val)
    for proj in profile.projects or []:
        if isinstance(proj, dict):
            for field in ("name", "description"):
                val = proj.get(field)
                if isinstance(val, str):
                    parts.append(val)
            for tech in proj.get("technologies") or []:
                if isinstance(tech, str):
                    parts.append(tech)
    return " ".join(parts).lower()


def _score_role_relevance(job: Job, profile: CandidateProfile) -> tuple[int, list[str]]:
    profile_text = _collect_profile_text(profile)
    if not profile_text.strip():
        return 0, []

    profile_tokens = set(_WORD_RE.findall(profile_text))
    category_terms = _CATEGORY_KEYWORDS.get(job.role_category, ())
    title_terms = [
        tok
        for tok in _WORD_RE.findall(job.title.lower())
        if len(tok) >= 2 and tok not in _TITLE_STOPWORDS
    ]

    candidate_terms: list[str] = []
    for term in [*category_terms, *title_terms]:
        if term not in candidate_terms:
            candidate_terms.append(term)

    if not candidate_terms:
        return 10, []

    hits: list[str] = []
    for term in candidate_terms:
        if " " in term:
            if term in profile_text:
                hits.append(term)
        elif term in profile_tokens:
            hits.append(term)

    ratio = min(1.0, len(hits) / min(4, len(candidate_terms)))
    return round(ratio * 15), hits[:4]


def evaluate_job_match(
    job: Job,
    profile: CandidateProfile | None,
    *,
    reference_date: date | None = None,
) -> JobMatchResult:
    """Compute a deterministic, explainable match score for a job and candidate profile."""
    required_skills = [s for s in (job.required_skills or []) if isinstance(s, str) and s.strip()]
    preferred_skills = [s for s in (job.preferred_skills or []) if isinstance(s, str) and s.strip()]

    if profile is None:
        return JobMatchResult(
            profile_available=False,
            match_score=None,
            breakdown=None,
            matched_skills=[],
            missing_skills=required_skills,
            matched_preferred_skills=[],
            estimated_experience_years=None,
            explanation=[
                "Upload a resume or save your candidate profile to compute a personalized "
                "match score and skill gap breakdown."
            ],
        )

    candidate_skill_keys = _extract_candidate_skill_keys(profile)

    matched_skills = [s for s in required_skills if normalize_skill(s) in candidate_skill_keys]
    missing_skills = [s for s in required_skills if normalize_skill(s) not in candidate_skill_keys]
    matched_preferred = [s for s in preferred_skills if normalize_skill(s) in candidate_skill_keys]

    if required_skills:
        required_score = round((len(matched_skills) / len(required_skills)) * 55)
    else:
        required_score = 55

    if preferred_skills:
        preferred_score = round((len(matched_preferred) / len(preferred_skills)) * 15)
    else:
        preferred_score = 15

    est_years, had_unparsed = estimate_experience_years(
        profile.experience,
        reference_date=reference_date,
    )
    if job.min_experience_years <= 0:
        experience_score = 15
    elif est_years >= job.min_experience_years:
        experience_score = 15
    else:
        experience_score = round((est_years / job.min_experience_years) * 15)

    role_score, role_hits = _score_role_relevance(job, profile)

    total_score = max(0, min(100, required_score + preferred_score + experience_score + role_score))
    breakdown = MatchScoreBreakdown(
        required_skills_score=required_score,
        preferred_skills_score=preferred_score,
        experience_score=experience_score,
        role_relevance_score=role_score,
    )

    explanation: list[str] = []
    if required_skills:
        if matched_skills:
            explanation.append(
                f"Matched {len(matched_skills)} of {len(required_skills)} required skills: "
                f"{', '.join(matched_skills)}."
            )
        else:
            explanation.append(
                f"Matched 0 of {len(required_skills)} required skills from your profile."
            )
        if missing_skills:
            explanation.append(f"Missing required skills: {', '.join(missing_skills)}.")
        else:
            explanation.append("All required skills are present in your profile.")

    if preferred_skills:
        if matched_preferred:
            explanation.append(
                f"Matched {len(matched_preferred)} of {len(preferred_skills)} preferred skills: "
                f"{', '.join(matched_preferred)}."
            )
        else:
            explanation.append("No preferred bonus skills matched yet.")

    if job.min_experience_years <= 0:
        explanation.append("Entry/internship friendly: 0+ years of experience required.")
    elif est_years >= job.min_experience_years:
        explanation.append(
            f"Estimated {est_years:.1f} years of listed experience meets the "
            f"{job.min_experience_years}+ year target."
        )
    elif est_years > 0:
        explanation.append(
            f"Estimated {est_years:.1f} years of listed experience vs. "
            f"{job.min_experience_years}+ years requested."
        )
    elif had_unparsed:
        explanation.append(
            f"Experience dates could not be parsed (role requests {job.min_experience_years}+ "
            "years)."
        )
    else:
        explanation.append(
            f"No dated work experience listed yet (role requests {job.min_experience_years}+ "
            "years)."
        )

    if role_hits:
        explanation.append(
            f"Profile content aligns with role keywords: {', '.join(role_hits)}."
        )
    else:
        explanation.append(
            f"Limited keyword overlap with {job.role_category.replace('_', ' ')} role focus."
        )

    return JobMatchResult(
        profile_available=True,
        match_score=total_score,
        breakdown=breakdown,
        matched_skills=matched_skills,
        missing_skills=missing_skills,
        matched_preferred_skills=matched_preferred,
        estimated_experience_years=est_years,
        explanation=explanation,
    )
