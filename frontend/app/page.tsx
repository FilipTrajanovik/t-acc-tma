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
  const { session, loading } = useAuth();
  const router = useRouter();

  useEffect(() => {
    if (loading || !session) return;
    router.replace(ROLE_HOME[session.role] ?? "/my-account");
  }, [loading, session, router]);

  return <div className="flex min-h-screen items-center justify-center text-text-muted">Signing you in&hellip;</div>;
}
