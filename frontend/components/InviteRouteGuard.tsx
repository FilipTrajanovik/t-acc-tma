"use client";

import { useEffect, useRef } from "react";
import { usePathname, useRouter } from "next/navigation";
import { api } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";
import { getTelegramWebApp } from "@/lib/telegram";

const INVITE_PREFIX = "invite_";

/**
 * Catches an invite's start_param no matter which page Telegram happens to
 * resume the Mini App's webview on (it doesn't always reload fresh at "/").
 * The root page handles the common case itself; this is the fallback for
 * when it doesn't get a chance to.
 */
export function InviteRouteGuard() {
  const { session, loading } = useAuth();
  const router = useRouter();
  const pathname = usePathname();
  const handled = useRef(false);

  useEffect(() => {
    if (loading || !session || handled.current || pathname === "/") return;

    const startParam = getTelegramWebApp()?.initDataUnsafe.start_param;
    const inviteToken = startParam?.startsWith(INVITE_PREFIX) ? startParam.slice(INVITE_PREFIX.length) : null;
    if (!inviteToken || session.role !== "client") return;

    handled.current = true;
    api
      .getMyAccount(session.token)
      .then(() => {
        api.notifyInviteReopened(session.token, inviteToken).catch(() => {});
      })
      .catch(() => {
        router.replace(`/onboard/${inviteToken}`);
      });
  }, [loading, session, pathname, router]);

  return null;
}
