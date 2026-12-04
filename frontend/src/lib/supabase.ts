import { createClient, type SupabaseClient } from "@supabase/supabase-js";

let cachedClient: SupabaseClient | null | undefined;

function readPublicSupabaseConfig(): { url: string; anonKey: string } | null {
  const url = process.env.NEXT_PUBLIC_SUPABASE_URL?.trim() ?? "";
  const anonKey = process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY?.trim() ?? "";
  if (!url || !anonKey) {
    return null;
  }
  if (!url.startsWith("https://") && !url.startsWith("http://")) {
    return null;
  }
  return { url: url.replace(/\/+$/, ""), anonKey };
}

/**
 * Returns true only when both public Supabase client env vars are configured.
 * Local development with AUTH_MODE=local_dev works without these variables.
 */
export function isSupabaseConfigured(): boolean {
  return readPublicSupabaseConfig() !== null;
}

/**
 * Lazily returns a singleton browser Supabase client, or null when unconfigured.
 */
export function getSupabaseClient(): SupabaseClient | null {
  if (typeof window === "undefined") {
    return null;
  }
  if (cachedClient !== undefined) {
    return cachedClient;
  }
  const config = readPublicSupabaseConfig();
  if (!config) {
    cachedClient = null;
    return null;
  }
  cachedClient = createClient(config.url, config.anonKey, {
    auth: {
      persistSession: true,
      autoRefreshToken: true,
      detectSessionInUrl: true,
    },
  });
  return cachedClient;
}
