import os
import time
from collections import defaultdict
from datetime import datetime, timezone
from typing import Any, Optional

from memory.context_manager import context_manager
from memory.memory_engine import memory_engine


class AnalyticsTracker:
    def __init__(self):
        self._event_counts: dict[str, int] = defaultdict(int)
        self._agent_usage: dict[str, int] = defaultdict(int)
        self._response_times: list[dict[str, Any]] = []
        self._activities: list[dict[str, Any]] = []

    def track_event(self, event_type: str, user_id: str = "") -> None:
        self._event_counts[f"{event_type}:{user_id}"] += 1

    def track_agent_usage(self, agent_name: str) -> None:
        self._agent_usage[agent_name] += 1

    def track_response_time(self, endpoint: str, duration_ms: float) -> None:
        self._response_times.append({
            "endpoint": endpoint,
            "duration_ms": round(duration_ms, 2),
            "timestamp": datetime.now(timezone.utc).isoformat(),
        })
        if len(self._response_times) > 1000:
            self._response_times = self._response_times[-1000:]

    def add_activity(self, user_id: str, action: str, details: str = "") -> None:
        self._activities.append({
            "user_id": user_id,
            "action": action,
            "details": details,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        })
        if len(self._activities) > 500:
            self._activities = self._activities[-500:]

    def get_dashboard(self, user_id: str) -> dict[str, Any]:
        context = context_manager.get_all(user_id)
        memory = memory_engine.get_conversation_context(user_id)

        user_events = {
            k.split(":")[0]: v
            for k, v in self._event_counts.items()
            if k.endswith(f":{user_id}") or k.endswith(":")
        }

        recent = [
            a for a in self._activities[-20:]
            if a["user_id"] == user_id
        ]

        return {
            "user_context": {
                "goals": context.get("goals", []),
                "skills": context.get("skills", []),
                "projects": context.get("projects", []),
                "preferences": context.get("preferences", {}),
            },
            "memory": {
                "recent_conversations": len(memory.get("recent_conversation", [])),
                "has_profile": bool(memory.get("user_profile", {})),
            },
            "recent_activities": recent,
        }

    def get_analytics(self) -> dict[str, Any]:
        avg_response_time = 0.0
        if self._response_times:
            avg_response_time = sum(
                r["duration_ms"] for r in self._response_times
            ) / len(self._response_times)

        return {
            "total_events": sum(self._event_counts.values()),
            "event_breakdown": dict(self._event_counts),
            "agent_usage": dict(self._agent_usage),
            "avg_response_time_ms": round(avg_response_time, 2),
            "total_requests_tracked": len(self._response_times),
        }


analytics = AnalyticsTracker()
