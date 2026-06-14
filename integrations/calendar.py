from datetime import datetime, timezone
from typing import Any, Optional

from googleapiclient.errors import HttpError

from integrations.google_oauth import (
    exchange_code_for_token,
    get_google_service,
    is_authenticated,
    save_token,
)


class CalendarIntegration:
    def __init__(self, user_id: str):
        self.user_id = user_id
        self._service = None

    def handle_callback(self, code: str) -> dict[str, Any]:
        creds = exchange_code_for_token(code, service="calendar")
        save_token(self.user_id, "calendar", creds)
        return {"status": "connected", "service": "calendar"}

    def _get_service(self):
        if self._service:
            return self._service
        self._service = get_google_service(
            "calendar", self.user_id,
            api_name="calendar", api_version="v3",
        )
        return self._service

    def list_events(
        self,
        max_results: int = 20,
        time_min: Optional[str] = None,
        time_max: Optional[str] = None,
        calendar_id: str = "primary",
    ) -> list[dict[str, Any]]:
        service = self._get_service()
        try:
            now = datetime.now(timezone.utc).isoformat()
            events_result = (
                service.events()
                .list(
                    calendarId=calendar_id,
                    timeMin=time_min or now,
                    timeMax=time_max,
                    maxResults=max_results,
                    singleEvents=True,
                    orderBy="startTime",
                )
                .execute()
            )
            return [
                {
                    "id": e.get("id"),
                    "summary": e.get("summary", ""),
                    "description": e.get("description", ""),
                    "location": e.get("location", ""),
                    "start": e["start"].get("dateTime", e["start"].get("date")),
                    "end": e["end"].get("dateTime", e["end"].get("date")),
                    "attendees": [a.get("email") for a in e.get("attendees", [])],
                    "status": e.get("status"),
                    "html_link": e.get("htmlLink"),
                    "created_at": e.get("created"),
                }
                for e in events_result.get("items", [])
            ]
        except HttpError as e:
            return [{"error": str(e)}]

    def create_event(
        self,
        summary: str,
        start_time: str,
        end_time: str,
        description: str = "",
        location: str = "",
        timezone: str = "UTC",
        attendees: Optional[list[str]] = None,
        calendar_id: str = "primary",
    ) -> dict[str, Any]:
        service = self._get_service()
        try:
            event = {
                "summary": summary,
                "location": location,
                "description": description,
                "start": {
                    "dateTime": start_time,
                    "timeZone": timezone,
                },
                "end": {
                    "dateTime": end_time,
                    "timeZone": timezone,
                },
            }
            if attendees:
                event["attendees"] = [{"email": a} for a in attendees]

            created = service.events().insert(calendarId=calendar_id, body=event).execute()
            return {
                "id": created.get("id"),
                "summary": created.get("summary"),
                "start": created["start"].get("dateTime", created["start"].get("date")),
                "end": created["end"].get("dateTime", created["end"].get("date")),
                "html_link": created.get("htmlLink"),
                "status": "created",
            }
        except HttpError as e:
            return {"error": str(e)}

    def update_event(
        self,
        event_id: str,
        summary: Optional[str] = None,
        start_time: Optional[str] = None,
        end_time: Optional[str] = None,
        description: Optional[str] = None,
        calendar_id: str = "primary",
    ) -> dict[str, Any]:
        service = self._get_service()
        try:
            event = service.events().get(calendarId=calendar_id, eventId=event_id).execute()
            if summary:
                event["summary"] = summary
            if description is not None:
                event["description"] = description
            if start_time:
                event["start"]["dateTime"] = start_time
            if end_time:
                event["end"]["dateTime"] = end_time

            updated = service.events().update(calendarId=calendar_id, eventId=event_id, body=event).execute()
            return {
                "id": updated.get("id"),
                "summary": updated.get("summary"),
                "start": updated["start"].get("dateTime", updated["start"].get("date")),
                "end": updated["end"].get("dateTime", updated["end"].get("date")),
                "status": "updated",
            }
        except HttpError as e:
            return {"error": str(e)}

    def delete_event(self, event_id: str, calendar_id: str = "primary") -> dict[str, Any]:
        service = self._get_service()
        try:
            service.events().delete(calendarId=calendar_id, eventId=event_id).execute()
            return {"status": "deleted", "event_id": event_id}
        except HttpError as e:
            return {"error": str(e)}

    def is_authenticated(self) -> bool:
        return is_authenticated(self.user_id, "calendar")

    def list_calendars(self) -> list[dict[str, Any]]:
        service = self._get_service()
        try:
            result = service.calendarList().list().execute()
            return [
                {
                    "id": c["id"],
                    "summary": c.get("summary", ""),
                    "description": c.get("description", ""),
                    "primary": c.get("primary", False),
                }
                for c in result.get("items", [])
            ]
        except HttpError as e:
            return [{"error": str(e)}]
