import re
from typing import Literal

from app.schemas.candidate import (
    CandidateProfileData,
    EducationItem,
    ExperienceItem,
    ParsedResumeResult,
    ProjectItem,
)

SectionKey = Literal[
    "summary",
    "skills",
    "education",
    "experience",
    "projects",
    "achievements",
]

MIN_PARSEABLE_NON_WHITESPACE_CHARS = 20

_SECTION_ALIASES: dict[SectionKey, tuple[str, ...]] = {
    "summary": (
        "summary",
        "professional summary",
        "career summary",
        "executive summary",
        "profile",
        "professional profile",
        "about",
        "about me",
        "objective",
        "career objective",
    ),
    "skills": (
        "skills",
        "technical skills",
        "core competencies",
        "competencies",
        "technologies",
        "tech stack",
        "tools and technologies",
        "tools & technologies",
        "skills & tools",
        "skills and tools",
        "programming languages",
    ),
    "education": (
        "education",
        "academic background",
        "academic qualifications",
        "educational background",
        "qualifications",
        "academics",
    ),
    "experience": (
        "experience",
        "work experience",
        "professional experience",
        "employment",
        "employment history",
        "work history",
        "career history",
        "internships",
    ),
    "projects": (
        "projects",
        "key projects",
        "personal projects",
        "academic projects",
        "selected projects",
        "notable projects",
    ),
    "achievements": (
        "achievements",
        "accomplishments",
        "awards",
        "awards & achievements",
        "awards and achievements",
        "honors",
        "honors & awards",
        "certifications",
        "certificates",
        "certifications & awards",
        "certifications and awards",
        "licenses & certifications",
        "licenses and certifications",
        "licences & certifications",
        "patents",
        "patents & certifications",
        "patents and certifications",
        "certifications & patents",
        "certifications and patents",
        "patents & publications",
        "publications & patents",
    ),
}

_HEADING_LOOKUP: dict[str, SectionKey] = {
    alias: key for key, aliases in _SECTION_ALIASES.items() for alias in aliases
}

_EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
_URL_RE = re.compile(r"(?:https?://\S+|www\.\S+|\b(?:linkedin\.com|github\.com)/\S+)", re.I)
_PHONE_RE = re.compile(
    r"(?<![\d+])(?:"
    r"(?:\+?\d{1,3}[\s.-]?)?(?:\(\d{2,4}\)[\s.-]?|\d{2,5}[\s.-])\d{3,10}(?:[\s.-]?\d{3,5})?"
    r"|\+\d{1,3}[\s.-]?\d{7,12}"
    r")(?!\d)"
)
_BARE_PHONE_RE = re.compile(r"(?<![\d+])\+?\d{10,13}(?!\d)")

_MONTH = (
    r"(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|"
    r"Jul(?:y)?|Aug(?:ust)?|Sep(?:t(?:ember)?)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)"
)
_DATE_TOKEN = rf"(?:{_MONTH}\s+\d{{4}}|\d{{1,2}}/\d{{4}}|(?:19|20)\d{{2}})"
_DATE_RANGE_RE = re.compile(
    rf"\b{_DATE_TOKEN}\s*(?:-|–|—|to)\s*(?:{_DATE_TOKEN}|Present|Current|Now)\b",
    re.IGNORECASE,
)
_SINGLE_YEAR_RE = re.compile(r"\b(?:19|20)\d{2}\b")

_GRADE_RE = re.compile(
    r"(?:\b(?:CGPA|GPA|Grade|Percentage|Score)\s*[:\-]?\s*\d+(?:\.\d+)?(?:\s*/\s*\d+(?:\.\d+)?)?%?"
    r"|\b\d+(?:\.\d+)?\s*/\s*(?:4(?:\.0)?|10(?:\.0)?)\b"
    r"|\b\d{2}(?:\.\d+)?%)",
    re.IGNORECASE,
)

