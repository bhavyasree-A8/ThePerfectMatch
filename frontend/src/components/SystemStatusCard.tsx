"use client";

import { useCallback, useEffect, useState } from "react";
import { fetchBackendHealth, getApiBaseUrl, type HealthCheckResult } from "@/lib/api";

type StatusViewState =
  | { state: "loading" }
  | { state: "ready"; result: HealthCheckResult };

export function SystemStatusCard() {
  const [view, setView] = useState<StatusViewState>({ state: "loading" });

  const runHealthCheck = useCallback(async () => {
    setView({ state: "loading" });
    const result = await fetchBackendHealth();
    setView({ state: "ready", result });
  }, []);

  useEffect(() => {
    const timer = setTimeout(() => {
      void runHealthCheck();
    }, 0);
    return () => clearTimeout(timer);
  }, [runHealthCheck]);

  const isLoading = view.state === "loading";
  const result = view.state === "ready" ? view.result : null;

  const backendBadge = (() => {
    if (isLoading) {
      return {
        label: "Checking...",
        classes: "bg-[#F2F1FA] text-[#4B4869] border-[#E6E4F2]",
      };
    }
    if (result?.kind === "healthy" || result?.kind === "degraded") {
      return {
        label: "Connected",
        classes: "bg-emerald-50 text-emerald-700 border-emerald-200",
      };
    }
    return {
      label: "Unavailable",
      classes: "bg-rose-50 text-rose-700 border-rose-200",
    };
  })();

  const databaseBadge = (() => {
    if (isLoading) {
      return {
        label: "Checking...",
        classes: "bg-[#F2F1FA] text-[#4B4869] border-[#E6E4F2]",
      };
    }
    if (result?.kind === "healthy") {
      return {
        label: "Connected",
        classes: "bg-emerald-50 text-emerald-700 border-emerald-200",
      };
    }
    if (result?.kind === "degraded") {
      return {
        label: "Error (503)",
        classes: "bg-amber-50 text-amber-800 border-amber-200",
      };
    }
    return {
      label: "Unknown",
      classes: "bg-[#F2F1FA] text-[#5E5A7B] border-[#E6E4F2]",
    };
  })();

  return (
    <section
      aria-label="System connectivity status"
      className="w-full rounded-2xl border border-[#E6E4F2] bg-white p-6 shadow-xs"
    >
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-[#F0EEF8] pb-4">
        <div>
          <h3 className="text-base font-semibold text-[#17152D]">Platform Connectivity</h3>
          <p className="mt-0.5 text-xs text-[#5E5A7B]">
            Endpoint: <code className="font-mono text-[#3A3759]">{getApiBaseUrl()}/api/health</code>
          </p>
        </div>
        <button
          type="button"
          onClick={() => void runHealthCheck()}
          disabled={isLoading}
          className="rounded-lg border border-[#D9D5EE] bg-white px-3.5 py-1.5 text-xs font-semibold text-[#17152D] transition hover:bg-[#F8F8FC] disabled:cursor-not-allowed disabled:opacity-50"
        >
          {isLoading ? "Checking..." : "Refresh Check"}
        </button>
      </div>

      <dl className="mt-4 grid gap-3 sm:grid-cols-2">
        <div className="flex items-center justify-between rounded-xl border border-[#EFEDF8] bg-[#F8F8FC] px-4 py-3">
          <dt className="text-sm font-medium text-[#3A3759]">FastAPI Backend</dt>
          <dd
            data-testid="backend-status"
            className={`rounded-md border px-2.5 py-0.5 text-xs font-semibold ${backendBadge.classes}`}
          >
            {backendBadge.label}
          </dd>
        </div>

        <div className="flex items-center justify-between rounded-xl border border-[#EFEDF8] bg-[#F8F8FC] px-4 py-3">
          <dt className="text-sm font-medium text-[#3A3759]">Database</dt>
          <dd
            data-testid="database-status"
            className={`rounded-md border px-2.5 py-0.5 text-xs font-semibold ${databaseBadge.classes}`}
          >
            {databaseBadge.label}
          </dd>
        </div>
      </dl>

      <div className="mt-4 text-sm" role="status" aria-live="polite">
        {isLoading && (
          <p className="text-[#5E5A7B]">Checking backend API and database connectivity...</p>
        )}

        {result?.kind === "healthy" && (
          <p className="font-medium text-emerald-700">
            All services operational (environment:{" "}
            <span className="font-semibold">{result.payload.environment}</span>).
          </p>
        )}

        {result?.kind === "degraded" && (
          <p className="text-amber-800">
            Backend API responded (HTTP {result.httpStatus}), but the database health check failed.
          </p>
        )}

        {result?.kind === "network_error" && (
          <p className="text-rose-700">{result.message}</p>
        )}
      </div>
    </section>
  );
}
