from pydantic import BaseModel


class ClientSummaryResponse(BaseModel):
    id: int
    display_name: str
    balance_cents: int
    currency: str
    fee_cents: int
    fee_paid: bool


class SetBalanceRequest(BaseModel):
    balance_cents: int
    currency: str = "EUR"


class SetFeeRequest(BaseModel):
    fee_cents: int
    currency: str = "EUR"
    paid: bool


class WithdrawalRequest(BaseModel):
    amount_cents: int
    currency: str = "EUR"


class WithdrawalResponse(BaseModel):
    allowed: bool
    reason: str | None
    message: str | None
    withdrawal_id: int | None
