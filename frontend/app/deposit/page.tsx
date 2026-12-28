"use client";

import { useState } from "react";
import { api, type DepositAddress } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";
import { useLiveQuery } from "@/lib/useLiveQuery";
import { Card } from "@/components/Card";
import { Button } from "@/components/Button";
import { NavBar } from "@/components/NavBar";

export default function DepositPage() {
  const { session } = useAuth();
  const [addresses, setAddresses] = useState<DepositAddress[]>([]);
  const [copied, setCopied] = useState<string | null>(null);

  useLiveQuery(() => {
    if (!session) return;
    api.listMyDepositAddresses(session.token).then(setAddresses);
  }, [session]);

  async function copy(address: string) {
    await navigator.clipboard.writeText(address);
    setCopied(address);
    setTimeout(() => setCopied(null), 2000);
  }

  if (!session) return null;

  return (
    <main className="mx-auto max-w-md space-y-6 p-6 pt-20">
      <header>
        <h1 className="text-2xl font-semibold text-navy-deep">Deposit</h1>
        <p className="text-sm text-text-muted">
          Send crypto to your personal address below. Your admin will credit your balance once received.
        </p>
      </header>

      {addresses.length === 0 && (
        <Card className="text-sm text-text-muted">
          No deposit addresses yet. Contact your admin to set one up.
        </Card>
      )}

      {addresses.map((entry) => (
        <Card key={entry.currency} className="space-y-2">
          <p className="font-medium text-navy-deep">{entry.currency}</p>
          <p className="break-all rounded-control bg-beige px-3 py-2 font-mono text-xs text-navy-deep">
            {entry.address}
          </p>
          <Button variant="secondary" className="w-full" onClick={() => copy(entry.address)}>
            {copied === entry.address ? "Copied!" : "Copy address"}
          </Button>
        </Card>
      ))}

      <NavBar />
    </main>
  );
}
