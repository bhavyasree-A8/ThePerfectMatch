"use client";

import { useRef, useState, type ChangeEvent, type DragEvent } from "react";
import {
  ApiRequestError,
  downloadResumeFile,
  getResumeDetail,
  triggerBlobDownload,
  uploadResume,
} from "@/lib/api";
import type { ResumeMetadataResponse, ResumeUploadResponse } from "@/lib/types";

const MAX_FILE_SIZE_BYTES = 5 * 1024 * 1024;
const ALLOWED_EXTENSIONS = [".pdf", ".docx"];

interface ResumeUploadPanelProps {
  accessToken: string | null;
  onUnauthorized: () => void;
  activeResume: ResumeMetadataResponse | null;
  latestResumeId: number | null;
  onUploadSuccess: (response: ResumeUploadResponse) => void;
}

function formatFileSize(bytes: number): string {
  if (bytes < 1024) {
    return `${bytes} B`;
  }
  if (bytes < 1024 * 1024) {
    return `${(bytes / 1024).toFixed(1)} KB`;
  }
  return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
}

function formatDateTime(iso: string): string {
  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) {
    return iso;
  }
  return date.toLocaleString(undefined, {
    dateStyle: "medium",
    timeStyle: "short",
  });
}

function validateSelectedFile(file: File): string | null {
  const lower = file.name.toLowerCase();
  const hasValidExt = ALLOWED_EXTENSIONS.some((ext) => lower.endsWith(ext));
  if (!hasValidExt) {
    return "Unsupported file type. Please choose a .pdf or .docx resume.";
  }
  if (file.size === 0) {
    return "The selected file is empty.";
  }
  if (file.size > MAX_FILE_SIZE_BYTES) {
    return "File exceeds the 5 MB upload limit.";
  }
  return null;
}

