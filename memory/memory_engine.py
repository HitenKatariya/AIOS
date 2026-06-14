"""
Memory Engine — AI OS
Handles short-term (persisted to disk), long-term (ChromaDB vector),
semantic, episodic memory, AND automatic user-profile extraction.
"""
import json
import os
import threading
from datetime import datetime, timezone
from typing import Any, Optional

from memory.context_manager import context_manager
from memory.vector_store import VectorStore

# ─── Persistence path ────────────────────────────────────────────────────────
_DATA_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data"
)
os.makedirs(_DATA_DIR, exist_ok=True)

_SHORT_TERM_PATH = os.path.join(_DATA_DIR, "short_term_memory.json")
_PROFILE_PATH = os.path.join(_DATA_DIR, "user_profiles.json")
_lock = threading.Lock()


def _load_json(path: str, default: Any) -> Any:
    try:
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
    except Exception:
        pass
    return default


def _save_json(path: str, data: Any) -> None:
    try:
        with _lock:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
    except Exception:
        pass


class MemoryEngine:
    def __init__(self, vector_store: Optional[VectorStore] = None):
        self.vector_store = vector_store or VectorStore("aios_memory")
        # Load persisted short-term memory from disk
        self.short_term: dict[str, list[dict[str, Any]]] = _load_json(
            _SHORT_TERM_PATH, {}
        )
        # Load persisted user profiles from disk
        self._profiles: dict[str, dict[str, Any]] = _load_json(_PROFILE_PATH, {})

    # ── Short-Term Memory (RAM + disk) ────────────────────────────────────────

    def store_short_term(self, user_id: str, entry: dict[str, Any]) -> None:
        if user_id not in self.short_term:
            self.short_term[user_id] = []
        entry["timestamp"] = datetime.now(timezone.utc).isoformat()
        self.short_term[user_id].append(entry)
        # Keep last 100 turns
        if len(self.short_term[user_id]) > 100:
            self.short_term[user_id] = self.short_term[user_id][-100:]
        _save_json(_SHORT_TERM_PATH, self.short_term)

    def get_short_term(self, user_id: str, limit: int = 20) -> list[dict[str, Any]]:
        return self.short_term.get(user_id, [])[-limit:]

    def get_conversation_history_text(self, user_id: str, limit: int = 10) -> str:
        """Return recent conversation as a readable text block for LLM context."""
        turns = self.get_short_term(user_id, limit=limit)
        if not turns:
            return ""
        lines = ["=== Recent Conversation History ==="]
        for t in turns:
            role = t.get("role", "user").upper()
            content = t.get("content", "")
            lines.append(f"{role}: {content}")
        return "\n".join(lines)

    # ── User Profile (persisted) ───────────────────────────────────────────────

    def get_user_profile(self, user_id: str) -> dict[str, Any]:
        return self._profiles.get(user_id, {
            "name": "",
            "username": "",
            "email": "",
            "location": "",
            "occupation": "",
            "skills": [],
            "goals": [],
            "projects": [],
            "education": [],
            "preferences": {},
            "notes": [],
            "facts": [],
        })

    def update_user_profile(self, user_id: str, updates: dict[str, Any]) -> None:
        if user_id not in self._profiles:
            self._profiles[user_id] = self.get_user_profile(user_id)
        profile = self._profiles[user_id]
        for key, value in updates.items():
            if isinstance(value, list) and isinstance(profile.get(key), list):
                # Merge lists (avoid duplicates)
                existing = profile[key]
                for item in value:
                    if item and item not in existing:
                        existing.append(item)
            elif isinstance(value, dict) and isinstance(profile.get(key), dict):
                profile[key].update(value)
            elif value:  # Only update if value is non-empty
                profile[key] = value
        _save_json(_PROFILE_PATH, self._profiles)

    def set_user_identity(self, user_id: str, username: str, email: str) -> None:
        """Called at login to tie auth identity to profile."""
        profile = self.get_user_profile(user_id)
        changed = False
        if not profile.get("username"):
            profile["username"] = username
            changed = True
        if not profile.get("email"):
            profile["email"] = email
            changed = True
        if changed:
            if user_id not in self._profiles:
                self._profiles[user_id] = profile
            self._profiles[user_id].update(profile)
            _save_json(_PROFILE_PATH, self._profiles)

    def get_profile_text(self, user_id: str) -> str:
        """Return user profile as readable text for LLM context."""
        p = self.get_user_profile(user_id)
        lines = ["=== User Profile ==="]
        if p.get("name"):
            lines.append(f"Name: {p['name']}")
        if p.get("username"):
            lines.append(f"Username: {p['username']}")
        if p.get("email"):
            lines.append(f"Email: {p['email']}")
        if p.get("location"):
            lines.append(f"Location: {p['location']}")
        if p.get("occupation"):
            lines.append(f"Occupation/Role: {p['occupation']}")
        if p.get("education"):
            lines.append(f"Education: {', '.join(p['education'])}")
        if p.get("skills"):
            lines.append(f"Skills: {', '.join(p['skills'])}")
        if p.get("goals"):
            lines.append(f"Goals: {', '.join(p['goals'])}")
        if p.get("projects"):
            lines.append(f"Projects: {', '.join(p['projects'])}")
        if p.get("facts"):
            lines.append("Known facts about user:")
            for fact in p["facts"]:
                lines.append(f"  - {fact}")
        if len(lines) == 1:
            return ""  # Empty profile
        return "\n".join(lines)

    def extract_and_store_profile_facts(
        self, user_id: str, user_message: str, assistant_response: str
    ) -> None:
        """
        Lightweight extraction: scan the user message for self-descriptive facts
        (name, location, skills, goals, etc.) using simple keyword patterns.
        This runs synchronously and is fast — no LLM call needed.
        """
        msg = user_message.strip().lower()
        updates: dict[str, Any] = {}

        # Name patterns: "my name is X", "I am X", "I'm X"
        import re
        name_match = re.search(
            r"(?:my name is|i am called|call me|i'm)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)",
            user_message, re.IGNORECASE
        )
        if name_match:
            updates["name"] = name_match.group(1).strip()

        # Location patterns
        loc_match = re.search(
            r"(?:i(?:'m| am) from|i live in|based in|located in|from)\s+([A-Z][a-zA-Z\s,]+?)(?:\.|,|$)",
            user_message, re.IGNORECASE
        )
        if loc_match:
            updates["location"] = loc_match.group(1).strip()

        # Skills / tech stack
        skill_keywords = [
            "python", "javascript", "typescript", "react", "nextjs", "next.js",
            "node", "nodejs", "java", "c++", "c#", "rust", "go", "golang",
            "mern", "mean", "django", "fastapi", "flask", "spring",
            "machine learning", "ml", "deep learning", "ai", "aiml",
            "langchain", "pytorch", "tensorflow", "scikit-learn",
            "sql", "postgresql", "mongodb", "redis", "docker", "kubernetes",
            "aws", "gcp", "azure", "git", "github"
        ]
        found_skills = [s for s in skill_keywords if s in msg]
        if found_skills:
            updates["skills"] = found_skills

        # Goal patterns
        goal_match = re.search(
            r"(?:i want to|my goal is|i'm trying to|i need to|looking for|searching for)\s+(.+?)(?:\.|$)",
            user_message, re.IGNORECASE
        )
        if goal_match:
            goal = goal_match.group(1).strip()
            if len(goal) < 100:
                updates["goals"] = [goal]

        # Occupation / student
        occ_match = re.search(
            r"(?:i am|i'm)\s+(?:an?\s+)?([a-zA-Z\s]+?(?:student|developer|engineer|designer|researcher|analyst|intern))",
            user_message, re.IGNORECASE
        )
        if occ_match:
            updates["occupation"] = occ_match.group(1).strip()

        # Education
        edu_match = re.search(
            r"(?:studying|student of|enrolled in|pursuing)\s+([A-Z][a-zA-Z\s&]+?)(?:\.|,|$)",
            user_message, re.IGNORECASE
        )
        if edu_match:
            updates["education"] = [edu_match.group(1).strip()]

        # Store any discovered facts
        if updates:
            self.update_user_profile(user_id, updates)

        # Also store important self-referential messages as "facts"
        self_ref_patterns = [
            r"i (?:am|'m|work|study|live|use|know|prefer|like|have)",
            r"my (?:name|goal|skill|project|experience|background)",
        ]
        is_self_ref = any(re.search(p, msg) for p in self_ref_patterns)
        if is_self_ref and len(user_message) < 300:
            self.update_user_profile(user_id, {"facts": [user_message.strip()]})

    # ── Long-Term / Semantic / Episodic Memory (ChromaDB) ────────────────────

    def store_long_term(
        self,
        user_id: str,
        content: str,
        embedding: list[float],
        metadata: Optional[dict[str, Any]] = None,
    ) -> str:
        metadatas = metadata or {}
        metadatas["user_id"] = user_id
        metadatas["memory_type"] = "long_term"
        ids = self.vector_store.add_vectors(
            embeddings=[embedding],
            documents=[content],
            metadatas=[metadatas],
        )
        return ids[0]

    def search_long_term(
        self, user_id: str, query_embedding: list[float], k: int = 5
    ) -> list[dict[str, Any]]:
        return self.vector_store.similarity_search(
            query_embedding=query_embedding,
            k=k,
            filter={"user_id": user_id},
        )

    def store_semantic(
        self,
        user_id: str,
        content: str,
        embedding: list[float],
        metadata: Optional[dict[str, Any]] = None,
    ) -> str:
        metadatas = metadata or {}
        metadatas["user_id"] = user_id
        metadatas["memory_type"] = "semantic"
        ids = self.vector_store.add_vectors(
            embeddings=[embedding],
            documents=[content],
            metadatas=[metadatas],
        )
        return ids[0]

    def store_episodic(
        self,
        user_id: str,
        action: str,
        embedding: list[float],
        metadata: Optional[dict[str, Any]] = None,
    ) -> str:
        metadatas = metadata or {}
        metadatas["user_id"] = user_id
        metadatas["memory_type"] = "episodic"
        metadatas["action"] = action
        ids = self.vector_store.add_vectors(
            embeddings=[embedding],
            documents=[action],
            metadatas=[metadatas],
        )
        return ids[0]

    def recall_relevant(
        self, user_id: str, query_embedding: list[float], k: int = 10
    ) -> list[dict[str, Any]]:
        return self.vector_store.similarity_search(
            query_embedding=query_embedding,
            k=k,
            filter={"user_id": user_id},
        )

    def get_conversation_context(self, user_id: str) -> dict[str, Any]:
        recent = self.get_short_term(user_id, limit=5)
        profile = context_manager.get_user_profile_context(user_id)
        return {
            "recent_conversation": recent,
            "user_profile": profile,
        }

    def build_full_context(self, user_id: str, semantic_memories: list[dict]) -> str:
        """
        Build the full context string to inject into every LLM call.
        Includes: user profile + recent conversation history + semantic memories.
        """
        parts = []

        # 1. User profile
        profile_text = self.get_profile_text(user_id)
        if profile_text:
            parts.append(profile_text)

        # 2. Semantic / RAG memories
        if semantic_memories:
            mem_lines = ["=== Relevant Memory & Knowledge ==="]
            for m in semantic_memories:
                mem_lines.append(m["document"])
            parts.append("\n".join(mem_lines))

        # 3. Recent conversation history
        history = self.get_conversation_history_text(user_id, limit=15)
        if history:
            parts.append(history)

        return "\n\n".join(parts)


memory_engine = MemoryEngine()
