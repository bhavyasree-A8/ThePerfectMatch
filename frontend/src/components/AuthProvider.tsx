"use client";

import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
  type ReactNode,
} from "react";
import type { Session, User } from "@supabase/supabase-js";
import { getSupabaseClient, isSupabaseConfigured } from "@/lib/supabase";

export type AuthMode = "local_dev" | "supabase";

export interface AuthUserSummary {
  id: string;
  email: string | null;
  displayName: string;
  isLocalDev: boolean;
}

export interface AuthActionResult {
  ok: boolean;
  error?: string;
  needsEmailConfirmation?: boolean;
}

interface AuthContextValue {
  authMode: AuthMode;
  authReady: boolean;
  isAuthenticated: boolean;
  user: AuthUserSummary | null;
  accessToken: string | null;
  authNotice: string | null;
  clearAuthNotice: () => void;
  handleUnauthorized: () => void;
  signInWithPassword: (email: string, password: string) => Promise<AuthActionResult>;
  signUpWithPassword: (email: string, password: string) => Promise<AuthActionResult>;
  signOut: () => Promise<void>;
}

const LOCAL_DEV_USER: AuthUserSummary = {
  id: "local-dev-user",
  email: null,
  displayName: "Local Dev Workspace",
  isLocalDev: true,
};

const AuthContext = createContext<AuthContextValue | null>(null);

function mapSupabaseUser(user: User): AuthUserSummary {
  return {
    id: user.id,
    email: user.email ?? null,
    displayName: user.email ?? "Authenticated User",
    isLocalDev: false,
  };
}

export function AuthProvider({ children }: { children: ReactNode }) {
  const supabaseConfigured = useMemo(() => isSupabaseConfigured(), []);
  const authMode: AuthMode = supabaseConfigured ? "supabase" : "local_dev";

  const [authReady, setAuthReady] = useState<boolean>(!supabaseConfigured);
  const [session, setSession] = useState<Session | null>(null);
  const [authNotice, setAuthNotice] = useState<string | null>(null);

  useEffect(() => {
    if (!supabaseConfigured) {
      return;
    }
    const client = getSupabaseClient();
    if (!client) {
      return;
    }

    let active = true;
    void client.auth.getSession().then(({ data, error }) => {
      if (!active) {
        return;
      }
      if (error) {
        setAuthNotice(error.message);
        setSession(null);
      } else {
        setSession(data.session ?? null);
      }
      setAuthReady(true);
    });

    const {
      data: { subscription },
    } = client.auth.onAuthStateChange((_event, nextSession) => {
      if (!active) {
        return;
      }
      setSession(nextSession ?? null);
      if (nextSession) {
        setAuthNotice(null);
      }
      setAuthReady(true);
    });

    return () => {
      active = false;
      subscription.unsubscribe();
    };
  }, [supabaseConfigured]);

  const clearAuthNotice = useCallback(() => {
    setAuthNotice(null);
  }, []);

  const handleUnauthorized = useCallback(() => {
    if (authMode === "local_dev") {
      setAuthNotice(
        "Backend rejected the request (401). The backend appears to run in AUTH_MODE=supabase while NEXT_PUBLIC_SUPABASE_URL and NEXT_PUBLIC_SUPABASE_ANON_KEY are not configured on the frontend.",
      );
      return;
    }
    const client = getSupabaseClient();
    setSession(null);
    setAuthNotice("Your session has expired or is invalid. Please sign in again.");
    if (client) {
      void client.auth.signOut();
    }
  }, [authMode]);

  const signInWithPassword = useCallback(
    async (email: string, password: string): Promise<AuthActionResult> => {
      if (authMode !== "supabase") {
        return {
          ok: false,
          error:
            "Supabase Auth is not configured in local_dev mode. Configure NEXT_PUBLIC_SUPABASE_URL and NEXT_PUBLIC_SUPABASE_ANON_KEY to use Supabase login.",
        };
      }
      const client = getSupabaseClient();
      if (!client) {
        return { ok: false, error: "Supabase client could not be initialized." };
      }

      const { data, error } = await client.auth.signInWithPassword({
        email: email.trim(),
        password,
      });
      if (error) {
        return { ok: false, error: error.message };
      }
      setSession(data.session ?? null);
      setAuthNotice(null);
      return { ok: true };
    },
    [authMode],
  );

  const signUpWithPassword = useCallback(
    async (email: string, password: string): Promise<AuthActionResult> => {
      if (authMode !== "supabase") {
        return {
          ok: false,
          error:
            "Supabase Auth is not configured in local_dev mode. Configure NEXT_PUBLIC_SUPABASE_URL and NEXT_PUBLIC_SUPABASE_ANON_KEY to register accounts.",
        };
      }
      const client = getSupabaseClient();
      if (!client) {
        return { ok: false, error: "Supabase client could not be initialized." };
      }

      const { data, error } = await client.auth.signUp({
        email: email.trim(),
        password,
      });
      if (error) {
        return { ok: false, error: error.message };
      }
      setSession(data.session ?? null);
      setAuthNotice(null);
      return {
        ok: true,
        needsEmailConfirmation: data.session === null,
      };
    },
    [authMode],
  );

  const signOut = useCallback(async () => {
    if (authMode !== "supabase") {
      return;
    }
    const client = getSupabaseClient();
    setSession(null);
    setAuthNotice(null);
    if (client) {
      await client.auth.signOut();
    }
  }, [authMode]);

  const value = useMemo<AuthContextValue>(() => {
    if (authMode === "local_dev") {
      return {
        authMode,
        authReady: true,
        isAuthenticated: true,
        user: LOCAL_DEV_USER,
        accessToken: null,
        authNotice,
        clearAuthNotice,
        handleUnauthorized,
        signInWithPassword,
        signUpWithPassword,
        signOut,
      };
    }

    const activeUser = session?.user ? mapSupabaseUser(session.user) : null;
    return {
      authMode,
      authReady,
      isAuthenticated: Boolean(session?.access_token && activeUser),
      user: activeUser,
      accessToken: session?.access_token ?? null,
      authNotice,
      clearAuthNotice,
      handleUnauthorized,
      signInWithPassword,
      signUpWithPassword,
      signOut,
    };
  }, [
    authMode,
    authNotice,
    authReady,
    clearAuthNotice,
    handleUnauthorized,
    session,
    signInWithPassword,
    signOut,
    signUpWithPassword,
  ]);

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth(): AuthContextValue {
  const ctx = useContext(AuthContext);
  if (!ctx) {
    throw new Error("useAuth must be used inside an AuthProvider.");
  }
  return ctx;
}
