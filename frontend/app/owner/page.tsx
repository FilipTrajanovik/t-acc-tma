"use client";

import { useEffect, useMemo, useState } from "react";
import { api, type UserSummary } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";
import Link from "next/link";
import { Card } from "@/components/Card";
import { Badge } from "@/components/Badge";
import { Button } from "@/components/Button";
import { Logo } from "@/components/Logo";

export default function OwnerPage() {
  const { session } = useAuth();
  const [users, setUsers] = useState<UserSummary[]>([]);
  const [search, setSearch] = useState("");
  const [targetUserId, setTargetUserId] = useState("");
  const [targetRole, setTargetRole] = useState<"superadmin" | "admin" | "client">("admin");
  const [reportsToUserId, setReportsToUserId] = useState("");
  const [status, setStatus] = useState<string | null>(null);
  const [pendingDeleteId, setPendingDeleteId] = useState<number | null>(null);
  const [deleting, setDeleting] = useState(false);
  const [adminInviteLink, setAdminInviteLink] = useState<string | null>(null);
  const [creatingAdminInvite, setCreatingAdminInvite] = useState(false);
  const [copiedAdminInvite, setCopiedAdminInvite] = useState(false);

  function loadUsers() {
    if (!session) return;
    api.listAllUsers(session.token).then(setUsers);
  }

  useEffect(loadUsers, [session]);

  async function handleDelete(userId: number) {
    if (!session) return;
    setDeleting(true);
    try {
      await api.deleteUser(session.token, userId);
      setPendingDeleteId(null);
      loadUsers();
    } catch (err) {
      setStatus(err instanceof Error ? err.message : "Could not delete user.");
    } finally {
      setDeleting(false);
    }
  }

  async function handleCreateAdminInvite() {
    if (!session) return;
    setCreatingAdminInvite(true);
    try {
      const invite = await api.createAdminInvite(session.token);
      setAdminInviteLink(invite.deep_link);
      setCopiedAdminInvite(false);
    } finally {
      setCreatingAdminInvite(false);
    }
  }

  async function handleCopyAdminInvite() {
    if (!adminInviteLink) return;
    await navigator.clipboard.writeText(adminInviteLink);
    setCopiedAdminInvite(true);
    setTimeout(() => setCopiedAdminInvite(false), 2000);
  }

  const filteredUsers = useMemo(() => {
    const query = search.trim().toLowerCase();
    if (!query) return users;
    return users.filter((user) => user.display_name.toLowerCase().includes(query));
  }, [users, search]);

  async function handleAssign() {
    if (!session || !targetUserId) return;
    try {
      await api.assignRole(
        session.token,
        Number(targetUserId),
        targetRole,
        targetRole === "admin" && reportsToUserId ? Number(reportsToUserId) : undefined,
      );
      setStatus(`Assigned ${targetRole} to user #${targetUserId}.`);
    } catch (err) {
      setStatus(err instanceof Error ? err.message : "Assignment failed.");
    }
  }

  if (!session) return null;

  return (
    <main className="mx-auto max-w-2xl space-y-6 p-4 sm:p-6">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex items-center gap-3">
          <Logo size={36} />
          <h1 className="text-xl font-semibold text-navy-deep sm:text-2xl">Owner Dashboard</h1>
        </div>
        <div className="flex flex-wrap gap-3">
          <Link href="/profile" className="self-center text-sm font-medium text-navy">
            Edit Profile
          </Link>
          <Link href="/admin/clients">
            <Button>Manage Clients</Button>
          </Link>
          <Link href="/shop">
            <Button variant="secondary">Shop</Button>
          </Link>
        </div>
      </div>

      <Card className="space-y-3">
        <h2 className="font-medium text-navy-deep">Invite a new admin</h2>
        <p className="text-xs text-text-muted">
          Generate a link that never expires. Anyone who opens it in Telegram is promoted to admin
          automatically — share it with as many people as you like.
        </p>
        <Button onClick={handleCreateAdminInvite} disabled={creatingAdminInvite} className="w-full">
          {creatingAdminInvite ? "Generating…" : "Generate admin invite link"}
        </Button>
        {adminInviteLink && (
          <div className="space-y-2">
            <div className="break-all rounded-control bg-surface-muted p-3 text-sm text-navy-deep">
              {adminInviteLink}
            </div>
            <Button variant="secondary" onClick={handleCopyAdminInvite} className="w-full">
              {copiedAdminInvite ? "Copied!" : "Copy link"}
            </Button>
          </div>
        )}
      </Card>

      <Card className="space-y-3">
        <h2 className="font-medium text-navy-deep">Assign a role</h2>
        <div className="flex flex-wrap gap-3">
          <input
            type="number"
            placeholder="User ID"
            value={targetUserId}
            onChange={(e) => setTargetUserId(e.target.value)}
            className="min-w-0 flex-1 rounded-control border border-beige px-3 py-2 text-sm"
          />
          <select
            value={targetRole}
            onChange={(e) => setTargetRole(e.target.value as "superadmin" | "admin" | "client")}
            className="rounded-control border border-beige px-3 py-2 text-sm"
          >
            <option value="admin">Admin</option>
            <option value="superadmin">Superadmin</option>
            <option value="client">Client</option>
          </select>
          {targetRole === "admin" && (
            <input
              type="number"
              placeholder="Reports to (superadmin ID, optional)"
              value={reportsToUserId}
              onChange={(e) => setReportsToUserId(e.target.value)}
              className="min-w-0 flex-1 rounded-control border border-beige px-3 py-2 text-sm"
            />
          )}
          <Button onClick={handleAssign} className="w-full sm:w-auto">
            Assign
          </Button>
        </div>
        {status && <p className="text-sm text-text-muted">{status}</p>}
      </Card>

      <Card className="space-y-3">
        <h2 className="font-medium text-navy-deep">All users</h2>
        <input
          type="search"
          placeholder="Search by name…"
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          className="w-full rounded-control border border-beige px-3 py-2 text-sm"
        />
        {filteredUsers.length === 0 && <p className="text-sm text-text-muted">No users found.</p>}
        <div className="space-y-2">
          {filteredUsers.map((user) => (
            <div
              key={user.id}
              className="flex flex-wrap items-center justify-between gap-2 rounded-control border border-beige px-3 py-2 text-sm"
            >
              <button
                type="button"
                onClick={() => setTargetUserId(String(user.id))}
                className="min-w-0 flex-1 truncate text-left hover:text-navy"
              >
                #{user.id} {user.display_name}
              </button>
              <Badge tone={user.role === "owner" ? "positive" : "neutral"}>{user.role}</Badge>
              {user.role !== "owner" && (
                <>
                  {pendingDeleteId === user.id ? (
                    <div className="flex items-center gap-1">
                      <span className="text-xs text-red-600">Delete permanently?</span>
                      <Button
                        variant="secondary"
                        className="!px-2 !py-1 text-xs"
                        disabled={deleting}
                        onClick={() => handleDelete(user.id)}
                      >
                        Yes
                      </Button>
                      <Button
                        variant="secondary"
                        className="!px-2 !py-1 text-xs"
                        onClick={() => setPendingDeleteId(null)}
                      >
                        No
                      </Button>
                    </div>
                  ) : (
                    <Button
                      variant="secondary"
                      className="!px-2 !py-1 text-xs text-red-600"
                      onClick={() => setPendingDeleteId(user.id)}
                    >
                      Delete
                    </Button>
                  )}
                </>
              )}
            </div>
          ))}
        </div>
      </Card>
    </main>
  );
}
