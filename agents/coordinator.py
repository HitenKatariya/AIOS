import json
import re
from typing import Any

from backend.llm import get_llm
from memory.memory_engine import memory_engine
from rag.embedding import embedding_provider

from agents.research_agent import research_agent
from agents.coding_agent import coding_agent
from agents.career_agent import career_agent
from agents.content_agent import content_agent
from agents.resume_agent import resume_agent

AGENT_REGISTRY: dict[str, Any] = {
    "research": research_agent,
    "coding": coding_agent,
    "career": career_agent,
    "content": content_agent,
    "resume": resume_agent,
}

AGENT_DESCRIPTIONS = "\n".join(
    f"- {name}: {agent.description}"
    for name, agent in AGENT_REGISTRY.items()
)

PIPELINE_DESCRIPTION = (
    "You are an AI Pipeline Coordinator for a multi-agent system.\n\n"
    f"Available agents:\n{AGENT_DESCRIPTIONS}\n\n"
    "Your task: classify the user query into one or more agent categories.\n"
    "Respond with ONLY a valid JSON array of agent names, e.g. [\"research\"] or [\"coding\", \"research\"].\n"
    "If the query doesn't fit any agent, respond with [\"general\"]."
)


class CoordinatorAgent:
    async def step_intent_detection(self, message: str) -> list[str]:
        raw = await get_llm().generate(
            system_prompt=PIPELINE_DESCRIPTION,
            user_message=message,
            temperature=0.1,
            max_tokens=200,
        )
        match = re.search(r"\[.*?\]", raw, re.DOTALL)
        if match:
            try:
                intents = json.loads(match.group())
                return [i for i in intents if i in AGENT_REGISTRY] or ["general"]
            except json.JSONDecodeError:
                pass
        return ["general"]

    async def step_retrieve_context(self, user_id: str, message: str) -> str:
        query_embedding = embedding_provider.embed_query(message)
        memories = memory_engine.recall_relevant(user_id, query_embedding, k=3)
        return "\n".join(m["document"] for m in memories)

    async def step_rag_search(self, user_id: str, message: str, context: str) -> str:
        from rag.retriever import rag_retriever
        results = rag_retriever.retrieve(query=message, user_id=user_id, k=3)
        knowledge = "\n".join(r["document"] for r in results)
        return f"{context}\n{knowledge}" if knowledge else context

    async def step_action_decision(
        self, agent_names: list[str], response: str
    ) -> dict[str, Any]:
        actions = []
        if any(a in agent_names for a in ("career", "resume")):
            actions.append({"type": "update_context", "reason": "Career/resume query processed"})
        actions.append({"type": "store_short_term_memory", "reason": "Conversation turn logged"})

        return {
            "actions_taken": actions,
            "requires_follow_up": False,
        }

    async def route(self, user_id: str, message: str) -> dict[str, Any]:
        from memory.memory_engine import memory_engine as mem

        intent_agents = await self.step_intent_detection(message)
        context = await self.step_retrieve_context(user_id, message)
        rag_context = await self.step_rag_search(user_id, message, context)

        # Build semantic memory list for profile builder
        from rag.embedding import embedding_provider
        q_emb = embedding_provider.embed_query(message)
        semantic_mems = mem.recall_relevant(user_id, q_emb, k=5)
        full_context = mem.build_full_context(user_id, semantic_mems)

        if "general" in intent_agents:
            # Auto-trigger live web search for time-sensitive queries
            live_web_ctx = ""
            try:
                from tools.web_search import smart_research, _is_paper_query, _is_job_query, _extract_year
                needs_live = (
                    _is_paper_query(message)
                    or _is_job_query(message)
                    or _extract_year(message) is not None
                    or any(kw in message.lower() for kw in [
                        # Time-sensitive
                        "latest", "recent", "current", "new", "today", "now",
                        "2024", "2025", "2026", "this year", "this month",
                        "state of the art", "sota", "trending", "news",
                        # Jobs / career
                        "internship", "intern", "job", "jobs", "hiring", "opening",
                        "vacancy", "placement", "fresher", "apply", "salary",
                        # Research
                        "find", "search", "look up", "show me", "list", "give me",
                        "what is", "who is", "how much", "price", "cost",
                        # Products / companies
                        "startup", "company", "company", "product", "tool", "software",
                        "framework", "library", "release", "launch", "update",
                        # Events / places
                        "event", "conference", "meetup", "hackathon",
                        "in surat", "in mumbai", "in india", "in us", "in uk",
                    ])
                )
                if needs_live:
                    live_web_ctx = await smart_research(message, max_results=10)
            except Exception:
                pass

            combined = "\n\n".join(filter(None, [live_web_ctx, full_context]))
            response = await get_llm().generate(
                system_prompt=(
                    "You are AI OS, an autonomous personal and business operating system assistant. "
                    "You have access to the user's complete profile, conversation history, knowledge base, "
                    "and LIVE real-time web search results — all provided in the context below.\n\n"
                    "IMPORTANT RULES:\n"
                    "- When the context includes '## Live' sections, use those results as your PRIMARY source.\n"
                    "- For internship/job listings, show the actual listings with clickable links.\n"
                    "- For paper lists, include every real link from the search results.\n"
                    "- NEVER say you don't have real-time access — the live results ARE real-time.\n"
                    "- When the user asks 'who am I' or similar, use the User Profile section.\n"
                    "- Always refer to the user by their name/username if known.\n"
                    "- Never mention other users or their data."
                ),
                user_message=message,
                context=combined,
                max_tokens=2048,
            )


            action_result = await self.step_action_decision(["general"], response)
            return {
                "response": response,
                "agents_used": ["general"],
                "intents_detected": intent_agents,
                "pipeline": {
                    "intent_detection": intent_agents,
                    "context_retrieved": bool(context),
                    "rag_used": bool(rag_context),
                    "actions": action_result["actions_taken"],
                },
            }

        agent_responses: dict[str, str] = {}
        for name in intent_agents:
            agent = AGENT_REGISTRY[name]
            # Pass full context (profile + history + RAG) to each agent
            agent_responses[name] = await agent.run(user_id, message, full_context)

        if len(agent_responses) == 1:
            response = list(agent_responses.values())[0]
        else:
            combined = "\n\n".join(
                f"[{name.upper()} AGENT]:\n{resp}"
                for name, resp in agent_responses.items()
            )
            response = await get_llm().generate(
                system_prompt=(
                    "You are a coordinator. Synthesize the responses from multiple specialist agents "
                    "into a single coherent answer for the user. "
                    "Do NOT add any information not present in the agent responses. "
                    "Never mention other users or their data."
                ),
                user_message=f"User query: {message}\n\nAgent responses:\n{combined}",
            )

        action_result = await self.step_action_decision(intent_agents, response)

        return {
            "response": response,
            "agents_used": list(agent_responses.keys()),
            "intents_detected": intent_agents,
            "pipeline": {
                "intent_detection": intent_agents,
                "agent_selection": list(agent_responses.keys()),
                "context_retrieved": bool(context),
                "rag_used": bool(rag_context),
                "actions": action_result["actions_taken"],
            },
        }


coordinator = CoordinatorAgent()