_DEGREE_KEYWORDS_RE = re.compile(
    r"\b(?:B\.?\s*Tech|M\.?\s*Tech|B\.?\s*E\.?|M\.?\s*E\.?|B\.?\s*S\.?|M\.?\s*S\.?|"
    r"B\.?\s*Sc\.?|M\.?\s*Sc\.?|B\.?\s*C\.?\s*A\.?|M\.?\s*C\.?\s*A\.?|MBA|Ph\.?\s*D\.?|"
    r"Bachelor(?:'s)?|Master(?:'s)?|Doctorate|Associate|Diploma|"
    r"Intermediate|Pre-?University|PUC|Higher\s+Secondary|Senior\s+Secondary|"
    r"Secondary\s+School(?:\s+Education)?|High\s+School|Matriculation|"
    r"HSC|SSC|CBSE|ICSE|Class\s*(?:XII|X|12|10))\b",
    re.IGNORECASE,
)
_DEGREE_MODIFIER_RE = re.compile(
    r"^(?:Minor|Specialization|Honors|Honours|Track|Concentration|Stream|Branch)\s*:",
    re.IGNORECASE,
)
_INSTITUTION_KEYWORDS_RE = re.compile(
    r"\b(?:University|Institute|College|School|Academy|Polytechnic|IIT|NIT|IIIT|BITS)\b",
    re.IGNORECASE,
)
_ROLE_KEYWORDS_RE = re.compile(
    r"\b(?:Engineer|Developer|Architect|Programmer|Manager|Lead|Intern|Analyst|"
    r"Scientist|Consultant|Designer|Director|Specialist|Administrator|Coordinator|Fellow)\b",
    re.IGNORECASE,
)
_NON_NAME_WORDS = {
    "resume",
    "curriculum",
    "vitae",
    "cv",
    "profile",
    "summary",
    "engineer",
    "developer",
    "architect",
    "manager",
    "scientist",
    "analyst",
    "intern",
    "consultant",
    "designer",
    "senior",
    "junior",
    "staff",
    "principal",
    "lead",
    "software",
    "backend",
    "frontend",
    "fullstack",
    "full-stack",
    "remote",
    "available",
    "address",
    "location",
    "email",
    "phone",
    "mobile",
    "tel",
    "contact",
    "ai",
    "ml",
    "ui",
    "ux",
    "enthusiast",
    "aspirant",
    "student",
    "undergraduate",
    "graduate",
    "fresher",
    "researcher",
    "learner",
}

_BULLET_PREFIX_RE = re.compile(r"^(?:[•●▪◦‣]+\s*|[-*–—]+\s+|\d+[.)]\s+)")
_SKILL_CATEGORY_PREFIX_RE = re.compile(
    r"^(?:Programming\s+Languages|Languages|Frameworks(?:\s*&\s*Libraries)?|"
    r"Libraries|Tools(?:\s*&\s*(?:Platforms|Technologies))?|Database|Databases|"
    r"Cloud(?:\s*&\s*DevOps)?|DevOps|Core|Technologies|Tech\s*Stack|Electronics|"
    r"Hardware|Software|Technical\s+Areas|Areas\s+of\s+Interest|Operating\s+Systems|"
    r"Coursework|Relevant\s+Coursework|Other)\s*:\s*",
    re.IGNORECASE,
)
_STANDALONE_SKILL_SUBHEADINGS = {
    "programming languages",
    "languages",
    "frameworks",
    "frameworks & libraries",
    "frameworks and libraries",
    "libraries",
    "tools",
    "tools & platforms",
    "tools and platforms",
    "tools & technologies",
    "tools and technologies",
    "database",
    "databases",
    "cloud",
    "cloud & devops",
    "devops",
    "core",
    "technologies",
    "tech stack",
    "other",
    "electronics",
    "hardware",
    "software",
    "technical areas",
    "areas of interest",
    "operating systems",
    "coursework",
    "relevant coursework",
    "frontend",
    "backend",
}
_PROJECT_TECH_LINE_RE = re.compile(
    r"^(?:Tech\s*Stack|Technologies(?:\s+Used)?|Built\s+With|Tools|Stack)\s*:\s*(.+)$",
    re.IGNORECASE,
)


