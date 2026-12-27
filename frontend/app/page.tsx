"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import { useAuth } from "@/lib/auth-context";

const ROLE_HOME: Record<string, string> = {
  client: "/my-account",
  admin: "/admin/clients",
  superadmin: "/admin/clients",
  owner: "/owner",
};

export default function HomePage() {
  const { session, loading, error } = useAuth();
  const router = useRouter();

  useEffect(() => {
    if (loading || !session) return;
    router.replace(ROLE_HOME[session.role] ?? "/my-account");
  }, [loading, session, router]);

  if (!loading && error) {
    return (
      <div className="flex min-h-screen flex-col items-center justify-center gap-2 px-6 text-center">
        <p className="text-text-muted">Sign-in failed</p>
        <p className="text-sm text-red-500">{error}</p>
      </div>
    );
  }

  if (!loading && !session) {
    return (
      <div className="flex min-h-screen items-center justify-center px-6 text-center text-text-muted">
        Open this app from inside Telegram to sign in.
      </div>
    );
  }

  return <div className="flex min-h-screen items-center justify-center text-text-muted">Signing you in&hellip;</div>;
}
