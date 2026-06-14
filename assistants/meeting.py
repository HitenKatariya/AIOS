import uuid
from datetime import datetime, timezone
from typing import Any, Optional

from backend.llm import get_llm


class MeetingAssistant:
    def __init__(self):
        self._meetings: dict[str, dict] = {}

    async def process_transcript(
        self,
        transcript: str,
        title: str = "",
        user_id: str = "",
    ) -> dict[str, Any]:
        meeting_id = str(uuid.uuid4())
        now = datetime.now(timezone.utc).isoformat()

        llm = get_llm()
        notes = await llm.generate(
            system_prompt=(
                "You are a meeting assistant. Generate comprehensive meeting notes from the transcript. "
                "Include: summary, key discussion points, decisions made."
            ),
            user_message=f"Meeting transcript:\n\n{transcript}",
            max_tokens=1500,
        )

        action_items_raw = await llm.generate(
            system_prompt=(
                "You are a meeting assistant. Extract action items from the transcript. "
                "Return each action item as a numbered list with: task, assignee (if mentioned), deadline (if mentioned)."
            ),
            user_message=f"Meeting transcript:\n\n{transcript}",
            max_tokens=1000,
        )

        action_items = [
            line.strip().lstrip("0123456789.-) ")
            for line in action_items_raw.split("\n")
            if line.strip() and any(c.isdigit() for c in line[:3])
        ] or [action_items_raw.strip()]

        meeting = {
            "meeting_id": meeting_id,
            "title": title or "Untitled Meeting",
            "user_id": user_id,
            "transcript": transcript,
            "notes": notes,
            "action_items": action_items,
            "created_at": now,
            "status": "processed",
        }

        self._meetings[meeting_id] = meeting
        return meeting

    def get_meeting(self, meeting_id: str) -> Optional[dict[str, Any]]:
        return self._meetings.get(meeting_id)

    def list_meetings(self, user_id: Optional[str] = None) -> list[dict[str, Any]]:
        meetings = self._meetings.values()
        if user_id:
            meetings = [m for m in meetings if m["user_id"] == user_id]
        return [
            {
                "meeting_id": m["meeting_id"],
                "title": m["title"],
                "created_at": m["created_at"],
                "status": m["status"],
                "action_item_count": len(m.get("action_items", [])),
            }
            for m in meetings
        ]


meeting_assistant = MeetingAssistant()