export function ResumeUploadPanel({
  accessToken,
  onUnauthorized,
  activeResume,
  latestResumeId,
  onUploadSuccess,
}: ResumeUploadPanelProps) {
  const fileInputRef = useRef<HTMLInputElement | null>(null);

  const [isDragging, setIsDragging] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [uploadError, setUploadError] = useState<string | null>(null);
  const [lastUpload, setLastUpload] = useState<ResumeUploadResponse | null>(null);

  const [downloadingId, setDownloadingId] = useState<number | null>(null);
  const [downloadError, setDownloadError] = useState<string | null>(null);

  const [rawTextOpen, setRawTextOpen] = useState(false);
  const [rawTextLoading, setRawTextLoading] = useState(false);
  const [rawTextContent, setRawTextContent] = useState<string | null>(null);
  const [rawTextError, setRawTextError] = useState<string | null>(null);

  const displayedResume = lastUpload?.resume ?? activeResume;
  const displayedResumeId = displayedResume?.id ?? latestResumeId;

  const processFile = async (file: File) => {
    setUploadError(null);
    setDownloadError(null);

    const validationError = validateSelectedFile(file);
    if (validationError) {
      setUploadError(validationError);
      return;
    }

    setUploading(true);
    try {
      const response = await uploadResume(file, {
        token: accessToken,
        onUnauthorized,
      });
      setLastUpload(response);
      setRawTextContent(response.resume.raw_text);
      setRawTextError(null);
      onUploadSuccess(response);
    } catch (error) {
      if (error instanceof ApiRequestError) {
        setUploadError(error.detail);
      } else {
        setUploadError("Failed to upload resume. Please try again.");
      }
    } finally {
      setUploading(false);
      if (fileInputRef.current) {
        fileInputRef.current.value = "";
      }
    }
  };

  const handleFileChange = (event: ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (file) {
      void processFile(file);
    }
  };

  const handleDrop = (event: DragEvent<HTMLDivElement>) => {
    event.preventDefault();
    event.stopPropagation();
    setIsDragging(false);
    if (uploading) {
      return;
    }
    const file = event.dataTransfer.files?.[0];
    if (file) {
      void processFile(file);
    }
  };

  const handleDownload = async (resume: ResumeMetadataResponse) => {
    setDownloadError(null);
    setDownloadingId(resume.id);
    try {
      const { blob, filename } = await downloadResumeFile(resume.id, resume.original_filename, {
        token: accessToken,
        onUnauthorized,
      });
      triggerBlobDownload(blob, filename);
    } catch (error) {
      if (error instanceof ApiRequestError) {
        setDownloadError(error.detail);
      } else {
        setDownloadError("Unable to download original resume file.");
      }
    } finally {
      setDownloadingId(null);
    }
  };

  const handleToggleRawText = async () => {
    if (rawTextOpen) {
      setRawTextOpen(false);
      return;
    }
    setRawTextOpen(true);

    if (lastUpload && lastUpload.resume.id === displayedResumeId) {
      setRawTextContent(lastUpload.resume.raw_text);
      return;
    }
    if (!displayedResumeId) {
      return;
    }

    setRawTextLoading(true);
    setRawTextError(null);
    try {
      const detail = await getResumeDetail(displayedResumeId, {
        token: accessToken,
        onUnauthorized,
      });
      setRawTextContent(detail.raw_text);
    } catch (error) {
      if (error instanceof ApiRequestError) {
        setRawTextError(error.detail);
      } else {
        setRawTextError("Unable to load extracted resume text.");
      }
    } finally {
      setRawTextLoading(false);
    }
  };

  const extractionBadge = (() => {
    const status = displayedResume?.extraction_status;
    if (status === "success") {
      return "border-emerald-200 bg-emerald-50 text-emerald-700";
    }
    if (status === "partial") {
      return "border-amber-200 bg-amber-50 text-amber-800";
    }
    return "border-rose-200 bg-rose-50 text-rose-700";
  })();

  const combinedWarnings =
    lastUpload?.warnings ?? displayedResume?.extraction_warnings ?? [];

  return (
    <section
      aria-label="Resume upload and management"
      className="rounded-2xl border border-[#E6E4F2] bg-white p-6 shadow-xs"
    >
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <h2 className="text-lg font-semibold text-[#17152D]">Resume Upload</h2>
          <p className="mt-1 text-sm text-[#4B4869]">
            Upload a text-based PDF or DOCX resume (max 5 MB). Original files are stored privately
            and parsed deterministically without fabricating details.
          </p>
        </div>
      </div>

      {/* Drag & drop zone */}
      <div
        onDragOver={(e) => {
          e.preventDefault();
          if (!uploading) setIsDragging(true);
        }}
        onDragLeave={(e) => {
          e.preventDefault();
          setIsDragging(false);
        }}
        onDrop={handleDrop}
        className={`mt-5 rounded-xl border-2 border-dashed p-6 text-center transition ${
          isDragging
            ? "border-[#6C55E8] bg-[#EDE9FF]/50"
            : "border-[#D9D5EE] bg-[#F8F8FC] hover:border-[#6C55E8]/60"
        }`}
      >
        <input
          ref={fileInputRef}
          id="resume-file-input"
          type="file"
          accept=".pdf,.docx,application/pdf,application/vnd.openxmlformats-officedocument.wordprocessingml.document"
          onChange={handleFileChange}
          disabled={uploading}
          className="sr-only"
        />

        <div className="mx-auto flex h-11 w-11 items-center justify-center rounded-xl bg-[#EDE9FF] text-[#6C55E8]">
          <svg className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={1.9}
              d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12"
            />
          </svg>
        </div>

        <p className="mt-3 text-sm font-medium text-[#17152D]">
          {uploading ? "Uploading and parsing resume..." : "Drag and drop your PDF or DOCX here"}
        </p>
        <p className="mt-1 text-xs text-[#5E5A7B]">
          Only selectable-text PDF or DOCX files up to 5 MB are supported
        </p>

        {uploading ? (
          <div className="mx-auto mt-4 max-w-xs space-y-2" role="status" aria-live="polite">
            <div className="h-2 w-full overflow-hidden rounded-full bg-[#EDE9FF]">
              <div className="h-full w-2/3 animate-pulse rounded-full bg-[#6C55E8]" />
            </div>
            <p className="text-xs font-medium text-[#6C55E8]">
              Validating file, extracting text, and parsing fields...
            </p>
          </div>
        ) : (
          <label
            htmlFor="resume-file-input"
            className="mt-4 inline-flex cursor-pointer items-center justify-center rounded-xl bg-[#6C55E8] px-4 py-2 text-sm font-semibold text-white shadow-xs transition hover:bg-[#5943D3]"
          >
            Choose PDF or DOCX
          </label>
        )}
      </div>

      {uploadError && (
        <div
          role="alert"
          className="mt-4 rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-800"
        >
          {uploadError}
        </div>
      )}

      {lastUpload?.is_duplicate && (
        <div
          role="status"
          className="mt-4 rounded-xl border border-[#DDD8F5] bg-[#EDE9FF]/60 px-4 py-3 text-sm text-[#17152D]"
        >
          <span className="font-semibold">Duplicate file detected:</span> This exact file was
          already uploaded (SHA-256 matched) and your existing stored document was reused.
        </div>
      )}

      {combinedWarnings.length > 0 && (
        <div
          role="status"
          className="mt-4 rounded-xl border border-amber-200 bg-amber-50 px-4 py-3 text-sm text-amber-900"
        >
          <p className="font-semibold">Extraction notices</p>
          <ul className="mt-1 list-disc space-y-0.5 pl-5 text-xs">
            {combinedWarnings.map((warning) => (
              <li key={warning}>{warning}</li>
            ))}
          </ul>
        </div>
      )}

      {/* Active / Uploaded Resume Metadata */}
      {displayedResume && (
        <div className="mt-5 rounded-xl border border-[#E6E4F2] bg-[#F8F8FC] p-4">
          <div className="flex flex-wrap items-start justify-between gap-3">
            <div className="min-w-0 space-y-1">
              <div className="flex flex-wrap items-center gap-2">
                <span className="truncate text-sm font-semibold text-[#17152D]">
                  {displayedResume.original_filename}
                </span>
                <span
                  className={`rounded-md border px-2 py-0.5 text-[11px] font-semibold uppercase ${extractionBadge}`}
                >
                  {displayedResume.extraction_status}
                </span>
              </div>
              <p className="text-xs text-[#5E5A7B]">
                {displayedResume.file_extension.toUpperCase()} &middot;{" "}
                {formatFileSize(displayedResume.file_size_bytes)} &middot; Uploaded{" "}
                {formatDateTime(displayedResume.created_at)}
              </p>
              <p className="font-mono text-[11px] text-[#5E5A7B]">
                SHA-256: {displayedResume.sha256_hash.slice(0, 16)}...
              </p>
            </div>

            <div className="flex flex-wrap items-center gap-2">
              <button
                type="button"
                onClick={() => void handleToggleRawText()}
                className="rounded-lg border border-[#D9D5EE] bg-white px-3 py-1.5 text-xs font-semibold text-[#17152D] transition hover:bg-[#F2F1FA]"
              >
                {rawTextOpen ? "Hide Extracted Text" : "View Extracted Text"}
              </button>

              <button
                type="button"
                onClick={() => void handleDownload(displayedResume)}
                disabled={downloadingId === displayedResume.id}
                className="inline-flex items-center gap-1.5 rounded-lg border border-[#6C55E8]/30 bg-white px-3 py-1.5 text-xs font-semibold text-[#6C55E8] transition hover:bg-[#EDE9FF]/50 disabled:cursor-not-allowed disabled:opacity-50"
              >
                {downloadingId === displayedResume.id ? "Downloading..." : "Download Original"}
              </button>
            </div>
          </div>

          {downloadError && (
            <p role="alert" className="mt-3 text-xs font-medium text-rose-700">
              {downloadError}
            </p>
          )}

          {rawTextOpen && (
            <div className="mt-4 border-t border-[#E6E4F2] pt-3">
              {rawTextLoading ? (
                <p className="text-xs text-[#5E5A7B]">Loading extracted text...</p>
              ) : rawTextError ? (
                <p role="alert" className="text-xs text-rose-700">
                  {rawTextError}
                </p>
              ) : (
                <pre className="max-h-60 overflow-auto whitespace-pre-wrap rounded-lg border border-[#E6E4F2] bg-white p-3 font-mono text-xs leading-relaxed text-[#3A3759]">
                  {rawTextContent || "No raw text available."}
                </pre>
              )}
            </div>
          )}
        </div>
      )}
    </section>
  );
}
