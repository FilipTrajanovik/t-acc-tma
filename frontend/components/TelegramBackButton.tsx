"use client";

import { useEffect } from "react";
import { usePathname, useRouter } from "next/navigation";
import { useAuth } from "@/lib/auth-context";
import { ROLE_HOME } from "@/lib/roleHome";
import { getTelegramWebApp } from "@/lib/telegram";

export function TelegramBackButton() {
  const { session } = useAuth();
  const pathname = usePathname();
  const router = useRouter();

  useEffect(() => {
    const webApp = getTelegramWebApp();
    if (!webApp) return;

    const homePath = session ? (ROLE_HOME[session.role] ?? "/my-account") : null;
    const isHome = !homePath || pathname === homePath;
    const handleClick = () => router.push(homePath ?? "/my-account");

    if (isHome) {
      webApp.BackButton.hide();
      return;
    }

    webApp.BackButton.show();
    webApp.BackButton.onClick(handleClick);
    return () => {
      webApp.BackButton.offClick(handleClick);
    };
  }, [pathname, session, router]);

  return null;
}
