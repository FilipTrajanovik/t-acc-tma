"use client";

import { useEffect, useMemo, useState } from "react";
import Link from "next/link";
import { api, type ClientSummary } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";
import { formatMoney } from "@/lib/money";
import { Card } from "@/components/Card";
import { Badge } from "@/components/Badge";
import { Button } from "@/components/Button";

const TITLE_BY_ROLE: Record<string, string> = {
  admin: "My Clients",
  superadmin: "My Admins' Clients",
  owner: "All Clients",
};

export default function AdminClientsPage() {
  const { session } = useAuth();
  const [clients, setClients] = useState<ClientSummary[]>([]);
  const [search, setSearch] = useState("");
  const [expandedId, setExpandedId] = useState<number | null>(null);
  const [editing, setEditing] = useState<Record<number, { balance: string; fee: string; paid: boolean }>>({});

  function loadClients() {
    if (!session) return;
    api.listMyClients(session.token).then(setClients);
  }

  useEffect(loadClients, [session]);

  const filteredClients = useMemo(() => {
    const query = search.trim().toLowerCase();
    if (!query) return clients;
    return clients.filter((client) => client.display_name.toLowerCase().includes(query));
  }, [clients, search]);

  function draftFor(client: ClientSummary) {
    return (
      editing[client.id] ?? {
        balance: (client.balance_cents / 100).toString(),
        fee: (client.fee_cents / 100).toString(),
        paid: client.fee_paid,
      }
    );
  }

  function updateDraft(clientId: number, patch: Partial<{ balance: string; fee: string; paid: boolean }>) {
    setEditing((prev) => ({ ...prev, [clientId]: { ...draftForId(clientId), ...patch } }));
  }

  function draftForId(clientId: number) {
    const client = clients.find((c) => c.id === clientId);
    return client ? draftFor(client) : { balance: "0", fee: "0", paid: false };
  }

  async function saveBalance(client: ClientSummary) {
    if (!session) return;
    const draft = draftFor(client);
    await api.setClientBalance(session.token, client.id, Math.round(parseFloat(draft.balance) * 100));
    loadClients();
  }

  async function saveFee(client: ClientSummary) {
    if (!session) return;
    const draft = draftFor(client);
    await api.setClientFee(session.token, client.id, Math.round(parseFloat(draft.fee) * 100), draft.paid);
    loadClients();
  }

  if (!session) return null;

  return (
    <main className="mx-auto max-w-2xl space-y-6 p-4 sm:p-6">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h1 className="text-xl font-semibold text-navy-deep sm:text-2xl">
          {TITLE_BY_ROLE[session.role] ?? "Clients"}
        </h1>
        <div className="flex flex-wrap gap-3">
          <Link href="/profile" className="self-center text-sm font-medium text-navy">
            Edit Profile
          </Link>
          {session.role === "admin" && (
            <Link href="/admin/invite">
              <Button>+ Invite client</Button>
            </Link>
          )}
        </div>
      </div>

      <input
        type="search"
        placeholder="Search by name…"
        value={search}
        onChange={(e) => setSearch(e.target.value)}
        className="w-full rounded-control border border-beige px-3 py-2 text-sm"
      />

      {filteredClients.length === 0 && <p className="text-sm text-text-muted">No clients found.</p>}

      {filteredClients.map((client) => {
        const expanded = expandedId === client.id;
        const draft = draftFor(client);
        return (
          <Card key={client.id} className="space-y-4">
            <button
              type="button"
              onClick={() => setExpandedId(expanded ? null : client.id)}
              className="flex w-full items-center justify-between gap-2 text-left"
            >
              <div>
                <h2 className="font-medium text-navy-deep">{client.display_name}</h2>
                <p className="text-sm text-text-muted">{formatMoney(client.balance_cents, client.currency)}</p>
              </div>
              <Badge tone={client.fee_paid ? "positive" : "warning"}>
                {client.fee_paid ? "Fee settled" : "Fee unpaid"}
              </Badge>
            </button>

            {expanded && (
              <>
                <div>
                  <label className="mb-1 block text-xs text-text-muted">Upload document (PDF)</label>
                  <input
                    type="file"
                    accept="application/pdf"
                    onChange={async (e) => {
                      const file = e.target.files?.[0];
                      if (!file || !session) return;
                      await api.uploadClientDocument(session.token, client.id, file);
                      e.target.value = "";
                    }}
                    className="w-full text-sm"
                  />
                </div>

                <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
                  <div>
                    <label className="mb-1 block text-xs text-text-muted">Set balance</label>
                    <input
                      type="number"
                      value={draft.balance}
                      onChange={(e) => updateDraft(client.id, { balance: e.target.value })}
                      className="w-full rounded-control border border-beige px-2 py-1.5 text-sm"
                    />
                  </div>
                  <div className="flex items-end">
                    <Button variant="secondary" className="w-full" onClick={() => saveBalance(client)}>
                      Save balance
                    </Button>
                  </div>

                  <div>
                    <label className="mb-1 block text-xs text-text-muted">Set fee</label>
                    <input
                      type="number"
                      value={draft.fee}
                      onChange={(e) => updateDraft(client.id, { fee: e.target.value })}
                      className="w-full rounded-control border border-beige px-2 py-1.5 text-sm"
                    />
                  </div>
                  <div className="flex items-center gap-2">
                    <label className="flex items-center gap-1 text-xs text-text-muted">
                      <input
                        type="checkbox"
                        checked={draft.paid}
                        onChange={(e) => updateDraft(client.id, { paid: e.target.checked })}
                      />
                      Paid
                    </label>
                    <Button variant="secondary" className="w-full" onClick={() => saveFee(client)}>
                      Save fee
                    </Button>
                  </div>
                </div>
              </>
            )}
          </Card>
        );
      })}
    </main>
  );
}
