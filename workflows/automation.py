import os
from typing import Any, Optional

from backend.config import get_settings
from backend.llm import get_llm
from memory.memory_engine import memory_engine
from rag.retriever import rag_retriever

from agents.career_agent import career_agent
from agents.research_agent import research_agent

settings = get_settings()

AUTOMATION_REGISTRY: dict[str, Any] = {}


def register_workflow(name: str):
    def decorator(func):
        AUTOMATION_REGISTRY[name] = func
        return func
    return decorator


@register_workflow("morning_job_search")
async def morning_job_search_workflow(user_id: str, params: Optional[dict] = None) -> dict:
    profile = memory_engine.get_conversation_context(user_id)
    skills = profile.get("user_profile", {}).get("skills", [])

    gmail_checked = False
    recent_emails = []
    token_path = os.path.join(settings.chroma_persist_dir, "tokens", f"gmail_{user_id}.pickle")
    if os.path.exists(token_path):
        try:
            from integrations.gmail import GmailIntegration
            gmail = GmailIntegration(user_id)
            recent_emails = gmail.search_messages("job|internship|interview|opportunity", max_results=10)
            gmail_checked = True
        except Exception:
            pass

    job_context = ""
    if gmail_checked and recent_emails:
        job_context = "Recent relevant emails found:\n" + "\n".join(
            f"- {e.get('subject','')} from {e.get('from','')}" for e in recent_emails[:5]
        )

    report = await career_agent.run(
        user_id,
        message=(
            f"Search for current job/internship opportunities relevant to my skills: {skills}. "
            "List the top opportunities with required qualifications."
        ),
        context=job_context,
    )
    memory_engine.store_short_term(user_id, {
        "role": "system",
        "content": f"[Morning Job Search Report]: {report}",
        "workflow": "morning_job_search",
    })

    return {
        "workflow": "morning_job_search",
        "status": "completed",
        "gmail_checked": gmail_checked,
        "emails_found": len(recent_emails),
        "summary": report,
    }


@register_workflow("daily_research_briefing")
async def daily_research_briefing_workflow(user_id: str, params: Optional[dict] = None) -> dict:
    topics = (params or {}).get("topics", ["AI", "Machine Learning", "Technology trends"])

    report = await research_agent.run(
        user_id,
        message=f"Provide a concise daily briefing on the latest developments in: {', '.join(topics)}",
    )
    memory_engine.store_short_term(user_id, {
        "role": "system",
        "content": f"[Daily Research Briefing]: {report}",
        "workflow": "daily_research_briefing",
    })

    return {
        "workflow": "daily_research_briefing",
        "status": "completed",
        "summary": report,
    }


@register_workflow("analyze_requirements")
async def analyze_requirements_workflow(user_id: str, params: Optional[dict] = None) -> dict:
    recent_memories = memory_engine.get_short_term(user_id, limit=10)
    memory_text = "\n".join(
        m.get("content", "") for m in recent_memories
        if m.get("role") in ("user", "assistant")
    )

    analysis = await get_llm().generate(
        system_prompt="Analyze the user's recent conversations and identify requirements, action items, and follow-ups needed.",
        user_message=f"Recent activity:\n{memory_text}",
    )
    memory_engine.store_short_term(user_id, {
        "role": "system",
        "content": f"[Requirements Analysis]: {analysis}",
        "workflow": "analyze_requirements",
    })

    return {
        "workflow": "analyze_requirements",
        "status": "completed",
        "summary": analysis,
    }


async def execute_workflow(workflow_name: str, user_id: str, params: Optional[dict] = None) -> dict:
    handler = AUTOMATION_REGISTRY.get(workflow_name)
    if not handler:
        return {"workflow": workflow_name, "status": "error", "error": f"Unknown workflow: {workflow_name}"}
    return await handler(user_id, params)


def list_workflows() -> list[str]:
    return list(AUTOMATION_REGISTRY.keys())
