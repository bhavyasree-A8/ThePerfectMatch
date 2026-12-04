import type {
  CandidateProfileResponse,
  CandidateProfileUpdate,
  HealthCheckResult,
  HealthPayload,
  JobDetailResponse,
  JobListResponse,
  JobSearchParams,
  JobSortOption,
  ResumeDetailResponse,
  ResumeUploadResponse,
  SaveJobResponse,
} from "@/lib/types";

export type { HealthCheckResult, HealthPayload } from "@/lib/types";

const DEFAULT_API_BASE_URL = "http://localhost:8000";
const HEALTH_REQUEST_TIMEOUT_MS = 5000;
const API_REQUEST_TIMEOUT_MS = 20000;

export interface ApiRequestOptions {
  token?: string | null;
  onUnauthorized?: () => void;
  signal?: AbortSignal;
}

export class ApiRequestError extends Error {
  readonly status: number;
  readonly detail: string;
  readonly isUnauthorized: boolean;
  readonly isNetworkError: boolean;

  constructor(
    detail: string,
    options: {
      status: number;
      isNetworkError?: boolean;
    },
  ) {
    super(detail);
    this.name = "ApiRequestError";
    this.status = options.status;
    this.detail = detail;
    this.isUnauthorized = options.status === 401;
    this.isNetworkError = Boolean(options.isNetworkError);
  }
}

export function getApiBaseUrl(): string {
  const configured = process.env.NEXT_PUBLIC_API_URL?.trim();
  const baseUrl = configured && configured.length > 0 ? configured : DEFAULT_API_BASE_URL;
  return baseUrl.replace(/\/+$/, "");
}

function isHealthPayload(value: unknown): value is HealthPayload {
  if (typeof value !== "object" || value === null) {
    return false;
  }
  const record = value as Record<string, unknown>;
  return (
    (record.status === "ok" || record.status === "degraded") &&
    record.api === "ok" &&
    (record.database === "ok" || record.database === "error") &&
    typeof record.environment === "string"
  );
}

export async function fetchBackendHealth(): Promise<HealthCheckResult> {
  const endpoint = `${getApiBaseUrl()}/api/health`;
  const controller = new AbortController();
  const timeoutId = setTimeout(() => controller.abort(), HEALTH_REQUEST_TIMEOUT_MS);

  try {
    const response = await fetch(endpoint, {
      method: "GET",
      cache: "no-store",
      signal: controller.signal,
    });

    let parsedBody: unknown = null;
    try {
      parsedBody = await response.json();
    } catch {
      parsedBody = null;
    }

    if (response.status === 200 && isHealthPayload(parsedBody)) {
      return {
        kind: "healthy",
        payload: parsedBody,
      };
    }

    if (response.status === 503 && isHealthPayload(parsedBody)) {
      return {
        kind: "degraded",
        payload: parsedBody,
        httpStatus: response.status,
      };
    }

    return {
      kind: "network_error",
      httpStatus: response.status,
      message: `Unexpected health response (HTTP ${response.status}).`,
    };
  } catch (error) {
    const isTimeout = error instanceof Error && error.name === "AbortError";
    return {
      kind: "network_error",
      message: isTimeout
        ? "Health check timed out while contacting the backend service."
        : "Unable to reach the backend service. Ensure FastAPI is running and NEXT_PUBLIC_API_URL is correct.",
    };
  } finally {
    clearTimeout(timeoutId);
  }
}

function extractErrorDetail(body: unknown, fallbackStatus: number): string {
  if (typeof body === "object" && body !== null && "detail" in body) {
    const detail = (body as { detail?: unknown }).detail;
    if (typeof detail === "string" && detail.trim().length > 0) {
      return detail;
    }
    if (Array.isArray(detail) && detail.length > 0) {
      const messages = detail
        .map((item) => {
          if (typeof item === "object" && item !== null && "msg" in item) {
            return String((item as { msg: unknown }).msg);
          }
          return null;
        })
        .filter((msg): msg is string => Boolean(msg));
      if (messages.length > 0) {
        return messages.join("; ");
      }
    }
  }
  return `Request failed with HTTP ${fallbackStatus}.`;
}

