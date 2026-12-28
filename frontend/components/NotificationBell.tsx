"use client";

import { useEffect, useState } from "react";
import { api, type InviteSummary } from "@/lib/api";

const SEEN_STORAGE_KEY = "myaccount.seenClaimedInvites";
const POLL_INTERVAL_MS = 15000;

function loadSeenTokens(): Set<string> {
  try {
    const raw = localStorage.getItem(SEEN_STORAGE_KEY);
    return new Set(raw ? (JSON.parse(raw) as string[]) : []);
  } catch {
    return new Set();
  }
}

function saveSeenTokens(tokens: Set<string>) {
  localStorage.setItem(SEEN_STORAGE_KEY, JSON.stringify([...tokens]));
}

export function NotificationBell({ token }: { token: string }) {
  const [claimed, setClaimed] = useState<InviteSummary[]>([]);
  const [seen, setSeen] = useState<Set<string>>(() => new Set());
  const [open, setOpen] = useState(false);

  useEffect(() => {
    setSeen(loadSeenTokens());
  }, []);

  useEffect(() => {
    function poll() {
      api
        .listMyInvites(token)
        .then((invites) => setClaimed(invites.filter((invite) => invite.status === "claimed")))
        .catch(() => {});
    }
    poll();
    const interval = setInterval(poll, POLL_INTERVAL_MS);
    return () => clearInterval(interval);
  }, [token]);

  const unseen = claimed.filter((invite) => !seen.has(invite.token));

  function handleToggle() {
    const next = !open;
    setOpen(next);
    if (next && unseen.length > 0) {
      const nextSeen = new Set(seen);
      claimed.forEach((invite) => nextSeen.add(invite.token));
      setSeen(nextSeen);
      saveSeenTokens(nextSeen);
    }
  }

  return (
    <div className="relative">
      <button
        type="button"
        onClick={handleToggle}
        aria-label="Notifications"
        className="relative rounded-full border border-beige bg-white p-2 text-navy-deep hover:bg-surface-muted"
      >
        <svg viewBox="0 0 24 24" fill="currentColor" className="h-5 w-5">
          <path d="M12 2a6 6 0 0 0-6 6v3.09c0 .58-.2 1.14-.57 1.59L4 15.5c-.63.76-.1 1.9.89 1.9h14.22c.99 0 1.52-1.14.89-1.9l-1.43-1.82a2.5 2.5 0 0 1-.57-1.59V8a6 6 0 0 0-6-6Z" />
          <path d="M9.5 19.5a2.5 2.5 0 0 0 5 0h-5Z" />
        </svg>
        {unseen.length > 0 && (
          <span className="absolute -right-1 -top-1 flex h-5 min-w-5 items-center justify-center rounded-full bg-red-600 px-1 text-[10px] font-semibold text-white">
            {unseen.length}
          </span>
        )}
      </button>

      {open && (
        <>
          <div className="fixed inset-0 z-10" onClick={() => setOpen(false)} />
          <div className="fixed left-4 right-4 top-16 z-20 max-w-sm space-y-0 rounded-card border border-beige bg-white p-3 shadow-lg sm:left-auto sm:right-4 sm:w-72">
          <p className="mb-2 text-xs font-medium uppercase tracking-wide text-text-muted">Claimed invites</p>
          {claimed.length === 0 && <p className="text-sm text-text-muted">No invites claimed yet.</p>}
          <div className="max-h-64 space-y-2 overflow-y-auto">
            {claimed.map((invite) => (
              <div key={invite.token} className="rounded-control bg-surface-muted p-2">
                <p className="text-sm font-medium text-navy-deep">{invite.display_name ?? "Unnamed invitee"}</p>
                <p className="text-xs text-text-muted">{invite.email}</p>
                <p className="text-xs text-text-muted">Awaiting phone number confirmation&hellip;</p>
              </div>
            ))}
          </div>
          </div>
        </>
      )}
    </div>
  );
}
