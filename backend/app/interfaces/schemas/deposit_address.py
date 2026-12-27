from pydantic import BaseModel

from app.domain.value_objects.crypto_currency import CryptoCurrency


class DepositAddressResponse(BaseModel):
    currency: CryptoCurrency
    address: str


class SetDepositAddressRequest(BaseModel):
    address: str
