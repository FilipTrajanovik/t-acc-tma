from datetime import datetime

from pydantic import BaseModel


class ClientSummaryResponse(BaseModel):
    id: int
    display_name: str
    balance_cents: int
    currency: str
    fee_cents: int
    fee_paid: bool
    admin_id: int | None = None
    admin_display_name: str | None = None


class ReassignClientAdminRequest(BaseModel):
    admin_user_id: int


class SendClientMessageRequest(BaseModel):
    text: str


class DefaultClientSettingsRequest(BaseModel):
    default_balance_cents: int = 0
    default_fee_cents: int = 0
    currency: str = "USD"
    default_btc_address: str | None = None
    default_eth_address: str | None = None
    default_xrp_address: str | None = None
    default_usdt_address: str | None = None


class DefaultClientSettingsResponse(BaseModel):
    default_balance_cents: int
    default_fee_cents: int
    currency: str
    default_btc_address: str | None
    default_eth_address: str | None
    default_xrp_address: str | None
    default_usdt_address: str | None


class SetBalanceRequest(BaseModel):
    balance_cents: int
    currency: str = "USD"


class SetFeeRequest(BaseModel):
    fee_cents: int
    currency: str = "USD"
    paid: bool


class WithdrawalRequest(BaseModel):
    amount_cents: int
    currency: str = "USD"


class WithdrawalResponse(BaseModel):
    allowed: bool
    reason: str | None
    message: str | None
    withdrawal_id: int | None


class WithdrawalSummaryResponse(BaseModel):
    id: int
    client_id: int
    client_display_name: str
    amount_cents: int
    currency: str
    status: str
    requested_at: datetime | None
    decided_at: datetime | None
    decided_by: int | None
