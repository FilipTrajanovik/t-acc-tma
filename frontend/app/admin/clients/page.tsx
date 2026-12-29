"use client";

import { useEffect, useMemo, useState } from "react";
import Link from "next/link";
import {
  api,
  CRYPTO_CURRENCIES,
  type ClientSummary,
  type CryptoCurrency,
  type DepositAddress,
  type UserSummary,
  type WithdrawalSummary,
} from "@/lib/api";
import { useAuth } from "@/lib/auth-context";
import { useLiveQuery } from "@/lib/useLiveQuery";
import { formatMoney } from "@/lib/money";
import { Card } from "@/components/Card";
import { Badge } from "@/components/Badge";
import { Button } from "@/components/Button";
import { NotificationBell } from "@/components/NotificationBell";
import { Logo } from "@/components/Logo";

const TITLE_BY_ROLE: Record<string, string> = {
  admin: "My Clients",
  superadmin: "My Admins' Clients",
  owner: "All Clients",
};

export default function AdminClientsPage() {
  const { session } = useAuth();
  const [clients, setClients] = useState<ClientSummary[]>([]);
  const [search, setSearch] = useState("");
  const [filterAdminId, setFilterAdminId] = useState("");
  const [expandedId, setExpandedId] = useState<number | null>(null);
  const [editing, setEditing] = useState<Record<number, { balance: string; fee: string; paid: boolean }>>({});
  const [depositAddresses, setDepositAddresses] = useState<Record<number, DepositAddress[]>>({});
  const [depositDrafts, setDepositDrafts] = useState<Record<string, string>>({});
  const [admins, setAdmins] = useState<UserSummary[]>([]);
  const [reassignDrafts, setReassignDrafts] = useState<Record<number, string>>({});
  const [messageDrafts, setMessageDrafts] = useState<Record<number, string>>({});
  const [messageStatus, setMessageStatus] = useState<Record<number, string>>({});
  const [actionStatus, setActionStatus] = useState<Record<string, { text: string; error: boolean }>>({});
  const [withdrawals, setWithdrawals] = useState<WithdrawalSummary[]>([]);
  const [decidingWithdrawalId, setDecidingWithdrawalId] = useState<number | null>(null);
  const [pendingDeleteClientId, setPendingDeleteClientId] = useState<number | null>(null);
  const [deletingClient, setDeletingClient] = useState(false);

  function flashStatus(key: string, text: string, error = false) {
    setActionStatus((prev) => ({ ...prev, [key]: { text, error } }));
    setTimeout(() => setActionStatus((prev) => ({ ...prev, [key]: { text: "", error: false } })), 2500);
  }

  function loadClients() {
    if (!session) return;
    api.listMyClients(session.token).then(setClients);
  }

  function loadWithdrawals() {
    if (!session) return;
    api.listWithdrawals(session.token).then(setWithdrawals);
  }

  useLiveQuery(loadClients, [session]);
  useLiveQuery(loadWithdrawals, [session]);

  async function decideWithdrawal(id: number, decision: "approve" | "reject") {
    if (!session || decidingWithdrawalId !== null) return;
    setDecidingWithdrawalId(id);
    try {
      await (decision === "approve" ? api.approveWithdrawal(session.token, id) : api.rejectWithdrawal(session.token, id));
      flashStatus(`withdrawal:${id}`, decision === "approve" ? "Approved." : "Rejected.");
      loadWithdrawals();
      loadClients();
    } catch (error) {
      flashStatus(`withdrawal:${id}`, error instanceof Error ? error.message : "Action failed.", true);
    } finally {
      setDecidingWithdrawalId(null);
    }
  }

  async function handleDeleteClient(clientId: number) {
    if (!session || deletingClient) return;
    setDeletingClient(true);
    try {
      await api.deleteClient(session.token, clientId);
      setPendingDeleteClientId(null);
      loadClients();
    } catch (error) {
      flashStatus(`delete:${clientId}`, error instanceof Error ? error.message : "Could not delete client.", true);
    } finally {
      setDeletingClient(false);
    }
  }

  useEffect(() => {
    if (!session || session.role !== "owner") return;
    api.listAllUsers(session.token).then((users) => setAdmins(users.filter((u) => u.role === "admin")));
  }, [session]);

  function toggleExpanded(clientId: number) {
    const next = expandedId === clientId ? null : clientId;
    setExpandedId(next);
    if (next !== null && session && !depositAddresses[next]) {
      api.listClientDepositAddresses(session.token, next).then((addresses) =>
        setDepositAddresses((prev) => ({ ...prev, [next]: addresses })),
      );
    }
  }

  function depositDraftFor(clientId: number, currency: CryptoCurrency): string {
    const key = `${clientId}:${currency}`;
    if (key in depositDrafts) return depositDrafts[key];
    return depositAddresses[clientId]?.find((a) => a.currency === currency)?.address ?? "";
  }

  function updateDepositDraft(clientId: number, currency: CryptoCurrency, value: string) {
    setDepositDrafts((prev) => ({ ...prev, [`${clientId}:${currency}`]: value }));
  }

  async function saveDepositAddress(clientId: number, currency: CryptoCurrency) {
    if (!session) return;
    const address = depositDraftFor(clientId, currency).trim();
    if (!address) return;
    await api.setClientDepositAddress(session.token, clientId, currency, address);
    const addresses = await api.listClientDepositAddresses(session.token, clientId);
    setDepositAddresses((prev) => ({ ...prev, [clientId]: addresses }));
  }

  async function removeDepositAddress(clientId: number, currency: CryptoCurrency) {
    if (!session) return;
    await api.removeClientDepositAddress(session.token, clientId, currency);
    updateDepositDraft(clientId, currency, "");
    const addresses = await api.listClientDepositAddresses(session.token, clientId);
    setDepositAddresses((prev) => ({ ...prev, [clientId]: addresses }));
  }

  const filteredClients = useMemo(() => {
    const query = search.trim().toLowerCase();
    return clients.filter((client) => {
      const matchesSearch = !query || client.display_name.toLowerCase().includes(query);
      const matchesAdmin = !filterAdminId || String(client.admin_id ?? "") === filterAdminId;
      return matchesSearch && matchesAdmin;
    });
  }, [clients, search, filterAdminId]);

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
    const cents = Math.round(parseFloat(draft.balance) * 100);
    if (!Number.isFinite(cents)) {
      flashStatus(`balance:${client.id}`, "Enter a valid number.", true);
      return;
    }
    try {
      await api.setClientBalance(session.token, client.id, cents);
      setEditing((prev) => {
        const next = { ...prev };
        delete next[client.id];
        return next;
      });
      loadClients();
      flashStatus(`balance:${client.id}`, "Balance saved.");
    } catch (err) {
      flashStatus(`balance:${client.id}`, err instanceof Error ? err.message : "Could not save balance.", true);
    }
  }

  async function saveFee(client: ClientSummary) {
    if (!session) return;
    const draft = draftFor(client);
    const cents = Math.round(parseFloat(draft.fee) * 100);
    if (!Number.isFinite(cents)) {
      flashStatus(`fee:${client.id}`, "Enter a valid number.", true);
      return;
    }
    try {
      await api.setClientFee(session.token, client.id, cents, draft.paid);
      setEditing((prev) => {
        const next = { ...prev };
        delete next[client.id];
        return next;
      });
      loadClients();
      flashStatus(`fee:${client.id}`, "Fee saved.");
    } catch (err) {
      flashStatus(`fee:${client.id}`, err instanceof Error ? err.message : "Could not save fee.", true);
    }
  }

  async function reassignAdmin(client: ClientSummary) {
    if (!session) return;
    const adminUserId = reassignDrafts[client.id];
    if (!adminUserId) return;
    try {
      await api.reassignClientAdmin(session.token, client.id, Number(adminUserId));
      loadClients();
      flashStatus(`reassign:${client.id}`, "Reassigned.");
    } catch (err) {
      flashStatus(`reassign:${client.id}`, err instanceof Error ? err.message : "Could not reassign.", true);
    }
  }

  async function sendMessage(client: ClientSummary) {
    if (!session) return;
    const text = (messageDrafts[client.id] ?? "").trim();
    if (!text) return;
    await api.sendClientMessage(session.token, client.id, text);
    setMessageDrafts((prev) => ({ ...prev, [client.id]: "" }));
    setMessageStatus((prev) => ({ ...prev, [client.id]: "Sent!" }));
    setTimeout(() => setMessageStatus((prev) => ({ ...prev, [client.id]: "" })), 2000);
  }

  if (!session) return null;

  return (
    <main className="mx-auto max-w-2xl space-y-6 p-4 sm:p-6">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex items-center gap-3">
          <Logo size={36} />
          <h1 className="text-xl font-semibold text-navy-deep sm:text-2xl">
            {TITLE_BY_ROLE[session.role] ?? "Clients"}
          </h1>
        </div>
        <div className="flex flex-wrap items-center gap-3">
          {session.role === "admin" && <NotificationBell token={session.token} />}
          <Link href="/profile" className="self-center text-sm font-medium text-navy">
            Edit Profile
          </Link>
          {(session.role === "superadmin" || session.role === "owner") && (
            <Link href="/shop">
              <Button variant="secondary">Shop</Button>
            </Link>
          )}
          {session.role === "admin" && (
            <Link href="/admin/invite">
              <Button>+ Invite client</Button>
            </Link>
          )}
        </div>
      </div>

      <div className="flex flex-wrap gap-2">
        <input
          type="search"
          placeholder="Search by name…"
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          className="min-w-0 flex-1 rounded-control border border-beige px-3 py-2 text-sm"
        />
        {session.role === "owner" && (
          <select
            value={filterAdminId}
            onChange={(e) => setFilterAdminId(e.target.value)}
            className="rounded-control border border-beige px-3 py-2 text-sm"
          >
            <option value="">All admins</option>
            {admins.map((admin) => (
              <option key={admin.id} value={admin.id}>
                {admin.display_name}
              </option>
            ))}
          </select>
        )}
      </div>

      {withdrawals.filter((w) => w.status === "pending").length > 0 && (
        <Card className="space-y-3">
          <h2 className="font-medium text-navy-deep">Pending withdrawals</h2>
          {withdrawals
            .filter((w) => w.status === "pending")
            .map((w) => (
              <div
                key={w.id}
                className="flex flex-wrap items-center justify-between gap-2 border-b border-beige pb-2 last:border-b-0 last:pb-0"
              >
                <div>
                  <p className="text-sm font-medium text-navy-deep">{w.client_display_name}</p>
                  <p className="text-sm text-text-muted">{formatMoney(w.amount_cents, w.currency)}</p>
                </div>
                <div className="flex items-center gap-2">
                  <Button
                    variant="secondary"
                    disabled={decidingWithdrawalId === w.id}
                    onClick={() => decideWithdrawal(w.id, "approve")}
                  >
                    Approve
                  </Button>
                  <Button
                    variant="secondary"
                    disabled={decidingWithdrawalId === w.id}
                    onClick={() => decideWithdrawal(w.id, "reject")}
                  >
                    Reject
                  </Button>
                  {actionStatus[`withdrawal:${w.id}`]?.text && (
                    <span
                      className={`text-xs ${actionStatus[`withdrawal:${w.id}`].error ? "text-red-600" : "text-positive"}`}
                    >
                      {actionStatus[`withdrawal:${w.id}`].text}
                    </span>
                  )}
                </div>
              </div>
            ))}
        </Card>
      )}

      {filteredClients.length === 0 && <p className="text-sm text-text-muted">No clients found.</p>}

      {filteredClients.map((client) => {
        const expanded = expandedId === client.id;
        const draft = draftFor(client);
        return (
          <Card key={client.id} className="space-y-4">
            <button
              type="button"
              onClick={() => toggleExpanded(client.id)}
              className="flex w-full items-center justify-between gap-2 text-left"
            >
              <div>
                <h2 className="font-medium text-navy-deep">{client.display_name}</h2>
                <p className="text-sm text-text-muted">{formatMoney(client.balance_cents, client.currency)}</p>
                {session.role === "owner" && client.admin_display_name && (
                  <p className="text-xs text-text-muted">Managed by {client.admin_display_name}</p>
                )}
              </div>
              <Badge tone={client.fee_paid ? "positive" : "warning"}>
                {client.fee_paid ? "Fee settled" : "Fee unpaid"}
              </Badge>
            </button>

            {expanded && (
              <>
                {session.role === "owner" && (
                  <div className="flex flex-wrap items-end gap-2">
                    <div className="min-w-0 flex-1">
                      <label className="mb-1 block text-xs text-text-muted">Reassign to admin</label>
                      <select
                        value={reassignDrafts[client.id] ?? ""}
                        onChange={(e) =>
                          setReassignDrafts((prev) => ({ ...prev, [client.id]: e.target.value }))
                        }
                        className="w-full rounded-control border border-beige px-2 py-1.5 text-sm"
                      >
                        <option value="">Select an admin…</option>
                        {admins.map((admin) => (
                          <option key={admin.id} value={admin.id}>
                            {admin.display_name}
                          </option>
                        ))}
                      </select>
                    </div>
                    <Button variant="secondary" onClick={() => reassignAdmin(client)}>
                      Reassign
                    </Button>
                    {actionStatus[`reassign:${client.id}`]?.text && (
                      <span
                        className={`text-xs ${actionStatus[`reassign:${client.id}`].error ? "text-red-600" : "text-positive"}`}
                      >
                        {actionStatus[`reassign:${client.id}`].text}
                      </span>
                    )}
                  </div>
                )}

                <div className="space-y-2">
                  <label className="mb-1 block text-xs text-text-muted">Send a message via the bot</label>
                  <textarea
                    value={messageDrafts[client.id] ?? ""}
                    onChange={(e) => setMessageDrafts((prev) => ({ ...prev, [client.id]: e.target.value }))}
                    rows={2}
                    placeholder="Write a message for this client…"
                    className="w-full rounded-control border border-beige px-2 py-1.5 text-sm"
                  />
                  <div className="flex items-center gap-2">
                    <Button variant="secondary" onClick={() => sendMessage(client)}>
                      Send message
                    </Button>
                    {messageStatus[client.id] && (
                      <span className="text-xs text-positive">{messageStatus[client.id]}</span>
                    )}
                  </div>
                </div>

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
                    <label className="mb-1 block text-xs text-text-muted">Set balance ({client.currency})</label>
                    <div className="relative">
                      <span className="pointer-events-none absolute left-2 top-1/2 -translate-y-1/2 text-xs text-text-muted">
                        $
                      </span>
                      <input
                        type="number"
                        value={draft.balance}
                        onChange={(e) => updateDraft(client.id, { balance: e.target.value })}
                        className="w-full rounded-control border border-beige py-1.5 pl-5 pr-2 text-sm"
                      />
                    </div>
                  </div>
                  <div className="flex flex-col items-start gap-1">
                    <Button variant="secondary" className="w-full" onClick={() => saveBalance(client)}>
                      Save balance
                    </Button>
                    {actionStatus[`balance:${client.id}`]?.text && (
                      <span
                        className={`text-xs ${actionStatus[`balance:${client.id}`].error ? "text-red-600" : "text-positive"}`}
                      >
                        {actionStatus[`balance:${client.id}`].text}
                      </span>
                    )}
                  </div>

                  <div>
                    <label className="mb-1 block text-xs text-text-muted">Set fee ({client.currency})</label>
                    <div className="relative">
                      <span className="pointer-events-none absolute left-2 top-1/2 -translate-y-1/2 text-xs text-text-muted">
                        $
                      </span>
                      <input
                        type="number"
                        value={draft.fee}
                        onChange={(e) => updateDraft(client.id, { fee: e.target.value })}
                        className="w-full rounded-control border border-beige py-1.5 pl-5 pr-2 text-sm"
                      />
                    </div>
                  </div>
                  <div className="flex flex-col items-start gap-1">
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
                    {actionStatus[`fee:${client.id}`]?.text && (
                      <span
                        className={`text-xs ${actionStatus[`fee:${client.id}`].error ? "text-red-600" : "text-positive"}`}
                      >
                        {actionStatus[`fee:${client.id}`].text}
                      </span>
                    )}
                  </div>
                </div>

                <div className="space-y-3">
                  <h3 className="text-xs font-medium text-text-muted">Crypto deposit addresses</h3>
                  {CRYPTO_CURRENCIES.map((currency) => {
                    const hasAddress = Boolean(
                      depositAddresses[client.id]?.find((a) => a.currency === currency),
                    );
                    return (
                      <div key={currency} className="flex flex-wrap items-center gap-2">
                        <span className="w-12 shrink-0 text-xs font-medium text-navy-deep">{currency}</span>
                        <input
                          type="text"
                          placeholder={`${currency} address`}
                          value={depositDraftFor(client.id, currency)}
                          onChange={(e) => updateDepositDraft(client.id, currency, e.target.value)}
                          className="min-w-0 flex-1 rounded-control border border-beige px-2 py-1.5 font-mono text-xs"
                        />
                        <Button
                          variant="secondary"
                          onClick={() => saveDepositAddress(client.id, currency)}
                        >
                          Save
                        </Button>
                        {hasAddress && (
                          <Button variant="secondary" onClick={() => removeDepositAddress(client.id, currency)}>
                            Remove
                          </Button>
                        )}
                      </div>
                    );
                  })}
                </div>

                <div className="flex items-center justify-between border-t border-beige pt-3">
                  {pendingDeleteClientId === client.id ? (
                    <div className="flex items-center gap-2">
                      <span className="text-xs text-red-600">Delete this client permanently?</span>
                      <Button
                        variant="secondary"
                        className="!px-2 !py-1 text-xs"
                        disabled={deletingClient}
                        onClick={() => handleDeleteClient(client.id)}
                      >
                        Yes
                      </Button>
                      <Button
                        variant="secondary"
                        className="!px-2 !py-1 text-xs"
                        onClick={() => setPendingDeleteClientId(null)}
                      >
                        No
                      </Button>
                    </div>
                  ) : (
                    <Button
                      variant="secondary"
                      className="!px-2 !py-1 text-xs text-red-600"
                      onClick={() => setPendingDeleteClientId(client.id)}
                    >
                      Delete client
                    </Button>
                  )}
                  {actionStatus[`delete:${client.id}`]?.text && (
                    <span className="text-xs text-red-600">{actionStatus[`delete:${client.id}`].text}</span>
                  )}
                </div>
              </>
            )}
          </Card>
        );
      })}
    </main>
  );
}
