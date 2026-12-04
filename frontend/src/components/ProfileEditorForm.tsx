"use client";

import { useState, type FormEvent, type KeyboardEvent } from "react";
import type {
  CandidateProfileData,
  CandidateProfileUpdate,
  EducationItem,
  ExperienceItem,
  ProjectItem,
} from "@/lib/types";

interface ProfileEditorFormProps {
  profile: CandidateProfileData;
  activeResumeId: number | null;
  saving: boolean;
  saveError: string | null;
  saveSuccessMessage: string | null;
  onSave: (payload: CandidateProfileUpdate) => Promise<void>;
}

interface EditableProjectItem {
  name: string | null;
  description: string | null;
  technologiesText: string;
}

function emptyEducation(): EducationItem {
  return { degree: "", institution: "", dates: "", grade: "" };
}

function emptyExperience(): ExperienceItem {
  return { role: "", organization: "", dates: "", description: "" };
}

function emptyProject(): EditableProjectItem {
  return { name: "", description: "", technologiesText: "" };
}

function toEditableProjects(items: ProjectItem[]): EditableProjectItem[] {
  return items.map((item) => ({
    name: item.name,
    description: item.description,
    technologiesText: item.technologies.join(", "),
  }));
}

function splitAndDedupeList(raw: string): string[] {
  const seen = new Set<string>();
  const result: string[] = [];
  for (const part of raw.split(",")) {
    const trimmed = part.trim();
    if (!trimmed) continue;
    const key = trimmed.toLowerCase();
    if (!seen.has(key)) {
      seen.add(key);
      result.push(trimmed);
    }
  }
  return result;
}

function normalizeOptional(value: string | null | undefined): string | null {
  if (!value) {
    return null;
  }
  const trimmed = value.trim();
  return trimmed.length > 0 ? trimmed : null;
}

