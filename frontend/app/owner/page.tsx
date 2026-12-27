"use client";

import { useEffect, useMemo, useState } from "react";
import { api, type ClientSummary, type UserSummary } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";
import { formatMoney } from "@/lib/money";
import Link from "next/link";
import { Card } from "@/components/Card";
import { Badge } from "@/components/Badge";
import { Button } from "@/components/Button";

export default function OwnerPage() {
  const { session } = useAuth();
  const [clients, setClients] = useState<ClientSummary[]>([]);
  const [users, setUsers] = useState<UserSummary[]>([]);
  const [search, setSearch] = useState("");
  const [targetUserId, setTargetUserId] = useState("");
  const [targetRole, setTargetRole] = useState<"superadmin" | "admin">("admin");
  const [status, setStatus] = useState<string | null>(null);

  useEffect(() => {
    if (!session) return;
    api.listAllClients(session.token).then(setClients);
    api.listAllUsers(session.token).then(setUsers);
  }, [session]);

  const filteredUsers = useMemo(() => {
    const query = search.trim().toLowerCase();
    if (!query) return users;
    return users.filter((user) => user.display_name.toLowerCase().includes(query));
  }, [users, search]);

  async function handleAssign() {
    if (!session || !targetUserId) return;
    try {
      await api.assignRole(session.token, Number(targetUserId), targetRole);
      setStatus(`Assigned ${targetRole} to user #${targetUserId}.`);
    } catch (err) {
      setStatus(err instanceof Error ? err.message : "Assignment failed.");
    }
  }

  if (!session) return null;

  return (
    <main className="mx-auto max-w-2xl space-y-6 p-4 sm:p-6">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h1 className="text-xl font-semibold text-navy-deep sm:text-2xl">Owner Dashboard</h1>
        <Link href="/profile" className="text-sm font-medium text-navy">
          Edit Profile
        </Link>
      </div>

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
            onChange={(e) => setTargetRole(e.target.value as "superadmin" | "admin")}
            className="rounded-control border border-beige px-3 py-2 text-sm"
          >
            <option value="admin">Admin</option>
            <option value="superadmin">Superadmin</option>
          </select>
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
            <button
              key={user.id}
              type="button"
              onClick={() => setTargetUserId(String(user.id))}
              className="flex w-full flex-wrap items-center justify-between gap-2 rounded-control border border-beige px-3 py-2 text-left text-sm hover:bg-surface-muted"
            >
              <span className="min-w-0 truncate">
                #{user.id} {user.display_name}
              </span>
              <Badge tone={user.role === "owner" ? "positive" : "neutral"}>{user.role}</Badge>
            </button>
          ))}
        </div>
      </Card>

      <Card className="space-y-3">
        <h2 className="font-medium text-navy-deep">Client balances</h2>
        {clients.length === 0 && <p className="text-sm text-text-muted">No clients yet.</p>}
        {clients.map((client) => (
          <div key={client.id} className="flex flex-wrap justify-between gap-2 text-sm">
            <span>{client.display_name}</span>
            <span className="text-text-muted">{formatMoney(client.balance_cents, client.currency)}</span>
          </div>
        ))}
      </Card>
    </main>
  );
}
