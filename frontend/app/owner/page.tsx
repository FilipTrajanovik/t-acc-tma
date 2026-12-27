"use client";

import { useEffect, useState } from "react";
import { api, type ClientSummary } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";
import { formatMoney } from "@/lib/money";
import { Card } from "@/components/Card";
import { Button } from "@/components/Button";

export default function OwnerPage() {
  const { session } = useAuth();
  const [clients, setClients] = useState<ClientSummary[]>([]);
  const [targetUserId, setTargetUserId] = useState("");
  const [targetRole, setTargetRole] = useState<"superadmin" | "admin">("admin");
  const [status, setStatus] = useState<string | null>(null);

  useEffect(() => {
    if (!session) return;
    api.listAllClients(session.token).then(setClients);
  }, [session]);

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
    <main className="mx-auto max-w-2xl space-y-6 p-6">
      <h1 className="text-2xl font-semibold text-navy-deep">Owner Dashboard</h1>

      <Card className="space-y-3">
        <h2 className="font-medium text-navy-deep">Assign a role</h2>
        <div className="flex gap-3">
          <input
            type="number"
            placeholder="User ID"
            value={targetUserId}
            onChange={(e) => setTargetUserId(e.target.value)}
            className="flex-1 rounded-control border border-gray-300 px-3 py-2 text-sm"
          />
          <select
            value={targetRole}
            onChange={(e) => setTargetRole(e.target.value as "superadmin" | "admin")}
            className="rounded-control border border-gray-300 px-3 py-2 text-sm"
          >
            <option value="admin">Admin</option>
            <option value="superadmin">Superadmin</option>
          </select>
          <Button onClick={handleAssign}>Assign</Button>
        </div>
        {status && <p className="text-sm text-text-muted">{status}</p>}
      </Card>

      <Card className="space-y-3">
        <h2 className="font-medium text-navy-deep">All clients</h2>
        {clients.map((client) => (
          <div key={client.id} className="flex justify-between text-sm">
            <span>{client.display_name}</span>
            <span className="text-text-muted">{formatMoney(client.balance_cents, client.currency)}</span>
          </div>
        ))}
      </Card>
    </main>
  );
}
