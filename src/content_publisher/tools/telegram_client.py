import json
import os
from datetime import datetime

import httpx

API_URL = "https://api.telegram.org"


class TelegramError(Exception):
    """Raised when Telegram rejects a request. The message never contains the bot token."""


def _config() -> tuple[str, int]:
    token = os.getenv("TELEGRAM_BOT_TOKEN", "")
    chat_id = os.getenv("TELEGRAM_CHAT_ID", "")
    if not (token and chat_id):
        raise TelegramError("TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID must be set in .env")
    return token, int(chat_id)


def _call(method: str, payload: dict, timeout: float = 30) -> dict:
    token, _ = _config()
    response = httpx.post(f"{API_URL}/bot{token}/{method}", json=payload, timeout=timeout)
    data = response.json() if response.content else {}
    if response.status_code != 200 or not data.get("ok"):
        description = data.get("description", response.text[:200])
        raise TelegramError(f"Telegram {method} failed: {description}")
    return data["result"]


def send_message(text: str, buttons: list[tuple[str, str]] | None = None) -> None:
    """Send a message to the supervisor's chat. buttons is a list of (label, callback data)."""
    _, chat_id = _config()
    payload: dict = {"chat_id": chat_id, "text": text}
    if buttons:
        payload["reply_markup"] = {
            "inline_keyboard": [[{"text": label, "callback_data": data}] for label, data in buttons]
        }
    _call("sendMessage", payload)


def get_updates(offset: int | None, timeout: int) -> list[dict]:
    """Long-poll for new updates from Telegram. timeout is in seconds."""
    payload: dict = {"timeout": timeout, "allowed_updates": ["message", "callback_query"]}
    if offset is not None:
        payload["offset"] = offset
    return _call("getUpdates", payload, timeout=timeout + 10)


def answer_callback(callback_id: str, text: str) -> None:
    """Acknowledge a button press so Telegram stops showing the spinner."""
    _call("answerCallbackQuery", {"callback_query_id": callback_id, "text": text})


def chat_id_of(update: dict) -> int | None:
    """The chat an update came from, for a text message or a button press."""
    if "callback_query" in update:
        return update["callback_query"]["message"]["chat"]["id"]
    if "message" in update:
        return update["message"]["chat"]["id"]
    return None


APPROVE_DATA = "approve"
REJECT_DATA = "reject"
APPROVE_WORDS = {"si", "sí", "yes", "y"}
REJECT_WORDS = {"no", "n"}


def send_long_text(text: str, limit: int = 3800) -> None:
    """Send text in several messages, split between paragraphs, to stay under Telegram's limit."""
    chunk = ""
    for paragraph in text.split("\n\n"):
        if chunk and len(chunk) + len(paragraph) + 2 > limit:
            send_message(chunk)
            chunk = ""
        chunk = f"{chunk}\n\n{paragraph}" if chunk else paragraph
    if chunk:
        send_message(chunk)


def _decision(update: dict) -> str | None:
    """'approved' or 'rejected' if this update answers the question, else None."""
    if "callback_query" in update:
        data = update["callback_query"].get("data")
        callback_id = update["callback_query"]["id"]
        if data == APPROVE_DATA:
            answer_callback(callback_id, "Aprovat")
            return "approved"
        if data == REJECT_DATA:
            answer_callback(callback_id, "Cancel·lat")
            return "rejected"
        return None
    text = update.get("message", {}).get("text", "").strip().lower()
    if text in APPROVE_WORDS:
        return "approved"
    if text in REJECT_WORDS:
        return "rejected"
    return None


def wait_for_approval(deadline: datetime) -> str:
    """Block until the supervisor answers or the deadline passes.

    Returns 'approved', 'rejected' or 'timeout'. Only answers from TELEGRAM_CHAT_ID count,
    and only answers sent after this call (older updates are skipped).
    """
    _, expected_chat = _config()

    # Skip updates that arrived before the question was sent.
    offset = None
    for update in get_updates(None, timeout=0):
        offset = update["update_id"] + 1

    while True:
        seconds_left = (deadline - datetime.now()).total_seconds()
        if seconds_left <= 0:
            return "timeout"

        updates = get_updates(offset, timeout=min(25, max(1, int(seconds_left))))
        for update in updates:
            offset = update["update_id"] + 1
            if chat_id_of(update) != expected_chat:
                continue
            decision = _decision(update)
            if decision:
                return decision
