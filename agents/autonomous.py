import uuid
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Optional

from backend.llm import get_llm
from memory.context_manager import context_manager
from memory.memory_engine import memory_engine
from rag.embedding import embedding_provider
from rag.retriever import rag_retriever
from agents.coordinator import coordinator


class GoalStatus(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"


class TaskStatus(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"


class AutonomousTask:
    def __init__(self, description: str, agent: str = "general", params: Optional[dict] = None):
        self.id = str(uuid.uuid4())
        self.description = description
        self.agent = agent
        self.params = params or {}
        self.status = TaskStatus.PENDING
        self.result: Optional[str] = None
        self.error: Optional[str] = None
        self.created_at = datetime.now(timezone.utc).isoformat()
        self.completed_at: Optional[str] = None

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "description": self.description,
            "agent": self.agent,
            "status": self.status.value,
            "result": self.result,
            "error": self.error,
            "created_at": self.created_at,
            "completed_at": self.completed_at,
        }


class AutonomousGoal:
    def __init__(self, user_id: str, goal: str):
        self.id = str(uuid.uuid4())
        self.user_id = user_id
        self.goal = goal
        self.status = GoalStatus.PENDING
        self.tasks: list[AutonomousTask] = []
        self.plan: Optional[str] = None
        self.final_result: Optional[str] = None
        self.error: Optional[str] = None
        self.created_at = datetime.now(timezone.utc).isoformat()
        self.completed_at: Optional[str] = None

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "user_id": self.user_id,
            "goal": self.goal,
            "status": self.status.value,
            "plan": self.plan,
            "tasks": [t.to_dict() for t in self.tasks],
            "final_result": self.final_result,
            "error": self.error,
            "created_at": self.created_at,
            "completed_at": self.completed_at,
        }


class AutonomousAgent:
    def __init__(self):
        self.goals: dict[str, AutonomousGoal] = {}

    async def create_goal(self, user_id: str, goal: str) -> AutonomousGoal:
        g = AutonomousGoal(user_id, goal)
        self.goals[g.id] = g
        return g

    async def plan_goal(self, goal_id: str) -> AutonomousGoal:
        g = self.goals.get(goal_id)
        if not g:
            raise ValueError(f"Goal {goal_id} not found")

        profile = context_manager.get_user_profile_context(g.user_id)
        profile_str = (
            f"Skills: {profile.get('skills', [])}, "
            f"Goals: {profile.get('goals', [])}, "
            f"Projects: {profile.get('projects', [])}"
        )

        plan_prompt = (
            f"You are an autonomous goal planner. Decompose the following goal into a step-by-step plan.\n\n"
            f"Goal: {g.goal}\n"
            f"User Profile: {profile_str}\n\n"
            f"Available agents: research, coding, career, content, resume\n\n"
            f"Return a JSON plan with an overview and an array of steps. "
            f"Each step must have: description, agent (from available agents or 'general').\n"
            f"Format: {{\"overview\": \"...\", \"steps\": [{{\"description\": \"...\", \"agent\": \"...\"}}]}}"
        )

        raw = await get_llm().generate(
            system_prompt="You are an autonomous goal planner. Output only valid JSON.",
            user_message=plan_prompt,
            temperature=0.2,
            max_tokens=1500,
        )

        import re, json
        match = re.search(r"\{.*\}", raw, re.DOTALL)
        if match:
            try:
                plan_data = json.loads(match.group())
                g.plan = plan_data.get("overview", raw[:500])
                steps = plan_data.get("steps", [])
                for step in steps:
                    g.tasks.append(AutonomousTask(
                        description=step.get("description", "Unknown step"),
                        agent=step.get("agent", "general"),
                        params=step.get("params", {}),
                    ))
            except json.JSONDecodeError:
                g.plan = raw[:500]
                g.tasks.append(AutonomousTask(description=raw[:200], agent="general"))
        else:
            g.plan = raw[:500]
            g.tasks.append(AutonomousTask(description=raw[:200], agent="general"))

        g.status = GoalStatus.IN_PROGRESS
        return g

    async def execute_goal(self, goal_id: str) -> AutonomousGoal:
        g = self.goals.get(goal_id)
        if not g:
            raise ValueError(f"Goal {goal_id} not found")

        for task in g.tasks:
            if task.status != TaskStatus.PENDING:
                continue
            task.status = TaskStatus.IN_PROGRESS
            try:
                result = await coordinator.route(g.user_id, task.description)
                task.result = result.get("response", str(result))
                task.status = TaskStatus.COMPLETED
            except Exception as e:
                task.error = str(e)
                task.status = TaskStatus.FAILED
            task.completed_at = datetime.now(timezone.utc).isoformat()

            memory_engine.store_short_term(g.user_id, {
                "role": "system",
                "content": f"[Autonomous Task] Goal: {g.goal[:50]}... Task: {task.description[:50]}... Status: {task.status.value}",
                "goal_id": goal_id,
                "task_id": task.id,
            })

        completed = all(t.status == TaskStatus.COMPLETED for t in g.tasks)
        any_failed = any(t.status == TaskStatus.FAILED for t in g.tasks)

        if completed:
            summary_prompt = (
                f"Summarize the results of the following autonomous goal execution.\n\n"
                f"Goal: {g.goal}\n\n"
                f"Tasks and results:\n" +
                "\n".join(f"- {t.description}: {t.result}" for t in g.tasks if t.result)
            )
            g.final_result = await get_llm().generate(
                system_prompt="You are an autonomous agent reporting on goal completion.",
                user_message=summary_prompt,
                max_tokens=1000,
            )
            g.status = GoalStatus.COMPLETED
        elif any_failed:
            g.status = GoalStatus.FAILED
            g.error = "Some tasks failed during execution"

        g.completed_at = datetime.now(timezone.utc).isoformat()
        return g

    def get_goal(self, goal_id: str) -> Optional[AutonomousGoal]:
        return self.goals.get(goal_id)

    def list_goals(self, user_id: Optional[str] = None) -> list[AutonomousGoal]:
        if user_id:
            return [g for g in self.goals.values() if g.user_id == user_id]
        return list(self.goals.values())


autonomous_agent = AutonomousAgent()
