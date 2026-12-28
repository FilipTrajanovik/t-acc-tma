"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import { api } from "@/lib/api";
import { Logo } from "@/components/Logo";
import { useAuth } from "@/lib/auth-context";
import { ROLE_HOME } from "@/lib/roleHome";
import { getTelegramWebApp } from "@/lib/telegram";

const INVITE_PREFIX = "invite_";

export default function HomePage() {
  const { session, loading, error } = useAuth();
  const router = useRouter();

  useEffect(() => {
    if (loading || !session) return;

    const homeRoute = ROLE_HOME[session.role] ?? "/my-account";
    const startParam = getTelegramWebApp()?.initDataUnsafe.start_param;
    const inviteToken = startParam?.startsWith(INVITE_PREFIX) ? startParam.slice(INVITE_PREFIX.length) : null;

    // A client who already has an account was invited before, or tapped the
    // link again after onboarding — send them straight to their dashboard
    // instead of back through the one-time invite flow.
    if (inviteToken && session.role === "client") {
      api
        .getMyAccount(session.token)
        .then(() => {
          api.notifyInviteReopened(session.token, inviteToken).catch(() => {});
          router.replace(homeRoute);
        })
        .catch(() => router.replace(`/onboard/${inviteToken}`));
      return;
    }

    router.replace(homeRoute);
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

  return (
    <div className="flex min-h-screen flex-col items-center justify-center gap-4 px-6 text-center">
      <Logo size={88} />
      <p className="text-xl font-semibold text-navy-deep">Welcome to your T Account</p>
    </div>
  );
}