def _strip_bullet(line: str) -> tuple[str, bool]:
    stripped = line.strip()
    if _BULLET_PREFIX_RE.match(stripped):
        return _BULLET_PREFIX_RE.sub("", stripped, count=1).strip(), True
    return stripped, False


def _normalize_heading_candidate(text: str) -> str:
    cleaned = re.sub(r"^[=\-*#•\d.\s]+", "", text).strip()
    cleaned = re.sub(r"[=\-*#:\s]+$", "", cleaned).strip()
    cleaned = re.sub(r"\s+", " ", cleaned)
    return cleaned.lower()


def _detect_section_line(
    line: str,
    current_section: SectionKey | None = None,
) -> tuple[SectionKey, str | None] | None:
    stripped = line.strip()
    if not stripped:
        return None

    # Bulleted "Key: Value" lines inside an active section belong to that entry.
    if current_section is not None and _BULLET_PREFIX_RE.match(stripped) and ":" in stripped:
        return None

    # Keep inline tech-stack lines attached to the active experience or project entry.
    if current_section in {"experience", "projects"} and _PROJECT_TECH_LINE_RE.match(stripped):
        return None

    # Standalone heading (e.g., "TECHNICAL SKILLS", "=== Experience ===")
    normalized = _normalize_heading_candidate(stripped)
    if normalized in _HEADING_LOOKUP:
        return _HEADING_LOOKUP[normalized], None

    # Inline heading (e.g., "Skills: Python, FastAPI, Docker")
    if ":" in stripped:
        prefix, rest = stripped.split(":", 1)
        prefix_norm = _normalize_heading_candidate(prefix)
        if prefix_norm in _HEADING_LOOKUP:
            inline_content = rest.strip() or None
            return _HEADING_LOOKUP[prefix_norm], inline_content

    return None


def _split_sections(lines: list[str]) -> tuple[list[str], dict[SectionKey, list[str]]]:
    header_lines: list[str] = []
    sections: dict[SectionKey, list[str]] = {
        "summary": [],
        "skills": [],
        "education": [],
        "experience": [],
        "projects": [],
        "achievements": [],
    }
    current_section: SectionKey | None = None

    for raw_line in lines:
        line = raw_line.strip()
        detected = _detect_section_line(line, current_section=current_section)
        if detected is not None:
            section_key, inline_content = detected
            if current_section == section_key and inline_content is None and sections[section_key]:
                # Preserve sub-heading boundaries (e.g., "Tools & Technologies" inside "Skills").
                sections[section_key].append("")
            current_section = section_key
            if inline_content:
                sections[section_key].append(inline_content)
            continue

        if current_section is None:
            header_lines.append(line)
        else:
            sections[current_section].append(line)

    return header_lines, sections


def _extract_email(header_lines: list[str], full_text: str, warnings: list[str]) -> str | None:
    header_text = "\n".join(header_lines)
    header_matches = list(dict.fromkeys(_EMAIL_RE.findall(header_text)))
    all_matches = header_matches or list(dict.fromkeys(_EMAIL_RE.findall(full_text)))

    if not all_matches:
        warnings.append("Could not identify an email address.")
        return None
    if len(all_matches) > 1:
        warnings.append("Multiple email addresses found; selected the first one.")
    return all_matches[0]


def _is_plausible_phone(candidate: str) -> bool:
    digits = re.sub(r"\D", "", candidate)
    if not (10 <= len(digits) <= 15):
        return False
    # Reject year-like patterns such as "2020-2024" or "2021052023"
    if re.fullmatch(r"(?:19|20)\d{2}[\s.-]+(?:19|20)\d{2}", candidate.strip()):
        return False
    return True


