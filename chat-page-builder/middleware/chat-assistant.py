"""Middleware for chat-assistant.

The chat app sends a message, conversation ID and selected page ID over the
assistant-chat connector, and connic sets context["end_user"] from the
signed-in visitor. The session key joins both, so a conversation ID alone
never opens someone else's history. The model gets the message with a short
note on who is signed in and today's date, for periods like "last month".
"""

from datetime import datetime, timezone
from typing import Any
from uuid import UUID

from connic import StopProcessing


async def before(content: dict[str, Any], context: dict[str, Any]) -> dict[str, Any]:
    user = context.get("end_user") or {}
    payload = context.get("payload")
    payload = payload if isinstance(payload, dict) else {}
    message = payload.get("message")
    conversation = payload.get("conversation_id")
    if not user.get("id") or not isinstance(message, str) or not isinstance(conversation, str) or not conversation:
        raise StopProcessing("Open this assistant through the chat app.")

    context["conversation_key"] = f"{user['id']}:{conversation}"
    selected = payload.get("selected_instance")
    try:
        page = str(UUID(selected)) if isinstance(selected, str) else "none"
    except ValueError:
        page = "none"
    who = user.get("name") or user.get("email") or "a visitor"
    today = datetime.now(timezone.utc).strftime("%A, %d %B %Y")
    note = f"[Visitor: {who}. Today is {today}. Selected instance: {page}.]"
    content["parts"] = [{"text": note}, {"text": message}]
    return content
