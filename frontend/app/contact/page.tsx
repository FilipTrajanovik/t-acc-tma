"use client";

import { useEffect, useState } from "react";
import { api } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";
import { Card } from "@/components/Card";
import { Button } from "@/components/Button";
import { NavBar } from "@/components/NavBar";
import { openTelegramLink } from "@/lib/telegram";

export default function ContactPage() {
  const { session } = useAuth();
  const [deepLink, setDeepLink] = useState<string | null>(null);
  const [message, setMessage] = useState<string | null>(null);
  const [text, setText] = useState("");
  const [sendStatus, setSendStatus] = useState<"idle" | "sending" | "sent">("idle");

  useEffect(() => {
    if (!session) return;
    api.getAdminContact(session.token).then((result) => {
      setDeepLink(result.deep_link);
      setMessage(result.message);
    });
  }, [session]);

  if (!session) return null;

  const sendMessage = () => {
    if (!text.trim()) return;
    setSendStatus("sending");
    api.sendAdminMessage(session.token, text.trim()).then(() => {
      setSendStatus("sent");
      setText("");
    });
  };

  return (
    <main className="mx-auto max-w-md space-y-4 p-6 pt-20">
      <h1 className="text-2xl font-semibold text-navy-deep">Contact your admin</h1>
      <Card>
        <p className="mb-4 text-sm text-text-muted">
          Reach out to your account admin directly on Telegram for any questions.
        </p>
        {deepLink ? (
          <Button className="w-full" onClick={() => openTelegramLink(deepLink)}>
            Open chat
          </Button>
        ) : (
          <div className="space-y-3">
            {message && <p className="text-sm text-text-muted">{message}</p>}
            <p className="text-xs text-text-muted">Send them a message instead — it&apos;ll be delivered via the bot.</p>
            <textarea
              value={text}
              onChange={(e) => setText(e.target.value)}
              rows={3}
              placeholder="Type your message..."
              className="w-full rounded-control border border-beige p-2 text-sm"
            />
            <Button className="w-full" disabled={!text.trim() || sendStatus === "sending"} onClick={sendMessage}>
              {sendStatus === "sent" ? "Sent" : sendStatus === "sending" ? "Sending..." : "Send message"}
            </Button>
          </div>
        )}
      </Card>
      <NavBar />
    </main>
  );
}
