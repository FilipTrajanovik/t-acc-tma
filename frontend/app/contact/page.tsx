"use client";

import { useEffect, useState } from "react";
import { api } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";
import { Card } from "@/components/Card";
import { Button } from "@/components/Button";
import { NavBar } from "@/components/NavBar";

export default function ContactPage() {
  const { session } = useAuth();
  const [deepLink, setDeepLink] = useState<string | null>(null);

  useEffect(() => {
    if (!session) return;
    api.getAdminContact(session.token).then((result) => setDeepLink(result.deep_link));
  }, [session]);

  if (!session) return null;

  return (
    <main className="mx-auto max-w-md space-y-4 p-6 pt-20">
      <h1 className="text-2xl font-semibold text-navy-deep">Contact your admin</h1>
      <Card>
        <p className="mb-4 text-sm text-text-muted">
          Reach out to your account admin directly on Telegram for any questions.
        </p>
        <Button
          className="w-full"
          disabled={!deepLink}
          onClick={() => deepLink && window.open(deepLink, "_blank")}
        >
          Open chat
        </Button>
      </Card>
      <NavBar />
    </main>
  );
}
