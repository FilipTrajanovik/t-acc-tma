from __future__ import annotations

import httpx


class TelegramBotClient:
    """Thin wrapper over the Telegram Bot HTTP API for sending notifications."""

    def __init__(self, bot_token: str) -> None:
        self._base_url = f"https://api.telegram.org/bot{bot_token}"

    def send_message(self, telegram_id: int, text: str) -> None:
        httpx.post(f"{self._base_url}/sendMessage", json={"chat_id": telegram_id, "text": text}, timeout=10)