def _extract_phone(
    header_lines: list[str],
    all_lines: list[str],
    warnings: list[str],
) -> str | None:
    search_blocks = ["\n".join(header_lines), "\n".join(all_lines[:15])]
    found: list[str] = []

    for block in search_blocks:
        matched_spans: list[tuple[int, int]] = []
        for regex in (_PHONE_RE, _BARE_PHONE_RE):
            for match in regex.finditer(block):
                if any(
                    start <= match.start() and match.end() <= end
                    for start, end in matched_spans
                ):
                    continue
                candidate = re.sub(r"\s+", " ", match.group(0).strip())
                if _is_plausible_phone(candidate) and candidate not in found:
                    found.append(candidate)
                    matched_spans.append((match.start(), match.end()))
        if found:
            break

    if not found:
        warnings.append("Could not identify a phone number.")
        return None
    if len(found) > 1:
        warnings.append("Multiple phone numbers found; selected the first one.")
    return found[0]


def _looks_like_person_name(candidate: str) -> bool:
    text = candidate.strip()
    if not text or len(text) > 60:
        return False
    if "@" in text or any(ch.isdigit() for ch in text):
        return False
    if _URL_RE.search(text):
        return False

    words = text.split()
    if not (2 <= len(words) <= 4):
        return False

    lowered = {w.lower().strip(".,") for w in words}
    if lowered & _NON_NAME_WORDS:
        return False

    for word in words:
        if not re.fullmatch(r"[A-Za-z][A-Za-z'.-]{0,29}", word):
            return False

    # Require most words to start uppercase (supports "Jane Doe", "JANE DOE", "Mary-Jane O'Connor")
    capitalized = sum(1 for w in words if w[0].isupper())
    return capitalized == len(words)


def _extract_full_name(header_lines: list[str], warnings: list[str]) -> str | None:
    candidates: list[str] = []

    for line in header_lines[:6]:
        if not line:
            continue
        cleaned_line = _EMAIL_RE.sub("", line)
        cleaned_line = _URL_RE.sub("", cleaned_line)
        cleaned_line = _PHONE_RE.sub("", cleaned_line)
        cleaned_line = re.sub(r"^(?:Name|Candidate)\s*:\s*", "", cleaned_line, flags=re.I)

        parts = re.split(r"[|•·]+", cleaned_line)
        for part in parts:
            segment = re.sub(r"\s+", " ", part.strip(" ,;:-"))
            if _looks_like_person_name(segment) and segment not in candidates:
                candidates.append(segment)

    if len(candidates) == 1:
        return candidates[0]

    if len(candidates) > 1:
        warnings.append(
            "Multiple candidate name lines detected in the header; "
            "left full_name blank to avoid guessing."
        )
        return None

    warnings.append("Could not reliably identify full name; please verify manually.")
    return None


def _extract_summary(lines: list[str]) -> str | None:
    cleaned = [line for line in lines if line]
    if not cleaned:
        return None
    return " ".join(cleaned)


def _split_skill_tokens(raw_text: str) -> list[str]:
    without_prefix = _SKILL_CATEGORY_PREFIX_RE.sub("", raw_text.strip())
    # Split on commas, pipes, bullets, semicolons, or spaced slashes (keep CI/CD, TCP/IP intact)
    tokens = re.split(r"[,|•·;]+|\s+/\s+", without_prefix)
    skills: list[str] = []
    for token in tokens:
        cleaned, _ = _strip_bullet(token)
        cleaned = cleaned.strip(" .:-")
        if 1 <= len(cleaned) <= 65:
            skills.append(cleaned)
    return skills


def _is_skill_subheading(line: str) -> bool:
    stripped = line.strip()
    if not stripped or any(sep in stripped for sep in (",", "|", "•", "·", ";")):
        return False
    return _normalize_heading_candidate(stripped) in _STANDALONE_SKILL_SUBHEADINGS


