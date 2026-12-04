"use client";

import { useCallback, useEffect, useState } from "react";
import { useAuth } from "@/components/AuthProvider";
import { BrandSymbol } from "@/components/BrandMark";
import { ProfileEditorForm } from "@/components/ProfileEditorForm";
import { ResumeUploadPanel } from "@/components/ResumeUploadPanel";
import { ApiRequestError, getCandidateProfile, saveCandidateProfile } from "@/lib/api";
import type {
  CandidateProfileData,
  CandidateProfileResponse,
  CandidateProfileUpdate,
  ResumeMetadataResponse,
  ResumeUploadResponse,
} from "@/lib/types";

const EMPTY_PROFILE: CandidateProfileData = {
  full_name: null,
  email: null,
  phone: null,
  summary: null,
  skills: [],
  education: [],
  experience: [],
  projects: [],
  achievements: [],
};

export function ProfileWorkspace() {
  const { authMode, authReady, isAuthenticated, accessToken, handleUnauthorized } = useAuth();

  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState<string | null>(null);

  const [savedProfile, setSavedProfile] = useState<CandidateProfileResponse | null>(null);
  const [editorProfile, setEditorProfile] = useState<CandidateProfileData>(EMPTY_PROFILE);
  const [activeResume, setActiveResume] = useState<ResumeMetadataResponse | null>(null);
  const [activeResumeId, setActiveResumeId] = useState<number | null>(null);
  const [formVersion, setFormVersion] = useState(0);

  const [pendingParsedUpload, setPendingParsedUpload] = useState<ResumeUploadResponse | null>(null);
  const [saving, setSaving] = useState(false);
  const [saveError, setSaveError] = useState<string | null>(null);
  const [saveSuccessMessage, setSaveSuccessMessage] = useState<string | null>(null);

  const loadProfile = useCallback(async () => {
    if (!authReady) {
      return;
    }
    if (authMode === "supabase" && !isAuthenticated) {
      return;
    }

    setLoading(true);
    setLoadError(null);
    try {
      const profile = await getCandidateProfile({
        token: accessToken,
        onUnauthorized: handleUnauthorized,
      });
      setSavedProfile(profile);
      if (profile) {
        setEditorProfile(profile);
        setActiveResume(profile.active_resume);
        setActiveResumeId(profile.active_resume_id);
      } else {
        setEditorProfile(EMPTY_PROFILE);
        setActiveResume(null);
        setActiveResumeId(null);
      }
      setFormVersion((prev) => prev + 1);
    } catch (error) {
      if (error instanceof ApiRequestError) {
        setLoadError(error.detail);
      } else {
        setLoadError("Unable to load your candidate profile.");
      }
    } finally {
      setLoading(false);
    }
  }, [accessToken, authMode, authReady, handleUnauthorized, isAuthenticated]);

  useEffect(() => {
    let active = true;
    const timer = setTimeout(() => {
      if (active) {
        void loadProfile();
      }
    }, 0);
    return () => {
      active = false;
      clearTimeout(timer);
    };
  }, [loadProfile]);

  const handleUploadSuccess = (response: ResumeUploadResponse) => {
    setSaveError(null);
    setSaveSuccessMessage(null);
    setSavedProfile(response.saved_profile);

    if (response.profile_created || !savedProfile) {
      setEditorProfile(response.saved_profile);
      setActiveResume(response.resume);
      setActiveResumeId(response.resume.id);
      setPendingParsedUpload(null);
      setFormVersion((prev) => prev + 1);
      setSaveSuccessMessage(
        "Resume parsed and initial candidate profile saved. Review any field below.",
      );
      return;
    }

    // Existing saved profile was preserved by backend; let user decide before replacing form values.
    setPendingParsedUpload(response);
  };

  const handleApplyParsedUpload = () => {
    if (!pendingParsedUpload) {
      return;
    }
    setEditorProfile(pendingParsedUpload.parsed_profile);
    setActiveResume(pendingParsedUpload.resume);
    setActiveResumeId(pendingParsedUpload.resume.id);
    setFormVersion((prev) => prev + 1);
    setSaveSuccessMessage(
      `Loaded parsed fields from ${pendingParsedUpload.resume.original_filename}. Click Save Profile to persist changes.`,
    );
    setPendingParsedUpload(null);
  };

  const handleSaveProfile = async (payload: CandidateProfileUpdate) => {
    setSaving(true);
    setSaveError(null);
    setSaveSuccessMessage(null);

    try {
      const updated = await saveCandidateProfile(payload, {
        token: accessToken,
        onUnauthorized: handleUnauthorized,
      });
      setSavedProfile(updated);
      setEditorProfile(updated);
      setActiveResume(updated.active_resume);
      setActiveResumeId(updated.active_resume_id);
      setFormVersion((prev) => prev + 1);
      setSaveSuccessMessage("Candidate profile saved.");
    } catch (error) {
      if (error instanceof ApiRequestError) {
        setSaveError(error.detail);
      } else {
        setSaveError("Failed to save candidate profile.");
      }
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="space-y-6">
      <header className="flex flex-wrap items-start justify-between gap-4">
        <div className="space-y-1">
          <div className="inline-flex items-center gap-2 text-xs font-semibold tracking-wider text-[#6C55E8] uppercase">
            <BrandSymbol className="h-4 w-4" />
            <span>Candidate Workspace</span>
          </div>
          <h1 className="text-2xl font-bold tracking-tight text-[#17152D] sm:text-3xl">
            Profile &amp; Resume
          </h1>
          <p className="text-sm text-[#4B4869]">
            Upload your PDF or DOCX resume, inspect extracted text, and edit every profile detail.
          </p>
        </div>

        {savedProfile && (
          <div className="rounded-xl border border-[#E6E4F2] bg-white px-4 py-2.5 text-xs text-[#4B4869] shadow-xs">
            <span className="font-semibold text-[#17152D]">
              {savedProfile.skills.length} skills
            </span>{" "}
            &middot; {savedProfile.experience.length} experience &middot;{" "}
            {savedProfile.projects.length} projects
          </div>
        )}
      </header>

      {loading ? (
        <div className="space-y-6">
          <div className="h-52 animate-pulse rounded-2xl border border-[#E6E4F2] bg-white" />
          <div className="h-80 animate-pulse rounded-2xl border border-[#E6E4F2] bg-white" />
        </div>
      ) : loadError ? (
        <div
          role="alert"
          className="rounded-2xl border border-rose-200 bg-rose-50 p-6 text-sm text-rose-800"
        >
          <p className="font-semibold">Unable to load profile</p>
          <p className="mt-1">{loadError}</p>
          <button
            type="button"
            onClick={() => void loadProfile()}
            className="mt-4 rounded-xl bg-rose-700 px-4 py-2 text-xs font-semibold text-white transition hover:bg-rose-800"
          >
            Retry
          </button>
        </div>
      ) : (
        <>
          <ResumeUploadPanel
            accessToken={accessToken}
            onUnauthorized={handleUnauthorized}
            activeResume={activeResume}
            latestResumeId={activeResumeId}
            onUploadSuccess={handleUploadSuccess}
          />

          {pendingParsedUpload && (
            <div
              role="status"
              className="rounded-2xl border border-[#CFC8F0] bg-[#EDE9FF]/65 p-5 text-sm text-[#17152D]"
            >
              <div className="flex flex-wrap items-center justify-between gap-4">
                <div className="space-y-1">
                  <p className="font-semibold">
                    New resume parsed ({pendingParsedUpload.resume.original_filename})
                  </p>
                  <p className="text-xs text-[#3A3759]">
                    Your existing saved profile and manual edits were preserved. Would you like to
                    replace the form fields below with the newly extracted data?
                  </p>
                </div>

                <div className="flex flex-wrap gap-2">
                  <button
                    type="button"
                    onClick={handleApplyParsedUpload}
                    className="rounded-lg bg-[#6C55E8] px-3.5 py-2 text-xs font-semibold text-white transition hover:bg-[#5943D3]"
                  >
                    Apply Newly Parsed Fields
                  </button>
                  <button
                    type="button"
                    onClick={() => setPendingParsedUpload(null)}
                    className="rounded-lg border border-[#D9D5EE] bg-white px-3.5 py-2 text-xs font-semibold text-[#17152D] transition hover:bg-[#F8F8FC]"
                  >
                    Keep Current Profile
                  </button>
                </div>
              </div>
            </div>
          )}

          {!savedProfile && !pendingParsedUpload && (
            <div className="rounded-xl border border-[#E6E4F2] bg-white px-4 py-3 text-sm text-[#4B4869]">
              No saved profile yet. Upload a resume above to auto-fill your details, or fill out
              and save the profile form below directly.
            </div>
          )}

          <ProfileEditorForm
            key={formVersion}
            profile={editorProfile}
            activeResumeId={activeResumeId}
            saving={saving}
            saveError={saveError}
            saveSuccessMessage={saveSuccessMessage}
            onSave={handleSaveProfile}
          />
        </>
      )}
    </div>
  );
}
