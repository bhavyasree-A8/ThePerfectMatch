import { SystemStatusCard } from "@/components/SystemStatusCard";

export default function HomePage() {
  return (
    <main className="flex flex-1 items-center justify-center px-6 py-16">
      <div className="w-full max-w-2xl space-y-8">
        <header className="space-y-4">
          <div className="inline-flex items-center gap-2 rounded-full border border-zinc-200 bg-white px-3 py-1 text-xs font-semibold tracking-wide text-zinc-700 shadow-xs">
            <span className="h-2 w-2 rounded-full bg-indigo-600" aria-hidden="true" />
            ThePerfectMatch
          </div>

          <h1 className="text-3xl font-bold tracking-tight text-zinc-950 sm:text-4xl">
            Find the job that&apos;s the perfect match for you.
          </h1>

          <p className="text-base leading-relaxed text-zinc-600">
            ThePerfectMatch is your AI-powered job discovery and application assistant—helping you
            structure your candidate profile, evaluate roles with transparent match scoring, identify
            skill gaps, and prepare tailored applications you always control.
          </p>
        </header>

        <SystemStatusCard />

        <footer className="text-xs text-zinc-500">
          Milestone 1 Foundation &middot; Frontend connected to FastAPI health check
        </footer>
      </div>
    </main>
  );
}