def _extract_skills(lines: list[str], warnings: list[str]) -> list[str]:
    skills: list[str] = []
    seen: set[str] = set()
    buffer: list[str] = []

    def flush_buffer() -> None:
        if not buffer:
            return
        combined = " ".join(buffer)
        buffer.clear()
        for skill in _split_skill_tokens(combined):
            key = skill.lower()
            if key not in seen:
                seen.add(key)
                skills.append(skill)

    for raw_line in lines:
        if not raw_line.strip():
            flush_buffer()
            continue

        line_text, is_bullet = _strip_bullet(raw_line)
        if not line_text:
            continue

        if _is_skill_subheading(line_text):
            flush_buffer()
            continue

        if is_bullet or _SKILL_CATEGORY_PREFIX_RE.match(line_text):
            flush_buffer()
            for skill in _split_skill_tokens(line_text):
                key = skill.lower()
                if key not in seen:
                    seen.add(key)
                    skills.append(skill)
            continue

        has_separators = bool(re.search(r"[,|•·;]", line_text))
        if buffer or has_separators:
            buffer.append(line_text)
        else:
            for skill in _split_skill_tokens(line_text):
                key = skill.lower()
                if key not in seen:
                    seen.add(key)
                    skills.append(skill)

    flush_buffer()

    if not skills:
        warnings.append("No skills section or identifiable skills found.")
    return skills


def _group_entries(lines: list[str], *, split_on_header_heuristic: bool = False) -> list[list[str]]:
    groups: list[list[str]] = []
    current: list[str] = []

    for line in lines:
        if not line:
            if current:
                groups.append(current)
                current = []
            continue

        _, is_bullet = _strip_bullet(line)
        starts_new_entry = False
        if (
            split_on_header_heuristic
            and current
            and not is_bullet
            and (_DATE_RANGE_RE.search(line) or "|" in line)
        ):
            # Only start a new entry if the existing entry already has at least one detail line
            has_body = len(current) >= 2 or any(_strip_bullet(prev)[1] for prev in current)
            if has_body:
                starts_new_entry = True

        if starts_new_entry:
            groups.append(current)
            current = [line]
        else:
            current.append(line)

    if current:
        groups.append(current)
    return groups


_GENERIC_SCHOOL_DEGREE_RE = re.compile(
    r"^(?:Secondary\s+School(?:\s+Education)?|Senior\s+Secondary(?:\s+Education)?|"
    r"Higher\s+Secondary(?:\s+Education)?|High\s+School(?:\s+Diploma)?)$",
    re.IGNORECASE,
)


def _is_pure_education_metadata_line(line: str) -> bool:
    cleaned = _GRADE_RE.sub("", line)
    cleaned = _DATE_RANGE_RE.sub("", cleaned)
    cleaned = _SINGLE_YEAR_RE.sub("", cleaned)
    cleaned = cleaned.strip(" ,;:-()|•·")
    return not cleaned


def _group_education_entries(lines: list[str]) -> list[list[str]]:
    groups: list[list[str]] = []
    current: list[str] = []
    current_has_metadata = False

    for raw_line in lines:
        line = raw_line.strip()
        if not line:
            if current:
                groups.append(current)
                current = []
                current_has_metadata = False
            continue

        is_pure_meta = _is_pure_education_metadata_line(line)
        has_meta = bool(
            _GRADE_RE.search(line)
            or _DATE_RANGE_RE.search(line)
            or _SINGLE_YEAR_RE.search(line)
        )

        if not current:
            current = [line]
            current_has_metadata = has_meta
            continue

        if is_pure_meta:
            current.append(line)
            current_has_metadata = True
            continue

        current_has_degree = any(_DEGREE_KEYWORDS_RE.search(prev) for prev in current)
        starts_new = current_has_metadata or (
            current_has_degree
            and (bool(_DEGREE_KEYWORDS_RE.search(line)) or "|" in line)
            and not _DEGREE_MODIFIER_RE.match(line)
        )

        if starts_new:
            groups.append(current)
            current = [line]
            current_has_metadata = has_meta
        else:
            current.append(line)
            if has_meta:
                current_has_metadata = True

    if current:
        groups.append(current)
    return groups


