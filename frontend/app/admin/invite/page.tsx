"use client";

import { useState } from "react";
import { api } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";
import { Card } from "@/components/Card";
import { Button } from "@/components/Button";

export default function AdminInvitePage() {
  const { session } = useAuth();
  const [deepLink, setDeepLink] = useState<string | null>(null);
  const [creating, setCreating] = useState(false);
  const [copied, setCopied] = useState(false);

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

  if (!session) return null;

  return (
    <main className="mx-auto max-w-md space-y-6 p-6">
      <h1 className="text-2xl font-semibold text-navy-deep">Invite a client</h1>
      <Card className="space-y-4">
        <p className="text-sm text-text-muted">
          Generate a one-time link. Opening it in Telegram will ask the client to share their phone number, email,
          and allow notifications before their account is activated.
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
    </main>
  );
}