export function ProfileEditorForm({
  profile,
  activeResumeId,
  saving,
  saveError,
  saveSuccessMessage,
  onSave,
}: ProfileEditorFormProps) {
  const [fullName, setFullName] = useState(profile.full_name ?? "");
  const [email, setEmail] = useState(profile.email ?? "");
  const [phone, setPhone] = useState(profile.phone ?? "");
  const [summary, setSummary] = useState(profile.summary ?? "");

  const [skills, setSkills] = useState<string[]>(profile.skills);
  const [skillInput, setSkillInput] = useState("");

  const [education, setEducation] = useState<EducationItem[]>(profile.education);
  const [experience, setExperience] = useState<ExperienceItem[]>(profile.experience);
  const [projects, setProjects] = useState<EditableProjectItem[]>(() =>
    toEditableProjects(profile.projects),
  );
  const [achievements, setAchievements] = useState<string[]>(profile.achievements);
  const [achievementInput, setAchievementInput] = useState("");

  const addSkillsFromInput = () => {
    const parts = skillInput
      .split(",")
      .map((item) => item.trim())
      .filter(Boolean);
    if (parts.length === 0) {
      return;
    }
    setSkills((prev) => {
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
  };

  const handleSkillKeyDown = (event: KeyboardEvent<HTMLInputElement>) => {
    if (event.key === "Enter" || event.key === ",") {
      event.preventDefault();
      addSkillsFromInput();
    }
  };

  const addAchievement = () => {
    const trimmed = achievementInput.trim();
    if (!trimmed) {
      return;
    }
    setAchievements((prev) => {
      if (prev.some((item) => item.toLowerCase() === trimmed.toLowerCase())) {
        return prev;
      }
      return [...prev, trimmed];
    });
    setAchievementInput("");
  };

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();

    const cleanedEducation = education
      .map((item) => ({
        degree: normalizeOptional(item.degree),
        institution: normalizeOptional(item.institution),
        dates: normalizeOptional(item.dates),
        grade: normalizeOptional(item.grade),
      }))
      .filter((item) => item.degree || item.institution || item.dates || item.grade);

    const cleanedExperience = experience
      .map((item) => ({
        role: normalizeOptional(item.role),
        organization: normalizeOptional(item.organization),
        dates: normalizeOptional(item.dates),
        description: normalizeOptional(item.description),
      }))
      .filter((item) => item.role || item.organization || item.dates || item.description);

    const cleanedProjects = projects
      .map((item) => ({
        name: normalizeOptional(item.name),
        description: normalizeOptional(item.description),
        technologies: splitAndDedupeList(item.technologiesText),
      }))
      .filter((item) => item.name || item.description || item.technologies.length > 0);

    const payload: CandidateProfileUpdate = {
      full_name: normalizeOptional(fullName),
      email: normalizeOptional(email),
      phone: normalizeOptional(phone),
      summary: normalizeOptional(summary),
      skills,
      education: cleanedEducation,
      experience: cleanedExperience,
      projects: cleanedProjects,
      achievements: achievements.map((a) => a.trim()).filter(Boolean),
      active_resume_id: activeResumeId,
    };

    await onSave(payload);
  };

  const inputClasses =
    "mt-1 w-full rounded-xl border border-[#D9D5EE] bg-white px-3.5 py-2 text-sm text-[#17152D] placeholder:text-[#8E8AA8] focus:border-[#6C55E8] focus:ring-2 focus:ring-[#EDE9FF] focus:outline-none";

  return (
    <form
      onSubmit={(e) => void handleSubmit(e)}
      className="space-y-6 rounded-2xl border border-[#E6E4F2] bg-white p-6 shadow-xs"
    >
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-[#F0EEF8] pb-4">
        <div>
          <h2 className="text-lg font-semibold text-[#17152D]">Candidate Profile</h2>
          <p className="mt-0.5 text-sm text-[#4B4869]">
            Review extracted details and save manual edits. Your saved profile powers deterministic
            job matching.
          </p>
        </div>

        <button
          type="submit"
          disabled={saving}
          className="rounded-xl bg-[#6C55E8] px-5 py-2.5 text-sm font-semibold text-white shadow-xs transition hover:bg-[#5943D3] disabled:cursor-not-allowed disabled:opacity-60"
        >
          {saving ? "Saving..." : "Save Profile"}
        </button>
      </div>

      {saveError && (
        <div
          role="alert"
          className="rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-800"
        >
          {saveError}
        </div>
      )}

      {saveSuccessMessage && (
        <div
          role="status"
          className="rounded-xl border border-emerald-200 bg-emerald-50 px-4 py-3 text-sm font-medium text-emerald-800"
        >
          {saveSuccessMessage}
        </div>
      )}

      {/* Personal & Contact Info */}
      <fieldset className="space-y-4">
        <legend className="text-sm font-semibold text-[#17152D]">Personal &amp; Contact</legend>
        <div className="grid gap-4 sm:grid-cols-3">
          <div>
            <label htmlFor="profile-full-name" className="block text-xs font-semibold text-[#3A3759]">
              Full Name
            </label>
            <input
              id="profile-full-name"
              type="text"
              value={fullName}
              onChange={(e) => setFullName(e.target.value)}
              placeholder="Jane Doe"
              className={inputClasses}
            />
          </div>
          <div>
            <label htmlFor="profile-email" className="block text-xs font-semibold text-[#3A3759]">
              Email
            </label>
            <input
              id="profile-email"
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="jane@example.com"
              className={inputClasses}
            />
          </div>
          <div>
            <label htmlFor="profile-phone" className="block text-xs font-semibold text-[#3A3759]">
              Phone
            </label>
            <input
              id="profile-phone"
              type="tel"
              value={phone}
              onChange={(e) => setPhone(e.target.value)}
              placeholder="+1 415 555 0192"
              className={inputClasses}
            />
          </div>
        </div>

        <div>
          <label htmlFor="profile-summary" className="block text-xs font-semibold text-[#3A3759]">
            Professional Summary
          </label>
          <textarea
            id="profile-summary"
            rows={3}
            value={summary}
            onChange={(e) => setSummary(e.target.value)}
            placeholder="Brief overview of your engineering focus, strengths, and target roles..."
            className={inputClasses}
          />
        </div>
      </fieldset>

      {/* Skills */}
      <fieldset className="space-y-3 border-t border-[#F0EEF8] pt-5">
        <legend className="text-sm font-semibold text-[#17152D]">
          Skills ({skills.length})
        </legend>

        <div className="flex flex-wrap gap-2">
          {skills.length === 0 ? (
            <p className="text-xs text-[#5E5A7B]">No skills added yet.</p>
          ) : (
            skills.map((skill) => (
              <span
                key={skill}
                className="inline-flex items-center gap-1.5 rounded-lg border border-[#DDD8F5] bg-[#EDE9FF]/60 px-2.5 py-1 text-xs font-medium text-[#17152D]"
              >
                {skill}
                <button
                  type="button"
                  onClick={() => setSkills((prev) => prev.filter((item) => item !== skill))}
                  aria-label={`Remove skill ${skill}`}
                  className="rounded px-1 text-[#5E5A7B] hover:bg-white hover:text-[#17152D]"
                >
                  &times;
                </button>
              </span>
            ))
          )}
        </div>

        <div className="flex flex-col gap-2 sm:flex-row">
          <input
            id="profile-skill-input"
            type="text"
            value={skillInput}
            onChange={(e) => setSkillInput(e.target.value)}
            onKeyDown={handleSkillKeyDown}
            placeholder="Add skills (comma-separated or press Enter, e.g. Python, PostgreSQL)"
            aria-label="Add skill"
            className="w-full rounded-xl border border-[#D9D5EE] bg-white px-3.5 py-2 text-sm text-[#17152D] placeholder:text-[#8E8AA8] focus:border-[#6C55E8] focus:ring-2 focus:ring-[#EDE9FF] focus:outline-none"
          />
          <button
            type="button"
            onClick={addSkillsFromInput}
            className="shrink-0 rounded-xl border border-[#D9D5EE] bg-[#F8F8FC] px-4 py-2 text-xs font-semibold text-[#17152D] transition hover:bg-[#EDE9FF]/60"
          >
            Add Skill
          </button>
        </div>
      </fieldset>

      {/* Experience */}
      <fieldset className="space-y-3 border-t border-[#F0EEF8] pt-5">
        <div className="flex items-center justify-between">
          <legend className="text-sm font-semibold text-[#17152D]">
            Experience ({experience.length})
          </legend>
          <button
            type="button"
            onClick={() => setExperience((prev) => [...prev, emptyExperience()])}
            className="rounded-lg border border-[#D9D5EE] bg-white px-3 py-1.5 text-xs font-semibold text-[#6C55E8] transition hover:bg-[#EDE9FF]/50"
          >
            + Add Experience
          </button>
        </div>

        {experience.length === 0 ? (
          <p className="text-xs text-[#5E5A7B]">No experience entries yet.</p>
        ) : (
          <div className="space-y-4">
            {experience.map((item, idx) => (
              <div
                key={`exp-${idx}`}
                className="rounded-xl border border-[#E6E4F2] bg-[#F8F8FC] p-4 space-y-3"
              >
                <div className="flex items-center justify-between">
                  <span className="text-xs font-semibold text-[#4B4869]">
                    Role #{idx + 1}
                  </span>
                  <button
                    type="button"
                    onClick={() =>
                      setExperience((prev) => prev.filter((_, itemIdx) => itemIdx !== idx))
                    }
                    className="text-xs font-medium text-rose-700 hover:underline"
                  >
                    Remove
                  </button>
                </div>

                <div className="grid gap-3 sm:grid-cols-3">
                  <div>
                    <label
                      htmlFor={`exp-role-${idx}`}
                      className="block text-xs font-medium text-[#3A3759]"
                    >
                      Role / Title
                    </label>
                    <input
                      id={`exp-role-${idx}`}
                      type="text"
                      value={item.role ?? ""}
                      onChange={(e) =>
                        setExperience((prev) =>
                          prev.map((row, i) => (i === idx ? { ...row, role: e.target.value } : row)),
                        )
                      }
                      placeholder="Backend Engineer"
                      className={inputClasses}
                    />
                  </div>
                  <div>
                    <label
                      htmlFor={`exp-org-${idx}`}
                      className="block text-xs font-medium text-[#3A3759]"
                    >
                      Organization
                    </label>
                    <input
                      id={`exp-org-${idx}`}
                      type="text"
                      value={item.organization ?? ""}
                      onChange={(e) =>
                        setExperience((prev) =>
                          prev.map((row, i) =>
                            i === idx ? { ...row, organization: e.target.value } : row,
                          ),
                        )
                      }
                      placeholder="Acme Corp"
                      className={inputClasses}
                    />
                  </div>
                  <div>
                    <label
                      htmlFor={`exp-dates-${idx}`}
                      className="block text-xs font-medium text-[#3A3759]"
                    >
                      Dates
                    </label>
                    <input
                      id={`exp-dates-${idx}`}
                      type="text"
                      value={item.dates ?? ""}
                      onChange={(e) =>
                        setExperience((prev) =>
                          prev.map((row, i) =>
                            i === idx ? { ...row, dates: e.target.value } : row,
                          ),
                        )
                      }
                      placeholder="Jan 2023 - Present"
                      className={inputClasses}
                    />
                  </div>
                </div>

                <div>
                  <label
                    htmlFor={`exp-desc-${idx}`}
                    className="block text-xs font-medium text-[#3A3759]"
                  >
                    Description
                  </label>
                  <textarea
                    id={`exp-desc-${idx}`}
                    rows={2}
                    value={item.description ?? ""}
                    onChange={(e) =>
                      setExperience((prev) =>
                        prev.map((row, i) =>
                          i === idx ? { ...row, description: e.target.value } : row,
                        ),
                      )
                    }
                    placeholder="Key responsibilities and outcomes..."
                    className={inputClasses}
                  />
                </div>
              </div>
            ))}
          </div>
        )}
      </fieldset>

      {/* Education */}
      <fieldset className="space-y-3 border-t border-[#F0EEF8] pt-5">
        <div className="flex items-center justify-between">
          <legend className="text-sm font-semibold text-[#17152D]">
            Education ({education.length})
          </legend>
          <button
            type="button"
            onClick={() => setEducation((prev) => [...prev, emptyEducation()])}
            className="rounded-lg border border-[#D9D5EE] bg-white px-3 py-1.5 text-xs font-semibold text-[#6C55E8] transition hover:bg-[#EDE9FF]/50"
          >
            + Add Education
          </button>
        </div>

        {education.length === 0 ? (
          <p className="text-xs text-[#5E5A7B]">No education entries yet.</p>
        ) : (
          <div className="space-y-4">
            {education.map((item, idx) => (
              <div
                key={`edu-${idx}`}
                className="rounded-xl border border-[#E6E4F2] bg-[#F8F8FC] p-4 space-y-3"
              >
                <div className="flex items-center justify-between">
                  <span className="text-xs font-semibold text-[#4B4869]">
                    Education #{idx + 1}
                  </span>
                  <button
                    type="button"
                    onClick={() =>
                      setEducation((prev) => prev.filter((_, itemIdx) => itemIdx !== idx))
                    }
                    className="text-xs font-medium text-rose-700 hover:underline"
                  >
                    Remove
                  </button>
                </div>

                <div className="grid gap-3 sm:grid-cols-2">
                  <div>
                    <label
                      htmlFor={`edu-degree-${idx}`}
                      className="block text-xs font-medium text-[#3A3759]"
                    >
                      Degree / Program
                    </label>
                    <input
                      id={`edu-degree-${idx}`}
                      type="text"
                      value={item.degree ?? ""}
                      onChange={(e) =>
                        setEducation((prev) =>
                          prev.map((row, i) =>
                            i === idx ? { ...row, degree: e.target.value } : row,
                          ),
                        )
                      }
                      placeholder="B.S. Computer Science"
                      className={inputClasses}
                    />
                  </div>
                  <div>
                    <label
                      htmlFor={`edu-inst-${idx}`}
                      className="block text-xs font-medium text-[#3A3759]"
                    >
                      Institution
                    </label>
                    <input
                      id={`edu-inst-${idx}`}
                      type="text"
                      value={item.institution ?? ""}
                      onChange={(e) =>
                        setEducation((prev) =>
                          prev.map((row, i) =>
                            i === idx ? { ...row, institution: e.target.value } : row,
                          ),
                        )
                      }
                      placeholder="State University"
                      className={inputClasses}
                    />
                  </div>
                  <div>
                    <label
                      htmlFor={`edu-dates-${idx}`}
                      className="block text-xs font-medium text-[#3A3759]"
                    >
                      Dates
                    </label>
                    <input
                      id={`edu-dates-${idx}`}
                      type="text"
                      value={item.dates ?? ""}
                      onChange={(e) =>
                        setEducation((prev) =>
                          prev.map((row, i) =>
                            i === idx ? { ...row, dates: e.target.value } : row,
                          ),
                        )
                      }
                      placeholder="2019 - 2023"
                      className={inputClasses}
                    />
                  </div>
                  <div>
                    <label
                      htmlFor={`edu-grade-${idx}`}
                      className="block text-xs font-medium text-[#3A3759]"
                    >
                      Grade / GPA
                    </label>
                    <input
                      id={`edu-grade-${idx}`}
                      type="text"
                      value={item.grade ?? ""}
                      onChange={(e) =>
                        setEducation((prev) =>
                          prev.map((row, i) =>
                            i === idx ? { ...row, grade: e.target.value } : row,
                          ),
                        )
                      }
                      placeholder="3.8 / 4.0"
                      className={inputClasses}
                    />
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </fieldset>

      {/* Projects */}
      <fieldset className="space-y-3 border-t border-[#F0EEF8] pt-5">
        <div className="flex items-center justify-between">
          <legend className="text-sm font-semibold text-[#17152D]">
            Projects ({projects.length})
          </legend>
          <button
            type="button"
            onClick={() => setProjects((prev) => [...prev, emptyProject()])}
            className="rounded-lg border border-[#D9D5EE] bg-white px-3 py-1.5 text-xs font-semibold text-[#6C55E8] transition hover:bg-[#EDE9FF]/50"
          >
            + Add Project
          </button>
        </div>

        {projects.length === 0 ? (
          <p className="text-xs text-[#5E5A7B]">No projects listed yet.</p>
        ) : (
          <div className="space-y-4">
            {projects.map((item, idx) => (
              <div
                key={`proj-${idx}`}
                className="rounded-xl border border-[#E6E4F2] bg-[#F8F8FC] p-4 space-y-3"
              >
                <div className="flex items-center justify-between">
                  <span className="text-xs font-semibold text-[#4B4869]">
                    Project #{idx + 1}
                  </span>
                  <button
                    type="button"
                    onClick={() =>
                      setProjects((prev) => prev.filter((_, itemIdx) => itemIdx !== idx))
                    }
                    className="text-xs font-medium text-rose-700 hover:underline"
                  >
                    Remove
                  </button>
                </div>

                <div className="grid gap-3 sm:grid-cols-2">
                  <div>
                    <label
                      htmlFor={`proj-name-${idx}`}
                      className="block text-xs font-medium text-[#3A3759]"
                    >
                      Project Name
                    </label>
                    <input
                      id={`proj-name-${idx}`}
                      type="text"
                      value={item.name ?? ""}
                      onChange={(e) =>
                        setProjects((prev) =>
                          prev.map((row, i) => (i === idx ? { ...row, name: e.target.value } : row)),
                        )
                      }
                      placeholder="API Gateway Service"
                      className={inputClasses}
                    />
                  </div>
                  <div>
                    <label
                      htmlFor={`proj-tech-${idx}`}
                      className="block text-xs font-medium text-[#3A3759]"
                    >
                      Technologies (comma-separated)
                    </label>
                    <input
                      id={`proj-tech-${idx}`}
                      type="text"
                      value={item.technologiesText}
                      onChange={(e) =>
                        setProjects((prev) =>
                          prev.map((row, i) =>
                            i === idx ? { ...row, technologiesText: e.target.value } : row,
                          ),
                        )
                      }
                      placeholder="Python, FastAPI, Docker"
                      className={inputClasses}
                    />
                  </div>
                </div>

                <div>
                  <label
                    htmlFor={`proj-desc-${idx}`}
                    className="block text-xs font-medium text-[#3A3759]"
                  >
                    Description
                  </label>
                  <textarea
                    id={`proj-desc-${idx}`}
                    rows={2}
                    value={item.description ?? ""}
                    onChange={(e) =>
                      setProjects((prev) =>
                        prev.map((row, i) =>
                          i === idx ? { ...row, description: e.target.value } : row,
                        ),
                      )
                    }
                    placeholder="What it does and your contribution..."
                    className={inputClasses}
                  />
                </div>
              </div>
            ))}
          </div>
        )}
      </fieldset>

      {/* Achievements */}
      <fieldset className="space-y-3 border-t border-[#F0EEF8] pt-5">
        <legend className="text-sm font-semibold text-[#17152D]">
          Achievements &amp; Certifications ({achievements.length})
        </legend>

        {achievements.length > 0 && (
          <ul className="space-y-2">
            {achievements.map((item, idx) => (
              <li
                key={`ach-${idx}`}
                className="flex items-center justify-between gap-3 rounded-xl border border-[#E6E4F2] bg-[#F8F8FC] px-3.5 py-2 text-sm text-[#17152D]"
              >
                <span>{item}</span>
                <button
                  type="button"
                  onClick={() =>
                    setAchievements((prev) => prev.filter((_, itemIdx) => itemIdx !== idx))
                  }
                  className="shrink-0 text-xs font-medium text-rose-700 hover:underline"
                >
                  Remove
                </button>
              </li>
            ))}
          </ul>
        )}

        <div className="flex flex-col gap-2 sm:flex-row">
          <input
            type="text"
            value={achievementInput}
            onChange={(e) => setAchievementInput(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === "Enter") {
                e.preventDefault();
                addAchievement();
              }
            }}
            placeholder="Add an award, certification, or notable achievement..."
            aria-label="Add achievement"
            className="w-full rounded-xl border border-[#D9D5EE] bg-white px-3.5 py-2 text-sm text-[#17152D] placeholder:text-[#8E8AA8] focus:border-[#6C55E8] focus:ring-2 focus:ring-[#EDE9FF] focus:outline-none"
          />
          <button
            type="button"
            onClick={addAchievement}
            className="shrink-0 rounded-xl border border-[#D9D5EE] bg-[#F8F8FC] px-4 py-2 text-xs font-semibold text-[#17152D] transition hover:bg-[#EDE9FF]/60"
          >
            Add Achievement
          </button>
        </div>
      </fieldset>

      <div className="flex flex-wrap items-center justify-end gap-3 border-t border-[#F0EEF8] pt-4">
        <button
          type="submit"
          disabled={saving}
          className="rounded-xl bg-[#6C55E8] px-6 py-2.5 text-sm font-semibold text-white shadow-xs transition hover:bg-[#5943D3] disabled:cursor-not-allowed disabled:opacity-60"
        >
          {saving ? "Saving..." : "Save Profile"}
        </button>
      </div>
    </form>
  );
}