def _extract_education(lines: list[str]) -> list[EducationItem]:
    groups = _group_education_entries(lines)
    items: list[EducationItem] = []

    for group in groups:
        joined = " ".join(group)
        grade_match = _GRADE_RE.search(joined)
        grade = grade_match.group(0).strip() if grade_match else None

        date_match = _DATE_RANGE_RE.search(joined)
        dates = date_match.group(0).strip() if date_match else None
        if dates is None:
            year_matches = _SINGLE_YEAR_RE.findall(joined)
            if year_matches:
                dates = year_matches[-1]

        degree: str | None = None
        institution: str | None = None
        modifiers: list[str] = []
        unclassified: list[str] = []

        segments: list[str] = []
        for raw_line in group:
            text, _ = _strip_bullet(raw_line)
            split_pattern = (
                r"\s*[|•·]\s*|\s+-\s+(?=[A-Z])"
                if "|" in text
                else r"\s*[|•·,]\s*|\s+-\s+(?=[A-Z])"
            )
            for part in re.split(split_pattern, text):
                cleaned_part = _GRADE_RE.sub("", part)
                cleaned_part = _DATE_RANGE_RE.sub("", cleaned_part)
                cleaned_part = re.sub(r"\(\s*\)", "", cleaned_part)
                cleaned_part = cleaned_part.strip(" ,;:-()")
                if cleaned_part and not _SINGLE_YEAR_RE.fullmatch(cleaned_part):
                    segments.append(cleaned_part)

        for seg in segments:
            if _DEGREE_MODIFIER_RE.match(seg):
                modifiers.append(seg)
            elif _GENERIC_SCHOOL_DEGREE_RE.match(seg) and degree is None:
                degree = seg
            elif (
                _DEGREE_KEYWORDS_RE.search(seg)
                and not _INSTITUTION_KEYWORDS_RE.search(seg)
                and degree is None
            ):
                degree = seg
            elif (
                _INSTITUTION_KEYWORDS_RE.search(seg)
                and not _DEGREE_KEYWORDS_RE.search(seg)
                and institution is None
            ):
                institution = seg
            else:
                unclassified.append(seg)

        for seg in unclassified:
            if degree is None and _DEGREE_KEYWORDS_RE.search(seg):
                degree = seg
            elif institution is None and _INSTITUTION_KEYWORDS_RE.search(seg):
                institution = seg
            elif degree is None:
                degree = seg
            elif institution is None:
                institution = seg

        if modifiers and degree is not None:
            degree = f"{degree}, {', '.join(modifiers)}"

        if any([degree, institution, dates, grade]):
            items.append(
                EducationItem(
                    degree=degree,
                    institution=institution,
                    dates=dates,
                    grade=grade,
                )
            )

    return items


def _split_role_and_org(header_segments: list[str]) -> tuple[str | None, str | None]:
    if not header_segments:
        return None, None

    if len(header_segments) == 1:
        text = header_segments[0]
        at_match = re.split(r"\s+(?:at|@)\s+", text, maxsplit=1, flags=re.IGNORECASE)
        if len(at_match) == 2:
            return at_match[0].strip() or None, at_match[1].strip() or None
        if _ROLE_KEYWORDS_RE.search(text):
            return text, None
        return None, text

    first, second = header_segments[0], header_segments[1]
    first_is_role = bool(_ROLE_KEYWORDS_RE.search(first))
    second_is_role = bool(_ROLE_KEYWORDS_RE.search(second))

    if first_is_role and not second_is_role:
        return first, second
    if second_is_role and not first_is_role:
        return second, first
    # Conventional resume order: Role | Organization
    return first, second


def _has_complete_experience_header(header_segments: list[str]) -> bool:
    if len(header_segments) >= 2:
        return True
    if len(header_segments) == 1:
        return bool(re.search(r"\s+(?:at|@)\s+", header_segments[0], re.IGNORECASE))
    return False


