"use client";

import { useState } from "react";
import { useParams, useRouter } from "next/navigation";
import { api } from "@/lib/api";
import { getTelegramWebApp, requestPhoneNumber } from "@/lib/telegram";
import { Card } from "@/components/Card";
import { Button } from "@/components/Button";

export default function OnboardPage() {
  const params = useParams<{ token: string }>();
  const router = useRouter();
  const [email, setEmail] = useState("");
  const [phoneShared, setPhoneShared] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  async function handleSharePhone() {
    const shared = await requestPhoneNumber();
    setPhoneShared(shared);
  }

  async function handleSubmit() {
    const user = getTelegramWebApp()?.initDataUnsafe.user;
    if (!user) {
      setError("Could not read your Telegram profile. Please reopen this link from Telegram.");
      return;
    }
    if (!phoneShared) {
      setError("Please share your phone number first.");
      return;
    }
    if (!email.includes("@")) {
      setError("Enter a valid email address.");
      return;
    }

    setSubmitting(true);
    setError(null);
    try {
      await api.completeOnboarding({
        invite_token: params.token,
        telegram_id: user.id,
        display_name: [user.first_name, user.last_name].filter(Boolean).join(" "),
        phone: "shared-via-telegram",
        email,
      });
      router.replace("/my-account");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not complete onboarding.");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <main className="mx-auto max-w-md space-y-6 p-6">
      <h1 className="text-2xl font-semibold text-navy-deep">Set up your account</h1>
      <Card className="space-y-4">
        <div>
          <p className="mb-2 text-sm text-text-muted">1. Share your phone number</p>
          <Button variant={phoneShared ? "secondary" : "primary"} onClick={handleSharePhone} className="w-full">
            {phoneShared ? "Phone number shared ✓" : "Share phone number"}
          </Button>
        </div>

        <div>
          <label className="mb-1 block text-sm text-text-muted">2. Your email address</label>
          <input
            type="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            className="w-full rounded-control border border-gray-300 px-3 py-2"
            placeholder="you@example.com"
          />
        </div>

        <p className="text-xs text-text-muted">
          3. Make sure notifications are enabled for this bot so your admin can reach you.
        </p>

        <Button onClick={handleSubmit} disabled={submitting} className="w-full">
          {submitting ? "Activating…" : "Activate my account"}
        </Button>

        {error && <p className="text-sm text-red-600">{error}</p>}
      </Card>
    </main>
  );
}
