const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000/api/v1";

export class ApiError extends Error {
  constructor(
    public status: number,
    message: string,
  ) {
    super(message);
  }
}

async function request<T>(path: string, options: RequestInit = {}, token?: string | null): Promise<T> {
  const headers = new Headers(options.headers);
  if (!(options.body instanceof FormData)) {
    headers.set("Content-Type", "application/json");
  }
  if (token) {
    headers.set("Authorization", `Bearer ${token}`);
  }

  const response = await fetch(`${API_URL}${path}`, { ...options, headers });
  if (!response.ok) {
    const body = await response.json().catch(() => ({ detail: response.statusText }));
    throw new ApiError(response.status, body.detail ?? "Request failed");
  }
  if (response.status === 204) return undefined as T;
  return response.json() as Promise<T>;
}

export const api = {
  authenticateWithTelegram: (initData: string) =>
    request<{ token: string; role: string; display_name: string }>("/auth/telegram", {
      method: "POST",
      body: JSON.stringify({ init_data: initData }),
    }),

  getMyAccount: (token: string) =>
    request<ClientSummary>("/me/account", { method: "GET" }, token),

  requestWithdrawal: (token: string, amountCents: number, currency = "EUR") =>
    request<WithdrawalResponse>(
      "/me/withdrawals",
      { method: "POST", body: JSON.stringify({ amount_cents: amountCents, currency }) },
      token,
    ),

  listMyDocuments: (token: string) => request<DocumentSummary[]>("/me/documents", { method: "GET" }, token),

  getAdminContact: (token: string) => request<{ deep_link: string }>("/me/contact-admin", { method: "GET" }, token),

  createInvite: (token: string) =>
    request<{ token: string; deep_link: string }>("/admin/invites", { method: "POST" }, token),

  listMyInvites: (token: string) => request<InviteSummary[]>("/admin/invites", { method: "GET" }, token),

  listMyClients: (token: string) => request<ClientSummary[]>("/admin/clients", { method: "GET" }, token),

  setClientBalance: (token: string, clientId: number, balanceCents: number, currency = "EUR") =>
    request<ClientSummary>(
      `/admin/clients/${clientId}/balance`,
      { method: "PUT", body: JSON.stringify({ balance_cents: balanceCents, currency }) },
      token,
    ),

  setClientFee: (token: string, clientId: number, feeCents: number, paid: boolean, currency = "EUR") =>
    request<ClientSummary>(
      `/admin/clients/${clientId}/fee`,
      { method: "PUT", body: JSON.stringify({ fee_cents: feeCents, currency, paid }) },
      token,
    ),

  uploadClientDocument: (token: string, clientId: number, file: File) => {
    const formData = new FormData();
    formData.append("file", file);
    return request<DocumentSummary>(
      `/admin/clients/${clientId}/documents`,
      { method: "POST", body: formData },
      token,
    );
  },

  claimInvite: (inviteToken: string, telegramId: number, displayName: string, email: string) =>
    request<InviteStatus>(`/invites/${inviteToken}/claim`, {
      method: "POST",
      body: JSON.stringify({ telegram_id: telegramId, display_name: displayName, email }),
    }),

  getInviteStatus: (inviteToken: string) =>
    request<InviteStatus>(`/invites/${inviteToken}/status`, { method: "GET" }),

  assignRole: (token: string, targetUserId: number, targetRole: string, reportsToUserId?: number) =>
    request<{ status: string }>(
      "/owner/roles",
      {
        method: "POST",
        body: JSON.stringify({
          target_user_id: targetUserId,
          target_role: targetRole,
          reports_to_user_id: reportsToUserId ?? null,
        }),
      },
      token,
    ),

  listAllClients: (token: string) => request<ClientSummary[]>("/owner/clients", { method: "GET" }, token),

  listAllUsers: (token: string) => request<UserSummary[]>("/owner/users", { method: "GET" }, token),

  getMyProfile: (token: string) => request<Profile>("/me/profile", { method: "GET" }, token),

  updateMyProfile: (token: string, displayName: string, email: string | null, phone: string | null) =>
    request<Profile>(
      "/me/profile",
      { method: "PUT", body: JSON.stringify({ display_name: displayName, email, phone }) },
      token,
    ),

  listMyDepositAddresses: (token: string) =>
    request<DepositAddress[]>("/me/deposit-addresses", { method: "GET" }, token),

  listClientDepositAddresses: (token: string, clientId: number) =>
    request<DepositAddress[]>(`/admin/clients/${clientId}/deposit-addresses`, { method: "GET" }, token),

  setClientDepositAddress: (token: string, clientId: number, currency: CryptoCurrency, address: string) =>
    request<DepositAddress>(
      `/admin/clients/${clientId}/deposit-addresses/${currency}`,
      { method: "PUT", body: JSON.stringify({ address }) },
      token,
    ),

  removeClientDepositAddress: (token: string, clientId: number, currency: CryptoCurrency) =>
    request<void>(
      `/admin/clients/${clientId}/deposit-addresses/${currency}`,
      { method: "DELETE" },
      token,
    ),
};

export const CRYPTO_CURRENCIES = ["BTC", "ETH", "XRP", "USDT"] as const;
export type CryptoCurrency = (typeof CRYPTO_CURRENCIES)[number];

export interface DepositAddress {
  currency: CryptoCurrency;
  address: string;
}

export interface Profile {
  id: number;
  telegram_id: number;
  role: string;
  display_name: string;
  email: string | null;
  phone: string | null;
}

export interface ClientSummary {
  id: number;
  display_name: string;
  balance_cents: number;
  currency: string;
  fee_cents: number;
  fee_paid: boolean;
}

export interface WithdrawalResponse {
  allowed: boolean;
  reason: string | null;
  message: string | null;
  withdrawal_id: number | null;
}

export interface DocumentSummary {
  id: number;
  filename: string;
  uploaded_at: string | null;
  download_url: string;
}

export interface InviteStatus {
  status: "pending" | "claimed" | "used";
}

export interface InviteSummary {
  token: string;
  status: "pending" | "claimed" | "used";
  display_name: string | null;
  email: string | null;
  created_at: string | null;
}

export interface UserSummary {
  id: number;
  telegram_id: number;
  role: string;
  display_name: string;
  email: string | null;
  phone: string | null;
}
