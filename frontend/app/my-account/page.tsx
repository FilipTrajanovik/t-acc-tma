"use client";

import { useState } from "react";
import { api, type ClientSummary } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";
import { useLiveQuery } from "@/lib/useLiveQuery";
import { formatMoney } from "@/lib/money";
import { Card } from "@/components/Card";
import { StatCard } from "@/components/StatCard";
import { Badge } from "@/components/Badge";
import { NavBar } from "@/components/NavBar";
import { Logo } from "@/components/Logo";
import { GrowthProjection } from "@/components/GrowthProjection";

export default function MyAccountPage() {
  const { session } = useAuth();
  const [account, setAccount] = useState<ClientSummary | null>(null);
  const [error, setError] = useState<string | null>(null);

  useLiveQuery(() => {
    if (!session) return;
    api
      .getMyAccount(session.token)
      .then(setAccount)
      .catch((err) => setError(err instanceof Error ? err.message : "Failed to load account"));
  }, [session]);

  if (!session) return null;

  return (
    <main className="mx-auto max-w-md space-y-6 p-6 pt-20">
      <header className="flex flex-col items-center gap-3 text-center">
        <Logo size={40} />
        <span className="inline-block rounded-full bg-gray-200 px-4 py-1.5 text-sm font-medium text-black">
          {session.displayName}
        </span>
        <p className="text-sm text-text-muted">Your investment account overview</p>
      </header>

      {error && (
        <Card className="border-red-200 bg-red-50 text-red-700">
          Your account isn&apos;t set up yet. Ask your admin to resend your invite link.
        </Card>
      )}

      {account && (
        <>
          <StatCard
            label="Account balance"
            value={formatMoney(account.balance_cents, account.currency)}
            tone="gold"
          />
          <Card className="flex items-center justify-between">
            <div>
              <p className="text-sm text-text-muted">Account fee</p>
              <p className="font-medium text-navy-deep">{formatMoney(account.fee_cents, account.currency)}</p>
            </div>
            <Badge tone={account.fee_paid ? "positive" : "warning"}>
              {account.fee_paid ? "Fee settled" : "Fee unpaid"}
            </Badge>
          </Card>

          <GrowthProjection startBalanceCents={account.balance_cents} currency={account.currency} />
        </>
      )}

      <NavBar />
    </main>
  );
}
