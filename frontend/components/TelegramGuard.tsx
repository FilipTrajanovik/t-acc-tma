"use client";

import { useEffect, useState, type ReactNode } from "react";
import { botDeepLink, getTelegramWebApp, isRunningInsideTelegram } from "@/lib/telegram";

const BOT_USERNAME = process.env.NEXT_PUBLIC_BOT_USERNAME ?? "";

export function TelegramGuard({ children }: { children: ReactNode }) {
  const [checked, setChecked] = useState(false);

  useEffect(() => {
    getTelegramWebApp()?.ready();
    getTelegramWebApp()?.expand();

    if (!isRunningInsideTelegram()) {
      window.location.replace(botDeepLink(BOT_USERNAME, "home"));
      return;
    }
    setChecked(true);
  }, []);

  if (!checked) {
    return (
      <div className="flex min-h-screen items-center justify-center text-text-muted">
        Opening in Telegram&hellip;
      </div>
    );
  }

  return <>{children}</>;
}
