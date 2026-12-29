"use client";

import { useEffect, useRef, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import { api } from "@/lib/api";
import { getTelegramWebApp, requestPhoneNumber } from "@/lib/telegram";
import { Card } from "@/components/Card";
import { Button } from "@/components/Button";

type Step = "form" | "waiting-for-phone" | "error";

export default function OnboardPage() {
  const params = useParams<{ token: string }>();
  const router = useRouter();
  const [email, setEmail] = useState("");
  const [step, setStep] = useState<Step>("form");
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);
  const pollRef = useRef<ReturnType<typeof setInterval> | null>(null);

  useEffect(() => () => {
    if (pollRef.current) clearInterval(pollRef.current);
  }, []);

  function startPollingForPhoneConfirmation(telegramId: number) {
    pollRef.current = setInterval(async () => {
      const result = await api.getInviteStatus(params.token, telegramId).catch(() => null);
      if (result?.status === "used") {
        if (pollRef.current) clearInterval(pollRef.current);
        router.replace("/my-account");
      }
    }, 2000);
  }

  async function handleSubmit() {
    const user = getTelegramWebApp()?.initDataUnsafe.user;
    if (!user) {
      setError("Could not read your Telegram profile. Please reopen this link from Telegram.");
      return;
    }
    if (!email.includes("@")) {
      setError("Enter a valid email address.");
      return;
    }

    setSubmitting(true);
    setError(null);
    try {
      const displayName = [user.first_name, user.last_name].filter(Boolean).join(" ");
      await api.claimInvite(params.token, user.id, displayName, email);

      // Telegram only delivers the phone number to the bot, as a contact
      // message, once the user taps "Share" in this native prompt — never
      // directly to this page. Our backend activates the account only after
      // that bot webhook confirms it, so we poll until it does.
      await requestPhoneNumber();
      setStep("waiting-for-phone");
      startPollingForPhoneConfirmation(user.id);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not start onboarding.");
      setStep("error");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <main className="mx-auto max-w-md space-y-6 p-6">
      <h1 className="text-2xl font-semibold text-navy-deep">Set up your account</h1>

      {step !== "waiting-for-phone" && (
        <Card className="space-y-4">
          <div>
            <label className="mb-1 block text-sm text-text-muted">Your email address</label>
            <input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="w-full rounded-control border border-beige px-3 py-2"
              placeholder="you@example.com"
            />
          </div>

          <Button onClick={handleSubmit} disabled={submitting} className="w-full">
            {submitting ? "Starting…" : "Continue and share phone number"}
          </Button>

          {error && <p className="text-sm text-red-600">{error}</p>}
        </Card>
      )}

      {step === "waiting-for-phone" && (
        <Card className="space-y-3">
          <p className="text-sm text-navy-deep">
            Almost done — tap <strong>Share</strong> on the Telegram prompt to confirm your phone number.
          </p>
          <p className="text-sm text-text-muted">
            Your account activates automatically as soon as we receive it. You cannot use the app until you do this.
          </p>
        </Card>
      )}
    </main>
  );
}
