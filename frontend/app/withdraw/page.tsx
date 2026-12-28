"use client";

import { useState } from "react";
import { api } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";
import { useLiveQuery } from "@/lib/useLiveQuery";
import { Card } from "@/components/Card";
import { Button } from "@/components/Button";
import { NavBar } from "@/components/NavBar";

export default function WithdrawPage() {
  const { session } = useAuth();
  const [amount, setAmount] = useState("");
  const [message, setMessage] = useState<{ text: string; ok: boolean } | null>(null);
  const [submitting, setSubmitting] = useState(false);
  const [feePaid, setFeePaid] = useState(true);

  useLiveQuery(() => {
    if (!session) return;
    api.getMyAccount(session.token).then((account) => setFeePaid(account.fee_paid));
  }, [session]);

  async function handleSubmit() {
    if (!session) return;
    const amountCents = Math.round(parseFloat(amount) * 100);
    if (!Number.isFinite(amountCents) || amountCents <= 0) {
      setMessage({ text: "Enter a valid amount.", ok: false });
      return;
    }

    setSubmitting(true);
    try {
      const result = await api.requestWithdrawal(session.token, amountCents);
      if (result.allowed) {
        setMessage({ text: "Withdrawal request submitted. Your admin will review it.", ok: true });
        setAmount("");
      } else {
        setMessage({ text: result.message ?? "Withdrawal cannot happen.", ok: false });
      }
    } catch (err) {
      setMessage({ text: err instanceof Error ? err.message : "Request failed.", ok: false });
    } finally {
      setSubmitting(false);
    }
  }

  if (!session) return null;

  return (
    <main className="mx-auto max-w-md space-y-6 p-6 pt-20">
      <h1 className="text-2xl font-semibold text-navy-deep">Request a withdrawal</h1>

      {!feePaid && (
        <p className="rounded-control bg-red-50 p-3 text-sm text-red-600">
          Withdrawal cannot happen until your account fee is settled. Please contact your admin.
        </p>
      )}

      <Card className="space-y-4">
        <div>
          <label className="mb-1 block text-sm text-text-muted">Amount (USD)</label>
          <div className="relative">
            <span className="pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-text-muted">$</span>
            <input
              type="number"
              min="0"
              step="0.01"
              value={amount}
              onChange={(event) => setAmount(event.target.value)}
              className="w-full rounded-control border border-beige py-2 pl-7 pr-3 focus:border-navy focus:outline-none"
              placeholder="0.00"
            />
          </div>
        </div>
        <Button onClick={handleSubmit} disabled={submitting || !feePaid} className="w-full">
          {submitting ? "Submitting…" : "Request withdrawal"}
        </Button>
        {message && (
          <p className={`text-sm ${message.ok ? "text-positive" : "text-red-600"}`}>{message.text}</p>
        )}
      </Card>

      <NavBar />
    </main>
  );
}