function buildAuthHeaders(token?: string | null, extra?: Record<string, string>): HeadersInit {
  const headers: Record<string, string> = { ...(extra ?? {}) };
  if (token && token.trim().length > 0) {
    headers.Authorization = `Bearer ${token.trim()}`;
  }
  return headers;
}

function mergeAbortSignals(external?: AbortSignal): {
  signal: AbortSignal;
  cleanup: () => void;
} {
  const controller = new AbortController();
  const timeoutId = setTimeout(() => controller.abort(), API_REQUEST_TIMEOUT_MS);

  const onExternalAbort = () => controller.abort();
  if (external) {
    if (external.aborted) {
      controller.abort();
    } else {
      external.addEventListener("abort", onExternalAbort, { once: true });
    }
  }

  return {
    signal: controller.signal,
    cleanup: () => {
      clearTimeout(timeoutId);
      external?.removeEventListener("abort", onExternalAbort);
    },
  };
}

async function apiRequestJson<T>(
  path: string,
  init: RequestInit,
  options?: ApiRequestOptions,
): Promise<T> {
  const url = `${getApiBaseUrl()}${path}`;
  const { signal, cleanup } = mergeAbortSignals(options?.signal);

  try {
    const response = await fetch(url, {
      ...init,
      cache: "no-store",
      signal,
    });

    let body: unknown = null;
    try {
      body = await response.json();
    } catch {
      body = null;
    }

    if (!response.ok) {
      if (response.status === 401) {
        options?.onUnauthorized?.();
      }
      throw new ApiRequestError(extractErrorDetail(body, response.status), {
        status: response.status,
      });
    }

    return body as T;
  } catch (error) {
    if (error instanceof ApiRequestError) {
      throw error;
    }
    const isAbort = error instanceof Error && error.name === "AbortError";
    if (isAbort && options?.signal?.aborted) {
      throw error;
    }
    throw new ApiRequestError(
      isAbort
        ? "Request timed out while contacting the API."
        : "Unable to connect to the backend API. Ensure FastAPI is running.",
      { status: 0, isNetworkError: true },
    );
  } finally {
    cleanup();
  }
}

export async function uploadResume(
  file: File,
  options?: ApiRequestOptions,
): Promise<ResumeUploadResponse> {
  const formData = new FormData();
  formData.append("file", file);

  return apiRequestJson<ResumeUploadResponse>(
    "/api/resumes/upload",
    {
      method: "POST",
      headers: buildAuthHeaders(options?.token),
      body: formData,
    },
    options,
  );
}

export async function getResumeDetail(
  resumeId: number,
  options?: ApiRequestOptions,
): Promise<ResumeDetailResponse> {
  return apiRequestJson<ResumeDetailResponse>(
    `/api/resumes/${resumeId}`,
    {
      method: "GET",
      headers: buildAuthHeaders(options?.token),
    },
    options,
  );
}

function parseFilenameFromDisposition(headerValue: string | null, fallback: string): string {
  if (!headerValue) {
    return fallback;
  }
  const match = /filename="([^"]+)"/i.exec(headerValue);
  const candidate = match?.[1]?.trim();
  return candidate && candidate.length > 0 ? candidate : fallback;
}

export async function downloadResumeFile(
  resumeId: number,
  fallbackFilename: string,
  options?: ApiRequestOptions,
): Promise<{ blob: Blob; filename: string }> {
  const url = `${getApiBaseUrl()}/api/resumes/${resumeId}/file`;
  const { signal, cleanup } = mergeAbortSignals(options?.signal);

  try {
    const response = await fetch(url, {
      method: "GET",
      headers: buildAuthHeaders(options?.token),
      cache: "no-store",
      signal,
    });

    if (!response.ok) {
      let body: unknown = null;
      try {
        body = await response.json();
      } catch {
        body = null;
      }
      if (response.status === 401) {
        options?.onUnauthorized?.();
      }
      throw new ApiRequestError(extractErrorDetail(body, response.status), {
        status: response.status,
      });
    }

    const blob = await response.blob();
    const filename = parseFilenameFromDisposition(
      response.headers.get("content-disposition"),
      fallbackFilename,
    );
    return { blob, filename };
  } catch (error) {
    if (error instanceof ApiRequestError) {
      throw error;
    }
    throw new ApiRequestError("Unable to download the resume file.", {
      status: 0,
      isNetworkError: true,
    });
  } finally {
    cleanup();
  }
}

