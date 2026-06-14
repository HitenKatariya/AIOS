import uuid
from datetime import datetime, timezone
from typing import Any, Optional

from agents.base_agent import BaseAgent


class CustomAgent(BaseAgent):
    def __init__(self, name: str, description: str, system_prompt: str, author_id: str):
        super().__init__()
        self.name = name
        self.description = description
        self.system_prompt = system_prompt
        self.author_id = author_id
        self.agent_id = str(uuid.uuid4())
        self.created_at = datetime.now(timezone.utc).isoformat()

    def to_dict(self) -> dict[str, Any]:
        return {
            "agent_id": self.agent_id,
            "name": self.name,
            "description": self.description,
            "system_prompt": self.system_prompt[:200],
            "author_id": self.author_id,
            "created_at": self.created_at,
        }


class AgentMarketplace:
    def __init__(self):
        self._agents: dict[str, CustomAgent] = {}

    def create_agent(
        self,
        name: str,
        description: str,
        system_prompt: str,
        author_id: str,
    ) -> CustomAgent:
        agent = CustomAgent(name, description, system_prompt, author_id)
        self._agents[agent.agent_id] = agent
        return agent

    def get_agent(self, agent_id: str) -> Optional[CustomAgent]:
        return self._agents.get(agent_id)

    def list_agents(self, author_id: Optional[str] = None) -> list[dict[str, Any]]:
        agents = self._agents.values()
        if author_id:
            agents = [a for a in agents if a.author_id == author_id]
        return [a.to_dict() for a in agents]

    def delete_agent(self, agent_id: str, user_id: str) -> bool:
        agent = self._agents.get(agent_id)
        if agent and agent.author_id == user_id:
            del self._agents[agent_id]
            return True
        return False

    async def run_agent(self, agent_id: str, user_id: str, message: str) -> str:
        agent = self._agents.get(agent_id)
        if not agent:
            raise ValueError(f"Agent {agent_id} not found")
        return await agent.run(user_id, message)


marketplace = AgentMarketplace()
