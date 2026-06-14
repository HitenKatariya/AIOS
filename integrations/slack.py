import os
from typing import Any, Optional

from backend.config import get_settings

settings = get_settings()


class SlackIntegration:
    def __init__(self):
        self._client = None

    def _get_client(self):
        if self._client:
            return self._client
        if not settings.slack_bot_token:
            raise PermissionError("Slack bot token not configured. Set SLACK_BOT_TOKEN in .env")
        from slack_sdk import WebClient
        self._client = WebClient(token=settings.slack_bot_token)
        return self._client

    def post_message(self, channel: str, text: str) -> dict[str, Any]:
        client = self._get_client()
        try:
            response = client.chat_postMessage(channel=channel, text=text)
            return {
                "ok": response["ok"],
                "channel": response.get("channel"),
                "ts": response.get("ts"),
                "message": response.get("message", {}).get("text", ""),
            }
        except Exception as e:
            return {"error": str(e)}

    def post_rich_message(self, channel: str, text: str, blocks: list[dict]) -> dict[str, Any]:
        client = self._get_client()
        try:
            response = client.chat_postMessage(channel=channel, text=text, blocks=blocks)
            return {
                "ok": response["ok"],
                "channel": response.get("channel"),
                "ts": response.get("ts"),
            }
        except Exception as e:
            return {"error": str(e)}

    def list_channels(self, exclude_archived: bool = True, limit: int = 100) -> list[dict[str, Any]]:
        client = self._get_client()
        try:
            response = client.conversations_list(exclude_archived=exclude_archived, limit=limit)
            return [
                {
                    "id": c["id"],
                    "name": c.get("name"),
                    "topic": c.get("topic", {}).get("value", ""),
                    "purpose": c.get("purpose", {}).get("value", ""),
                    "member_count": c.get("num_members", 0),
                    "is_private": c.get("is_private", False),
                }
                for c in response.get("channels", [])
            ]
        except Exception as e:
            return [{"error": str(e)}]

    def get_channel_history(self, channel: str, limit: int = 20) -> list[dict[str, Any]]:
        client = self._get_client()
        try:
            response = client.conversations_history(channel=channel, limit=limit)
            return [
                {
                    "ts": m.get("ts"),
                    "user": m.get("user", ""),
                    "text": m.get("text", ""),
                    "type": m.get("type"),
                    "subtype": m.get("subtype", ""),
                }
                for m in response.get("messages", [])
            ]
        except Exception as e:
            return [{"error": str(e)}]

    def send_dm(self, user: str, text: str) -> dict[str, Any]:
        client = self._get_client()
        try:
            response = client.conversations_open(users=user)
            channel_id = response["channel"]["id"]
            return self.post_message(channel_id, text)
        except Exception as e:
            return {"error": str(e)}

    def add_reaction(self, channel: str, timestamp: str, reaction: str) -> dict[str, Any]:
        client = self._get_client()
        try:
            response = client.reactions_add(channel=channel, timestamp=timestamp, name=reaction)
            return {"ok": response["ok"]}
        except Exception as e:
            return {"error": str(e)}

    def is_configured(self) -> bool:
        return bool(settings.slack_bot_token)


slack_integration = SlackIntegration()
