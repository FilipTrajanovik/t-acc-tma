"use client";

import { createContext, useContext, useEffect, useState, type ReactNode } from "react";
import { api } from "./api";
import { getTelegramWebApp } from "./telegram";

interface Session {
  token: string;
  role: string;
  displayName: string;
}

interface AuthContextValue {
  session: Session | null;
  loading: boolean;
  error: string | null;
  updateDisplayName: (displayName: string) => void;
}

const AuthContext = createContext<AuthContextValue>({
  session: null,
  loading: true,
  error: null,
  updateDisplayName: () => {},
});

const SESSION_STORAGE_KEY = "myaccount.session";

export function AuthProvider({ children }: { children: ReactNode }) {
  const [session, setSession] = useState<Session | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const stored = sessionStorage.getItem(SESSION_STORAGE_KEY);
    if (stored) {
      setSession(JSON.parse(stored));
      setLoading(false);
      return;
    }

    const webApp = getTelegramWebApp();
    if (!webApp?.initData) {
      setLoading(false);
      return;
    }

    api
      .authenticateWithTelegram(webApp.initData)
      .then((result) => {
        const newSession: Session = { token: result.token, role: result.role, displayName: result.display_name };
        sessionStorage.setItem(SESSION_STORAGE_KEY, JSON.stringify(newSession));
        setSession(newSession);
      })
      .catch((err) => setError(err instanceof Error ? err.message : "Sign-in failed"))
      .finally(() => setLoading(false));
  }, []);

  function updateDisplayName(displayName: string) {
    setSession((prev) => {
      if (!prev) return prev;
      const next = { ...prev, displayName };
      sessionStorage.setItem(SESSION_STORAGE_KEY, JSON.stringify(next));
      return next;
    });
  }

  return (
    <AuthContext.Provider value={{ session, loading, error, updateDisplayName }}>{children}</AuthContext.Provider>
  );
}

export function useAuth() {
  return useContext(AuthContext);
}
