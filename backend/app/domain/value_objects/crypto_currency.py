from __future__ import annotations

from enum import Enum


class CryptoCurrency(str, Enum):
    BTC = "BTC"
    ETH = "ETH"
    XRP = "XRP"
    USDT = "USDT"
