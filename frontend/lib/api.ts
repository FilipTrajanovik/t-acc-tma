import { SESSION_STORAGE_KEY } from "./session";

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
    if (response.status === 401 && token && typeof window !== "undefined") {
      // The account behind this session no longer exists (e.g. an owner
      // deleted it) — drop the stale session and start sign-in from scratch.
      sessionStorage.removeItem(SESSION_STORAGE_KEY);
      window.location.href = "/";
    }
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

  requestWithdrawal: (token: string, amountCents: number, currency = "USD") =>
    request<WithdrawalResponse>(
      "/me/withdrawals",
      { method: "POST", body: JSON.stringify({ amount_cents: amountCents, currency }) },
      token,
    ),

  listMyDocuments: (token: string) => request<DocumentSummary[]>("/me/documents", { method: "GET" }, token),

  getAdminContact: (token: string) =>
    request<{ deep_link: string | null; message: string | null }>("/me/contact-admin", { method: "GET" }, token),

  sendAdminMessage: (token: string, text: string) =>
    request<{ status: string }>("/me/contact-admin/message", { method: "POST", body: JSON.stringify({ text }) }, token),

  createInvite: (token: string) =>
    request<{ token: string; deep_link: string }>("/admin/invites", { method: "POST" }, token),

  listMyInvites: (token: string) => request<InviteSummary[]>("/admin/invites", { method: "GET" }, token),

  listMyClients: (token: string) => request<ClientSummary[]>("/admin/clients", { method: "GET" }, token),

  listWithdrawals: (token: string) =>
    request<WithdrawalSummary[]>("/admin/withdrawals", { method: "GET" }, token),

  approveWithdrawal: (token: string, withdrawalId: number) =>
    request<WithdrawalSummary>(`/admin/withdrawals/${withdrawalId}/approve`, { method: "POST" }, token),

  rejectWithdrawal: (token: string, withdrawalId: number) =>
    request<WithdrawalSummary>(`/admin/withdrawals/${withdrawalId}/reject`, { method: "POST" }, token),

  setClientBalance: (token: string, clientId: number, balanceCents: number, currency = "USD") =>
    request<ClientSummary>(
      `/admin/clients/${clientId}/balance`,
      { method: "PUT", body: JSON.stringify({ balance_cents: balanceCents, currency }) },
      token,
    ),

  setClientFee: (token: string, clientId: number, feeCents: number, paid: boolean, currency = "USD") =>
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

  getInviteStatus: (inviteToken: string, telegramId: number) =>
    request<InviteStatus>(`/invites/${inviteToken}/status?telegram_id=${telegramId}`, { method: "GET" }),

  notifyInviteReopened: (token: string, inviteToken: string) =>
    request<{ status: string }>(`/invites/${inviteToken}/reopened`, { method: "POST" }, token),

  createAdminInvite: (token: string) =>
    request<{ token: string; deep_link: string }>("/owner/admin-invites", { method: "POST" }, token),

  claimAdminInvite: (token: string, inviteToken: string) =>
    request<{ role: string }>(`/invites/admin/${inviteToken}/claim`, { method: "POST" }, token),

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

  reassignClientAdmin: (token: string, clientId: number, adminUserId: number) =>
    request<ClientSummary>(
      `/owner/clients/${clientId}/admin`,
      { method: "PUT", body: JSON.stringify({ admin_user_id: adminUserId }) },
      token,
    ),

  listAllUsers: (token: string) => request<UserSummary[]>("/owner/users", { method: "GET" }, token),

  deleteUser: (token: string, userId: number) =>
    request<void>(`/owner/users/${userId}`, { method: "DELETE" }, token),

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

  deleteClient: (token: string, clientId: number) =>
    request<void>(`/admin/clients/${clientId}`, { method: "DELETE" }, token),

  sendClientMessage: (token: string, clientId: number, text: string) =>
    request<{ status: string }>(
      `/admin/clients/${clientId}/message`,
      { method: "POST", body: JSON.stringify({ text }) },
      token,
    ),

  listProducts: (token: string) => request<Product[]>("/shop/products", { method: "GET" }, token),

  createProduct: (token: string, name: string, priceCents: number, image: File, currency = "USD") => {
    const formData = new FormData();
    formData.append("name", name);
    formData.append("price_cents", String(priceCents));
    formData.append("currency", currency);
    formData.append("file", image);
    return request<Product>("/shop/products", { method: "POST", body: formData }, token);
  },

  updateProduct: (
    token: string,
    productId: number,
    name: string,
    priceCents: number,
    image: File | null,
    currency = "USD",
  ) => {
    const formData = new FormData();
    formData.append("name", name);
    formData.append("price_cents", String(priceCents));
    formData.append("currency", currency);
    if (image) formData.append("file", image);
    return request<Product>(`/shop/products/${productId}`, { method: "PUT", body: formData }, token);
  },

  deleteProduct: (token: string, productId: number) =>
    request<void>(`/shop/products/${productId}`, { method: "DELETE" }, token),

  getDefaultClientSettings: (token: string) =>
    request<DefaultClientSettings>("/admin/settings/defaults", { method: "GET" }, token),

  setDefaultClientSettings: (token: string, settings: DefaultClientSettings) =>
    request<DefaultClientSettings>(
      "/admin/settings/defaults",
      { method: "PUT", body: JSON.stringify(settings) },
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
  admin_id?: number | null;
  admin_display_name?: string | null;
}

export interface DefaultClientSettings {
  default_balance_cents: number;
  default_fee_cents: number;
  currency: string;
  default_btc_address: string | null;
  default_eth_address: string | null;
  default_xrp_address: string | null;
  default_usdt_address: string | null;
}

export interface WithdrawalResponse {
  allowed: boolean;
  reason: string | null;
  message: string | null;
  withdrawal_id: number | null;
}

export interface WithdrawalSummary {
  id: number;
  client_id: number;
  client_display_name: string;
  amount_cents: number;
  currency: string;
  status: "pending" | "approved" | "rejected" | "paid";
  requested_at: string | null;
  decided_at: string | null;
  decided_by: number | null;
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
  id: number;
  token: string;
  status: "pending" | "claimed" | "used";
  display_name: string | null;
  email: string | null;
  created_at: string | null;
}

export interface Product {
  id: number;
  name: string;
  image_url: string;
  price_cents: number;
  currency: string;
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