def _extract_experience(lines: list[str], warnings: list[str]) -> list[ExperienceItem]:
    groups = _group_entries(lines, split_on_header_heuristic=True)
    items: list[ExperienceItem] = []

    for group in groups:
        dates: str | None = None
        header_segments: list[str] = []
        description_lines: list[str] = []

        for idx, raw_line in enumerate(group):
            cleaned, is_bullet = _strip_bullet(raw_line)
            if _PROJECT_TECH_LINE_RE.match(cleaned):
                continue

            if (is_bullet and idx > 0) or idx >= 2:
                description_lines.append(cleaned)
                continue

            date_match = _DATE_RANGE_RE.search(cleaned)
            if date_match and dates is None:
                dates = date_match.group(0).strip()
                cleaned = _DATE_RANGE_RE.sub("", cleaned).strip(" ,;:-()|")

            if not cleaned:
                continue

            # Route unbulleted line 1 prose to description when role+org were already parsed
            if idx == 1 and (
                _has_complete_experience_header(header_segments)
                or (len(cleaned.split()) > 10 and "|" not in cleaned)
            ):
                description_lines.append(cleaned)
                continue

            for part in re.split(r"\s*[|•·]\s*|\s+[-–—]\s+", cleaned):
                part_clean = part.strip(" ,;:-()")
                if part_clean:
                    header_segments.append(part_clean)

        role, organization = _split_role_and_org(header_segments)
        description = "\n".join(description_lines) if description_lines else None

        if any([organization, role, dates, description]):
            items.append(
                ExperienceItem(
                    organization=organization,
                    role=role,
                    dates=dates,
                    description=description,
                )
            )
            if organization is None or role is None:
                warnings.append(
                    "An experience entry could not be cleanly split into both role and "
                    "organization."
                )

    return items


def _group_project_entries(lines: list[str]) -> list[list[str]]:
    groups: list[list[str]] = []
    current: list[str] = []
    current_has_body = False

    non_empty_indices = [idx for idx, line in enumerate(lines) if line.strip()]
    next_non_empty_map: dict[int, str] = {}
    for pos, line_idx in enumerate(non_empty_indices[:-1]):
        next_non_empty_map[line_idx] = lines[non_empty_indices[pos + 1]].strip()

    for idx, raw_line in enumerate(lines):
        line = raw_line.strip()
        if not line:
            if current:
                groups.append(current)
                current = []
                current_has_body = False
            continue

        cleaned, is_bullet = _strip_bullet(line)
        is_tech_line = bool(_PROJECT_TECH_LINE_RE.match(cleaned))
        is_numbered_item = bool(re.match(r"^\d+[.)]\s+", line))

        if not current:
            current = [line]
            current_has_body = False
            continue

        if is_tech_line:
            current.append(line)
            current_has_body = True
            continue

        if is_bullet:
            if is_numbered_item and current_has_body:
                groups.append(current)
                current = [line]
                current_has_body = False
            else:
                current.append(line)
                current_has_body = True
            continue

        next_line = next_non_empty_map.get(idx, "")
        _, next_is_bullet = _strip_bullet(next_line)
        next_is_tech = bool(_PROJECT_TECH_LINE_RE.match(next_line))
        looks_like_title = (
            bool(cleaned)
            and not cleaned[0].islower()
            and not cleaned.endswith(".")
            and len(cleaned.split()) <= 14
        )

        if current_has_body and (
            next_is_bullet or next_is_tech or looks_like_title or "|" in cleaned
        ):
            groups.append(current)
            current = [line]
            current_has_body = False
        else:
            current.append(line)
            if len(cleaned.split()) > 10 or cleaned.endswith("."):
                current_has_body = True

    if current:
        groups.append(current)
    return groups


def _extract_projects(lines: list[str]) -> list[ProjectItem]:
    groups = _group_project_entries(lines)
    items: list[ProjectItem] = []

    for group in groups:
        name: str | None = None
        technologies: list[str] = []
        description_lines: list[str] = []

        for idx, raw_line in enumerate(group):
            cleaned, _ = _strip_bullet(raw_line)
            tech_match = _PROJECT_TECH_LINE_RE.match(cleaned)
            if tech_match:
                technologies.extend(_split_skill_tokens(tech_match.group(1)))
                continue

            if idx == 0 and name is None:
                if "|" in cleaned:
                    parts = [p.strip() for p in cleaned.split("|") if p.strip()]
                    name = parts[0] if parts else None
                    if len(parts) > 1:
                        technologies.extend(_split_skill_tokens(parts[1]))
                else:
                    paren_match = re.match(r"^(.+?)\s*\(([^()]+)\)\s*$", cleaned)
                    if paren_match:
                        name = paren_match.group(1).strip()
                        technologies.extend(_split_skill_tokens(paren_match.group(2)))
                    else:
                        name = cleaned
            else:
                description_lines.append(cleaned)

        description = "\n".join(description_lines) if description_lines else None
        if any([name, description, technologies]):
            items.append(
                ProjectItem(
                    name=name,
                    description=description,
                    technologies=technologies,
                )
            )

    return items


