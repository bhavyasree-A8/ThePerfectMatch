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
      return { label: "Checking...", classes: "bg-zinc-100 text-zinc-700 border-zinc-200" };
    }
    if (result?.kind === "healthy" || result?.kind === "degraded") {
      return { label: "Connected", classes: "bg-emerald-50 text-emerald-700 border-emerald-200" };
    }
    return { label: "Unavailable", classes: "bg-rose-50 text-rose-700 border-rose-200" };
  })();

  const databaseBadge = (() => {
    if (isLoading) {
      return { label: "Checking...", classes: "bg-zinc-100 text-zinc-700 border-zinc-200" };
    }
    if (result?.kind === "healthy") {
      return { label: "Connected", classes: "bg-emerald-50 text-emerald-700 border-emerald-200" };
    }
    if (result?.kind === "degraded") {
      return { label: "Error (503)", classes: "bg-amber-50 text-amber-800 border-amber-200" };
    }
    return { label: "Unknown", classes: "bg-zinc-100 text-zinc-600 border-zinc-200" };
  })();

  return (
    <section
      aria-label="System connectivity status"
      className="w-full rounded-2xl border border-zinc-200 bg-white p-6 shadow-sm"
    >
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-zinc-100 pb-4">
        <div>
          <h2 className="text-base font-semibold text-zinc-900">System Status</h2>
          <p className="text-xs text-zinc-500">
            Endpoint: <code className="font-mono">{getApiBaseUrl()}/api/health</code>
          </p>
        </div>
        <button
          type="button"
          onClick={() => void runHealthCheck()}
          disabled={isLoading}
          className="rounded-lg border border-zinc-300 bg-white px-3 py-1.5 text-sm font-medium text-zinc-700 transition hover:bg-zinc-50 disabled:cursor-not-allowed disabled:opacity-50"
        >
          {isLoading ? "Checking..." : "Refresh Check"}
        </button>
      </div>

      <dl className="mt-4 grid gap-3 sm:grid-cols-2">
        <div className="flex items-center justify-between rounded-xl border border-zinc-100 bg-zinc-50/70 px-4 py-3">
          <dt className="text-sm font-medium text-zinc-700">Backend API</dt>
          <dd
            data-testid="backend-status"
            className={`rounded-full border px-2.5 py-0.5 text-xs font-semibold ${backendBadge.classes}`}
          >
            {backendBadge.label}
          </dd>
        </div>

        <div className="flex items-center justify-between rounded-xl border border-zinc-100 bg-zinc-50/70 px-4 py-3">
          <dt className="text-sm font-medium text-zinc-700">Database</dt>
          <dd
            data-testid="database-status"
            className={`rounded-full border px-2.5 py-0.5 text-xs font-semibold ${databaseBadge.classes}`}
          >
            {databaseBadge.label}
          </dd>
        </div>
      </dl>

      <div className="mt-4 text-sm" role="status" aria-live="polite">
        {isLoading && (
          <p className="text-zinc-600">Checking backend API and database connectivity...</p>
        )}

        {result?.kind === "healthy" && (
          <p className="text-emerald-700">
            All services operational (environment:{" "}
            <span className="font-medium">{result.payload.environment}</span>).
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
