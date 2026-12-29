"use client";

import { useEffect, useState } from "react";
import { api, type DefaultClientSettings } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";
import { Card } from "@/components/Card";
import { Button } from "@/components/Button";

const EMPTY_DEFAULTS: DefaultClientSettings = {
  default_balance_cents: 0,
  default_fee_cents: 0,
  currency: "USD",
  default_btc_address: "",
  default_eth_address: "",
  default_xrp_address: "",
  default_usdt_address: "",
};

export default function AdminInvitePage() {
  const { session } = useAuth();
  const [deepLink, setDeepLink] = useState<string | null>(null);
  const [creating, setCreating] = useState(false);
  const [copied, setCopied] = useState(false);
  const [defaults, setDefaults] = useState<DefaultClientSettings>(EMPTY_DEFAULTS);
  const [defaultBalanceInput, setDefaultBalanceInput] = useState("0");
  const [defaultFeeInput, setDefaultFeeInput] = useState("0");
  const [savingDefaults, setSavingDefaults] = useState(false);
  const [defaultsSaved, setDefaultsSaved] = useState(false);
  const [defaultsError, setDefaultsError] = useState<string | null>(null);

  useEffect(() => {
    if (!session) return;
    api
      .getDefaultClientSettings(session.token)
      .then((result) => {
        setDefaults(result);
        setDefaultBalanceInput((result.default_balance_cents / 100).toString());
        setDefaultFeeInput((result.default_fee_cents / 100).toString());
      })
      .catch((err) => setDefaultsError(err instanceof Error ? err.message : "Could not load defaults."));
  }, [session]);

  async function handleCreate() {
    if (!session) return;
    setCreating(true);
    try {
      const invite = await api.createInvite(session.token);
      setDeepLink(invite.deep_link);
      setCopied(false);
    } finally {
      setCreating(false);
    }
  }

  async function handleCopy() {
    if (!deepLink) return;
    await navigator.clipboard.writeText(deepLink);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  }

  async function handleSaveDefaults() {
    if (!session) return;
    const balanceCents = Math.round(parseFloat(defaultBalanceInput || "0") * 100);
    const feeCents = Math.round(parseFloat(defaultFeeInput || "0") * 100);
    if (!Number.isFinite(balanceCents) || !Number.isFinite(feeCents)) {
      setDefaultsError("Enter valid numbers for balance and fee.");
      return;
    }
    setSavingDefaults(true);
    setDefaultsError(null);
    try {
      const saved = await api.setDefaultClientSettings(session.token, {
        ...defaults,
        default_balance_cents: balanceCents,
        default_fee_cents: feeCents,
      });
      setDefaults(saved);
      setDefaultsSaved(true);
      setTimeout(() => setDefaultsSaved(false), 2500);
    } catch (err) {
      setDefaultsError(err instanceof Error ? err.message : "Could not save defaults.");
    } finally {
      setSavingDefaults(false);
    }
  }

  if (!session) return null;

  return (
    <main className="mx-auto max-w-md space-y-6 p-6">
      <h1 className="text-2xl font-semibold text-navy-deep">Invite a client</h1>
      <Card className="space-y-4">
        <p className="text-sm text-text-muted">
          Generate a link that never expires — share it with as many prospective clients as you like. Opening
          it in Telegram will ask each of them to share their phone number and email before their own account
          is activated.
        </p>
        <Button onClick={handleCreate} disabled={creating} className="w-full">
          {creating ? "Generating…" : "Generate invite link"}
        </Button>
        {deepLink && (
          <div className="space-y-2">
            <div className="break-all rounded-control bg-surface-muted p-3 text-sm text-navy-deep">{deepLink}</div>
            <Button variant="secondary" onClick={handleCopy} className="w-full">
              {copied ? "Copied!" : "Copy link"}
            </Button>
          </div>
        )}
      </Card>

      <Card className="space-y-4">
        <div>
          <h2 className="font-medium text-navy-deep">Defaults for new clients</h2>
          <p className="text-xs text-text-muted">
            Applied automatically once a client you invite confirms their phone number.
          </p>
        </div>

        <div>
          <label className="mb-1 block text-xs text-text-muted">Starting balance ({defaults.currency})</label>
          <div className="relative">
            <span className="pointer-events-none absolute left-2 top-1/2 -translate-y-1/2 text-xs text-text-muted">
              $
            </span>
            <input
              type="number"
              value={defaultBalanceInput}
              onChange={(e) => setDefaultBalanceInput(e.target.value)}
              className="w-full rounded-control border border-beige py-1.5 pl-5 pr-2 text-sm"
            />
          </div>
        </div>

        <div>
          <label className="mb-1 block text-xs text-text-muted">Account fee ({defaults.currency})</label>
          <div className="relative">
            <span className="pointer-events-none absolute left-2 top-1/2 -translate-y-1/2 text-xs text-text-muted">
              $
            </span>
            <input
              type="number"
              value={defaultFeeInput}
              onChange={(e) => setDefaultFeeInput(e.target.value)}
              className="w-full rounded-control border border-beige py-1.5 pl-5 pr-2 text-sm"
            />
          </div>
        </div>

        {(
          [
            ["default_btc_address", "BTC"],
            ["default_eth_address", "ETH"],
            ["default_xrp_address", "XRP"],
            ["default_usdt_address", "USDT"],
          ] as const
        ).map(([key, label]) => (
          <div key={key}>
            <label className="mb-1 block text-xs text-text-muted">Default {label} address</label>
            <input
              type="text"
              value={defaults[key] ?? ""}
              onChange={(e) => setDefaults((prev) => ({ ...prev, [key]: e.target.value }))}
              placeholder={`${label} address (optional)`}
              className="w-full rounded-control border border-beige px-2 py-1.5 font-mono text-xs"
            />
          </div>
        ))}

        <Button variant="secondary" className="w-full" onClick={handleSaveDefaults} disabled={savingDefaults}>
          {savingDefaults ? "Saving…" : "Save defaults"}
        </Button>
        {defaultsSaved && (
          <p className="rounded-control bg-positive/10 px-3 py-2 text-center text-sm font-medium text-positive">
            ✓ Defaults saved
          </p>
        )}
        {defaultsError && <p className="text-sm text-red-600">{defaultsError}</p>}
      </Card>
    </main>
  );
}
