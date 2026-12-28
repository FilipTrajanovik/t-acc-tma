from __future__ import annotations

import hashlib
import hmac
from dataclasses import dataclass
from urllib.parse import parse_qsl


class InvalidInitDataError(Exception):
    pass


@dataclass(frozen=True)
class TelegramInitData:
    telegram_id: int
    first_name: str
    last_name: str | None
    username: str | None


class InitDataVerifier:
    """Verifies Telegram Mini App `initData` per Telegram's WebApp auth spec."""

    def __init__(self, bot_token: str) -> None:
        self._secret_key = hmac.new(b"WebAppData", bot_token.encode(), hashlib.sha256).digest()

    def verify(self, init_data: str) -> TelegramInitData:
        pairs = dict(parse_qsl(init_data, strict_parsing=True))
        received_hash = pairs.pop("hash", None)
        if not received_hash:
            raise InvalidInitDataError("Missing hash in initData")

        data_check_string = "\n".join(f"{key}={value}" for key, value in sorted(pairs.items()))
        computed_hash = hmac.new(self._secret_key, data_check_string.encode(), hashlib.sha256).hexdigest()

        if not hmac.compare_digest(computed_hash, received_hash):
            raise InvalidInitDataError("initData signature verification failed")

        return self._parse_user(pairs.get("user", ""))

    @staticmethod
    def _parse_user(user_json: str) -> TelegramInitData:
        import json

        if not user_json:
            raise InvalidInitDataError("Missing user in initData")
        user = json.loads(user_json)
        return TelegramInitData(
            telegram_id=user["id"],
            first_name=user.get("first_name", ""),
            last_name=user.get("last_name"),
            username=user.get("username"),
        )
