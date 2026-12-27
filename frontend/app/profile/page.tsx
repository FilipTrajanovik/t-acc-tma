"use client";

import { useEffect, useState } from "react";
import { api, type Profile } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";
import { Card } from "@/components/Card";
import { Button } from "@/components/Button";

export default function ProfilePage() {
  const { session, updateDisplayName } = useAuth();
  const [profile, setProfile] = useState<Profile | null>(null);
  const [displayName, setDisplayName] = useState("");
  const [email, setEmail] = useState("");
  const [phone, setPhone] = useState("");
  const [status, setStatus] = useState<string | null>(null);
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    if (!session) return;
    api.getMyProfile(session.token).then((result) => {
      setProfile(result);
      setDisplayName(result.display_name);
      setEmail(result.email ?? "");
      setPhone(result.phone ?? "");
    });
  }, [session]);

  async function handleSave() {
    if (!session) return;
    setSaving(true);
    setStatus(null);
    try {
      const result = await api.updateMyProfile(session.token, displayName, email || null, phone || null);
      setProfile(result);
      updateDisplayName(result.display_name);
      setStatus("Profile updated.");
    } catch (err) {
      setStatus(err instanceof Error ? err.message : "Failed to update profile.");
    } finally {
      setSaving(false);
    }
  }

  if (!session) return null;

  return (
    <main className="mx-auto max-w-md space-y-6 p-6 pb-24">
      <header>
        <h1 className="text-2xl font-semibold text-navy-deep">Edit Profile</h1>
        <p className="text-sm text-text-muted">Update your name, email, and phone number</p>
      </header>

      {status && <Card className="text-sm text-navy-deep">{status}</Card>}

      {profile && (
        <Card className="space-y-4">
          <div className="space-y-1">
            <label className="text-xs font-medium text-text-muted">Display name</label>
            <input
              className="w-full rounded-control border border-beige px-3 py-2 text-sm"
              value={displayName}
              onChange={(event) => setDisplayName(event.target.value)}
            />
          </div>
          <div className="space-y-1">
            <label className="text-xs font-medium text-text-muted">Email</label>
            <input
              type="email"
              className="w-full rounded-control border border-beige px-3 py-2 text-sm"
              value={email}
              onChange={(event) => setEmail(event.target.value)}
            />
          </div>
          <div className="space-y-1">
            <label className="text-xs font-medium text-text-muted">Phone</label>
            <input
              className="w-full rounded-control border border-beige px-3 py-2 text-sm"
              value={phone}
              onChange={(event) => setPhone(event.target.value)}
            />
          </div>
          <Button onClick={handleSave} disabled={saving || !displayName}>
            {saving ? "Saving…" : "Save changes"}
          </Button>
        </Card>
      )}
    </main>
  );
}
