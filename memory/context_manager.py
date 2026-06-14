from typing import Any, Optional


class ContextManager:
    def __init__(self):
        self._contexts: dict[str, dict[str, Any]] = {}

    def set(self, user_id: str, key: str, value: Any) -> None:
        if user_id not in self._contexts:
            self._contexts[user_id] = {}
        self._contexts[user_id][key] = value

    def get(self, user_id: str, key: str, default: Any = None) -> Any:
        return self._contexts.get(user_id, {}).get(key, default)

    def get_all(self, user_id: str) -> dict[str, Any]:
        return self._contexts.get(user_id, {})

    def update(self, user_id: str, data: dict[str, Any]) -> None:
        if user_id not in self._contexts:
            self._contexts[user_id] = {}
        self._contexts[user_id].update(data)

    def delete(self, user_id: str, key: str) -> None:
        if user_id in self._contexts:
            self._contexts[user_id].pop(key, None)

    def clear(self, user_id: str) -> None:
        self._contexts.pop(user_id, None)

    def get_user_profile_context(self, user_id: str) -> dict[str, Any]:
        context = self.get_all(user_id)
        return {
            "goals": context.get("goals", []),
            "skills": context.get("skills", []),
            "projects": context.get("projects", []),
            "preferences": context.get("preferences", {}),
            "recent_topics": context.get("recent_topics", []),
        }


context_manager = ContextManager()