_ACHIEVEMENT_TITLE_HINT_RE = re.compile(
    r"\b(?:Patent|Certification|Certified|Certificate|Award|Winner|Finalist|"
    r"Scholarship|Fellowship|Publication|Honou?r|Medal)\b",
    re.IGNORECASE,
)


def _extract_achievements(lines: list[str]) -> list[str]:
    entries: list[list[str]] = []
    current: list[str] = []

    for raw_line in lines:
        line = raw_line.strip()
        if not line:
            if current:
                entries.append(current)
                current = []
            continue

        cleaned, is_bullet = _strip_bullet(line)
        if not cleaned:
            continue

        if is_bullet:
            if current:
                entries.append(current)
            current = [cleaned]
            continue

        if not current:
            current = [cleaned]
            continue

        prev_line = current[-1]
        is_title_like = not cleaned.endswith(".") and bool(
            _ACHIEVEMENT_TITLE_HINT_RE.search(cleaned)
        )
        starts_new_entry = (
            "|" in cleaned
            or is_title_like
            or (prev_line.endswith(".") and not cleaned[0].islower())
        )
        if starts_new_entry:
            entries.append(current)
            current = [cleaned]
        else:
            current.append(cleaned)

    if current:
        entries.append(current)

    achievements: list[str] = []
    seen: set[str] = set()
    for entry in entries:
        if len(entry) == 1:
            formatted = entry[0]
        else:
            title = entry[0]
            body = " ".join(entry[1:])
            formatted = f"{title} — {body}"
        key = formatted.lower()
        if formatted and key not in seen:
            seen.add(key)
            achievements.append(formatted)
    return achievements


def parse_resume_text(raw_text: str) -> ParsedResumeResult:
    """Conservatively parse extracted resume text into structured candidate fields.

    Preserves raw_text, never fabricates missing data, and emits extraction warnings
    when fields or sections cannot be reliably identified.
    """
    non_ws = re.sub(r"\s+", "", raw_text or "")
    if len(non_ws) < MIN_PARSEABLE_NON_WHITESPACE_CHARS:
        return ParsedResumeResult(
            profile=CandidateProfileData(),
            raw_text=raw_text,
            extraction_status="failed",
            warnings=[
                "Resume text is empty or too short to extract candidate information reliably."
            ],
        )

    lines = [line.rstrip() for line in raw_text.replace("\r\n", "\n").splitlines()]
    header_lines, sections = _split_sections(lines)
    warnings: list[str] = []

    full_name = _extract_full_name(header_lines, warnings)
    email = _extract_email(header_lines, raw_text, warnings)
    phone = _extract_phone(header_lines, lines, warnings)
    summary = _extract_summary(sections["summary"])
    skills = _extract_skills(sections["skills"], warnings)
    education = _extract_education(sections["education"])
    experience = _extract_experience(sections["experience"], warnings)
    projects = _extract_projects(sections["projects"])
    achievements = _extract_achievements(sections["achievements"])

    if not education:
        warnings.append("No education entries detected.")
    if not experience:
        warnings.append("No work experience entries detected.")

    profile = CandidateProfileData(
        full_name=full_name,
        email=email,
        phone=phone,
        summary=summary,
        skills=skills,
        education=education,
        experience=experience,
        projects=projects,
        achievements=achievements,
    )

    extraction_status: Literal["success", "partial", "failed"] = (
        "partial" if warnings else "success"
    )
    return ParsedResumeResult(
        profile=profile,
        raw_text=raw_text,
        extraction_status=extraction_status,
        warnings=list(dict.fromkeys(warnings)),
    )