export function triggerBlobDownload(blob: Blob, filename: string): void {
  const objectUrl = URL.createObjectURL(blob);
  const anchor = document.createElement("a");
  anchor.href = objectUrl;
  anchor.download = filename;
  document.body.appendChild(anchor);
  anchor.click();
  anchor.remove();
  setTimeout(() => URL.revokeObjectURL(objectUrl), 1000);
}

export async function getCandidateProfile(
  options?: ApiRequestOptions,
): Promise<CandidateProfileResponse | null> {
  try {
    return await apiRequestJson<CandidateProfileResponse>(
      "/api/profile",
      {
        method: "GET",
        headers: buildAuthHeaders(options?.token),
      },
      options,
    );
  } catch (error) {
    if (error instanceof ApiRequestError && error.status === 404) {
      return null;
    }
    throw error;
  }
}

export async function saveCandidateProfile(
  payload: CandidateProfileUpdate,
  options?: ApiRequestOptions,
): Promise<CandidateProfileResponse> {
  return apiRequestJson<CandidateProfileResponse>(
    "/api/profile",
    {
      method: "PUT",
      headers: buildAuthHeaders(options?.token, { "Content-Type": "application/json" }),
      body: JSON.stringify(payload),
    },
    options,
  );
}

export async function fetchJobs(
  params: JobSearchParams = {},
  options?: ApiRequestOptions,
): Promise<JobListResponse> {
  const search = new URLSearchParams();
  if (params.q?.trim()) search.set("q", params.q.trim());
  if (params.role?.trim()) search.set("role", params.role.trim());
  if (params.company?.trim()) search.set("company", params.company.trim());
  if (params.location?.trim()) search.set("location", params.location.trim());
  if (params.work_mode) search.set("work_mode", params.work_mode);
  if (params.experience_level) search.set("experience_level", params.experience_level);
  if (params.skills) {
    for (const skill of params.skills) {
      if (skill.trim()) search.append("skill", skill.trim());
    }
  }
  if (params.saved_only) search.set("saved_only", "true");
  if (params.sort_by) search.set("sort_by", params.sort_by);
  if (params.page) search.set("page", String(params.page));
  if (params.page_size) search.set("page_size", String(params.page_size));

  const query = search.toString();
  const path = query ? `/api/jobs?${query}` : "/api/jobs";
  return apiRequestJson<JobListResponse>(
    path,
    {
      method: "GET",
      headers: buildAuthHeaders(options?.token),
    },
    options,
  );
}

export async function fetchSavedJobs(
  params: { sort_by?: JobSortOption; page?: number; page_size?: number } = {},
  options?: ApiRequestOptions,
): Promise<JobListResponse> {
  const search = new URLSearchParams();
  if (params.sort_by) search.set("sort_by", params.sort_by);
  if (params.page) search.set("page", String(params.page));
  if (params.page_size) search.set("page_size", String(params.page_size));

  const query = search.toString();
  const path = query ? `/api/jobs/saved?${query}` : "/api/jobs/saved";
  return apiRequestJson<JobListResponse>(
    path,
    {
      method: "GET",
      headers: buildAuthHeaders(options?.token),
    },
    options,
  );
}

export async function fetchJobDetail(
  jobId: number,
  options?: ApiRequestOptions,
): Promise<JobDetailResponse> {
  return apiRequestJson<JobDetailResponse>(
    `/api/jobs/${jobId}`,
    {
      method: "GET",
      headers: buildAuthHeaders(options?.token),
    },
    options,
  );
}

export async function saveJob(
  jobId: number,
  options?: ApiRequestOptions,
): Promise<SaveJobResponse> {
  return apiRequestJson<SaveJobResponse>(
    `/api/jobs/${jobId}/save`,
    {
      method: "POST",
      headers: buildAuthHeaders(options?.token),
    },
    options,
  );
}

export async function unsaveJob(
  jobId: number,
  options?: ApiRequestOptions,
): Promise<SaveJobResponse> {
  return apiRequestJson<SaveJobResponse>(
    `/api/jobs/${jobId}/save`,
    {
      method: "DELETE",
      headers: buildAuthHeaders(options?.token),
    },
    options,
  );
}
