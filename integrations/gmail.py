import base64
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from typing import Any, Optional

from googleapiclient.errors import HttpError

from integrations.google_oauth import (
    exchange_code_for_token,
    get_google_service,
    is_authenticated,
    save_token,
)


class GmailIntegration:
    def __init__(self, user_id: str):
        self.user_id = user_id
        self._service = None

    def handle_callback(self, code: str) -> dict[str, Any]:
        creds = exchange_code_for_token(code, service="gmail")
        save_token(self.user_id, "gmail", creds)
        return {"email": "authenticated", "status": "connected"}

    def _get_service(self):
        if self._service:
            return self._service
        self._service = get_google_service(
            "gmail", self.user_id,
            api_name="gmail", api_version="v1",
        )
        return self._service

    def list_messages(self, max_results: int = 20, query: str = "") -> list[dict[str, Any]]:
        service = self._get_service()
        try:
            result = (
                service.users()
                .messages()
                .list(userId="me", maxResults=max_results, q=query)
                .execute()
            )
            messages = result.get("messages", [])
            items = []
            for msg in messages:
                item = self._get_message_summary(msg["id"])
                if item:
                    items.append(item)
            return items
        except HttpError as e:
            return [{"error": str(e)}]

    def _get_message_summary(self, msg_id: str) -> Optional[dict[str, Any]]:
        service = self._get_service()
        try:
            msg = (
                service.users()
                .messages()
                .get(userId="me", id=msg_id, format="metadata")
                .execute()
            )
            headers = {h["name"]: h["value"] for h in msg.get("payload", {}).get("headers", [])}
            return {
                "id": msg_id,
                "thread_id": msg.get("threadId"),
                "from": headers.get("From", ""),
                "to": headers.get("To", ""),
                "subject": headers.get("Subject", ""),
                "date": headers.get("Date", ""),
                "snippet": msg.get("snippet", ""),
                "label_ids": msg.get("labelIds", []),
            }
        except HttpError:
            return None

    def get_message(self, msg_id: str) -> dict[str, Any]:
        service = self._get_service()
        try:
            msg = (
                service.users()
                .messages()
                .get(userId="me", id=msg_id, format="full")
                .execute()
            )
            payload = msg.get("payload", {})
            headers = {h["name"]: h["value"] for h in payload.get("headers", [])}
            body = self._extract_body(payload)
            return {
                "id": msg_id,
                "thread_id": msg.get("threadId"),
                "from": headers.get("From", ""),
                "to": headers.get("To", ""),
                "subject": headers.get("Subject", ""),
                "date": headers.get("Date", ""),
                "body": body,
                "label_ids": msg.get("labelIds", []),
            }
        except HttpError as e:
            return {"error": str(e)}

    def _extract_body(self, payload: dict) -> str:
        if "parts" in payload:
            for part in payload["parts"]:
                if part["mimeType"] == "text/plain" and "data" in part.get("body", {}):
                    return base64.urlsafe_b64decode(part["body"]["data"]).decode("utf-8", errors="replace")
                if "parts" in part:
                    return self._extract_body(part)
        if "data" in payload.get("body", {}):
            return base64.urlsafe_b64decode(payload["body"]["data"]).decode("utf-8", errors="replace")
        return ""

    def send_message(self, to: str, subject: str, body_text: str) -> dict[str, Any]:
        service = self._get_service()
        try:
            message = MIMEText(body_text)
            message["To"] = to
            message["Subject"] = subject
            raw = base64.urlsafe_b64encode(message.as_bytes()).decode("utf-8")
            sent = (
                service.users()
                .messages()
                .send(userId="me", body={"raw": raw})
                .execute()
            )
            return {"id": sent["id"], "status": "sent", "to": to, "subject": subject}
        except HttpError as e:
            return {"error": str(e)}

    def send_html_message(self, to: str, subject: str, html: str) -> dict[str, Any]:
        service = self._get_service()
        try:
            message = MIMEMultipart("alternative")
            message["To"] = to
            message["Subject"] = subject
            message.attach(MIMEText(html, "html"))
            raw = base64.urlsafe_b64encode(message.as_bytes()).decode("utf-8")
            sent = (
                service.users()
                .messages()
                .send(userId="me", body={"raw": raw})
                .execute()
            )
            return {"id": sent["id"], "status": "sent", "to": to, "subject": subject}
        except HttpError as e:
            return {"error": str(e)}

    def search_messages(self, query: str, max_results: int = 20) -> list[dict[str, Any]]:
        return self.list_messages(max_results=max_results, query=query)

    def is_authenticated(self) -> bool:
        return is_authenticated(self.user_id, "gmail")
