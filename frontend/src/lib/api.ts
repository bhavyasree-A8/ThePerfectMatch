export interface HealthPayload {
  status: "ok" | "degraded";
  api: "ok";
  database: "ok" | "error";
  environment: string;
}

export type HealthCheckResult =
  | {
      kind: "healthy";
      payload: HealthPayload;
    }
  | {
      kind: "degraded";
      payload: HealthPayload;
      httpStatus: number;
    }
  | {
      kind: "network_error";
      message: string;
      httpStatus?: number;
    };

const DEFAULT_API_BASE_URL = "http://localhost:8000";
const HEALTH_REQUEST_TIMEOUT_MS = 5000;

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
