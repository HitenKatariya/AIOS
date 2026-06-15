import uuid
from datetime import timedelta
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from fastapi.security import OAuth2PasswordRequestForm

from pydantic import BaseModel

from backend.auth import (
    UserCreate,
    UserOut,
    authenticate_user,
    create_access_token,
    fake_users_db,
    get_current_active_user,
    get_password_hash,
    get_user,
    persist_fake_users_db,
    Token,
    UserInDB,
)
from backend.config import get_settings
from backend.llm import get_llm
from agents.coordinator import coordinator
from memory.context_manager import context_manager
from memory.memory_engine import memory_engine
from rag.embedding import embedding_provider
from rag.retriever import rag_retriever


class ChatRequest(BaseModel):
    message: str
    conversation_id: str = "default"

class AgentChatRequest(BaseModel):
    message: str
    agent_id: str = ""


class ClaimRequest(BaseModel):
    state: str



settings = get_settings()
router = APIRouter(prefix="/api/v1")


@router.post("/auth/signup", response_model=UserOut)
async def signup(user: UserCreate):
    from database.operations import get_user_by_username, get_user_by_email, create_user

    # Try database first
    try:
        existing = await get_user_by_username(user.username)
        if existing:
            raise HTTPException(status_code=400, detail="Username already registered")

        email_user = await get_user_by_email(user.email)
        if email_user:
            raise HTTPException(status_code=400, detail="Email already registered")

        db_user = await create_user(user.username, user.email, user.password)
        if db_user:
            return UserOut(id=db_user.id, username=db_user.username, email=db_user.email, is_active=db_user.is_active)
    except HTTPException:
        raise
    except Exception:
        pass

    # In-memory fallback
    if user.username in fake_users_db:
        raise HTTPException(status_code=400, detail="Username already registered")

    for u in fake_users_db.values():
        if u.get("email") == user.email:
            raise HTTPException(status_code=400, detail="Email already registered")

    hashed = get_password_hash(user.password)
    user_id = max((u["id"] for u in fake_users_db.values()), default=0) + 1
    fake_users_db[user.username] = {
        "id": user_id,
        "username": user.username,
        "email": user.email,
        "hashed_password": hashed,
        "is_active": True,
    }
    persist_fake_users_db()
    return UserOut(id=user_id, username=user.username, email=user.email, is_active=True)


@router.post("/auth/login", response_model=Token)
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    from database.operations import authenticate_user_db

    # Try database first, fall back to in-memory if DB is unavailable
    try:
        db_user = await authenticate_user_db(form_data.username, form_data.password)
        if db_user:
            access_token = create_access_token(
                data={"sub": db_user.username},
                expires_delta=timedelta(minutes=settings.access_token_expire_minutes),
            )
            return Token(access_token=access_token)
    except Exception:
        pass

    user = authenticate_user(fake_users_db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = create_access_token(
        data={"sub": user.username},
        expires_delta=timedelta(minutes=settings.access_token_expire_minutes),
    )
    return Token(access_token=access_token)


@router.get("/auth/me", response_model=UserOut)
async def read_users_me(current_user: UserInDB = Depends(get_current_active_user)):
    return UserOut(
        id=current_user.id,
        username=current_user.username,
        email=current_user.email,
        is_active=current_user.is_active,
    )


@router.post("/chat")
async def chat(
    body: ChatRequest,
    current_user: UserInDB = Depends(get_current_active_user),
):
    message = body.message
    conversation_id = body.conversation_id
    user_id = str(current_user.id)

    # Tie auth identity to memory profile (name, email)
    memory_engine.set_user_identity(user_id, current_user.username, current_user.email)

    # Store user message FIRST so history is available in this turn
    memory_engine.store_short_term(user_id, {
        "role": "user",
        "content": message,
        "conversation_id": conversation_id,
    })

    # Auto-extract profile facts from the user message
    memory_engine.extract_and_store_profile_facts(user_id, message, "")

    # Retrieve semantic memories + RAG knowledge
    query_embedding = embedding_provider.embed_query(message)
    memories = memory_engine.recall_relevant(user_id, query_embedding, k=5)
    knowledge = rag_retriever.retrieve(query=message, user_id=user_id, k=3)

    all_semantic = memories + [
        {"document": k["document"]} for k in knowledge
    ]

    # Build rich context: profile + history + semantic memories
    memory_context = memory_engine.build_full_context(user_id, all_semantic)

    # ── Live Web Search (runs for jobs, papers, current events, etc.) ──────────
    live_context = ""
    try:
        from tools.web_search import smart_research, _is_job_query, _is_paper_query, _extract_year
        msg_lower = message.lower()
        needs_live = (
            _is_job_query(message)
            or _is_paper_query(message)
            or _extract_year(message) is not None
            or any(kw in msg_lower for kw in [
                "latest", "recent", "current", "new", "today", "now",
                "2024", "2025", "2026", "this year", "trending", "news",
                "find", "search", "show me", "list", "give me",
                "what is", "who is", "how much", "price", "cost",
                "startup", "company", "release", "launch", "update",
                "event", "conference", "hackathon",
                "in surat", "in mumbai", "in india", "in us", "in uk",
                "internship", "intern", "job", "jobs", "hiring",
                "vacancy", "opening", "salary", "placement",
            ])
        )
        if needs_live:
            import asyncio as _asyncio
            try:
                live_context = await _asyncio.wait_for(
                    smart_research(message, max_results=5),
                    timeout=12.0  # Never block for more than 12s
                )
            except _asyncio.TimeoutError:
                live_context = ""

    except Exception as e:
        import logging
        logging.getLogger(__name__).warning("Live search failed: %s", e)

    # ── Context budget: keep total under ~6000 chars to avoid token overflow ──
    MAX_LIVE   = 4000   # chars for live search results
    MAX_MEMORY = 2000   # chars for memory/profile context

    if live_context and len(live_context) > MAX_LIVE:
        live_context = live_context[:MAX_LIVE] + "\n...[truncated for length]"
    if memory_context and len(memory_context) > MAX_MEMORY:
        memory_context = memory_context[:MAX_MEMORY] + "\n...[truncated for length]"

    context_parts = [p for p in [live_context, memory_context] if p]
    combined_context = "\n\n".join(context_parts)

    system_prompt = (
        "You are AI OS, an autonomous personal and business operating system assistant "
        "with LIVE real-time web access — enabled through pre-fetched search results in the context below.\n\n"
        "IMPORTANT RULES:\n"
        "- When the context contains '## Live Internship' or '## Live' sections, "
        "those are REAL listings fetched RIGHT NOW — use them directly in your answer.\n"
        "- For internship/job listings: present them as a formatted list with company, "
        "location, stipend, and a clickable apply link. Show ALL listings from the context.\n"
        "- For research papers: include every title and arXiv link from the live results.\n"
        "- NEVER say 'I don't have real-time access' — you DO have live data in the context.\n"
        "- NEVER say your knowledge is limited to a cutoff date when live results are provided.\n"
        "- For identity questions ('who am I'): use the User Profile section.\n"
        "- For past conversation questions: use the Recent Conversation History section.\n"
        "- Always refer to the user by name/username if known.\n"
        "- Never mention other users or their data."
    )

    try:
        response = await get_llm().generate(
            system_prompt=system_prompt,
            user_message=message,
            context=combined_context,
            max_tokens=1500,
        )
        if not response or not response.strip():
            raise ValueError("Empty LLM response")
    except Exception as llm_err:
        import logging
        logging.getLogger(__name__).warning("LLM error, retrying without live context: %s", llm_err)
        # Retry with only memory context (no live data) to avoid token overflow
        try:
            response = await get_llm().generate(
                system_prompt=system_prompt,
                user_message=message,
                context=memory_context[:1500] if memory_context else "",
                max_tokens=1024,
            )
        except Exception:
            response = "I encountered an issue generating a response. Please try again."

    # Store assistant response
    memory_engine.store_short_term(user_id, {
        "role": "assistant",
        "content": response,
        "conversation_id": conversation_id,
    })

    return {
        "response": response,
        "context": {
            "conversation_id": conversation_id,
            "memories_used": len(memories),
            "knowledge_used": len(knowledge),
            "live_search_used": bool(live_context),
        },
    }


# ─── Memory / Profile API ────────────────────────────────────────────────────

class ProfileUpdate(BaseModel):
    name: str = ""
    location: str = ""
    occupation: str = ""
    skills: list[str] = []
    goals: list[str] = []
    projects: list[str] = []
    education: list[str] = []
    facts: list[str] = []


@router.get("/memory/profile")
async def get_memory_profile(current_user: UserInDB = Depends(get_current_active_user)):
    """Return the stored profile for the current user."""
    profile = memory_engine.get_user_profile(str(current_user.id))
    return {"profile": profile}


@router.patch("/memory/profile")
async def update_memory_profile(
    body: ProfileUpdate,
    current_user: UserInDB = Depends(get_current_active_user),
):
    """Manually update fields in the user's stored profile."""
    updates = {k: v for k, v in body.model_dump().items() if v}
    memory_engine.update_user_profile(str(current_user.id), updates)
    return {"profile": memory_engine.get_user_profile(str(current_user.id))}


@router.get("/memory/history")
async def get_memory_history(
    limit: int = 50,
    current_user: UserInDB = Depends(get_current_active_user),
):
    """Return recent conversation history for the current user."""
    history = memory_engine.get_short_term(str(current_user.id), limit=limit)
    return {"history": history, "total": len(history)}


@router.delete("/memory/history")
async def clear_memory_history(current_user: UserInDB = Depends(get_current_active_user)):
    """Clear short-term conversation history for the current user."""
    memory_engine.short_term[str(current_user.id)] = []
    from memory.memory_engine import _save_json, _SHORT_TERM_PATH
    _save_json(_SHORT_TERM_PATH, memory_engine.short_term)
    return {"message": "Conversation history cleared"}


@router.post("/agent")
async def agent_chat(
    body: AgentChatRequest,
    current_user: UserInDB = Depends(get_current_active_user),
):
    user_id = str(current_user.id)
    memory_engine.set_user_identity(user_id, current_user.username, current_user.email)

    # Store user message to history
    memory_engine.store_short_term(user_id, {
        "role": "user",
        "content": body.message,
        "conversation_id": "agent",
    })
    # Extract profile facts
    memory_engine.extract_and_store_profile_facts(user_id, body.message, "")

    if body.agent_id:
        from agents.marketplace import marketplace
        try:
            resp = await marketplace.run_agent(body.agent_id, user_id, body.message)
            memory_engine.store_short_term(user_id, {"role": "assistant", "content": resp, "conversation_id": "agent"})
            return {"response": resp}
        except ValueError:
            pass

    result = await coordinator.route(user_id, body.message)
    resp = result["response"]
    memory_engine.store_short_term(user_id, {"role": "assistant", "content": resp, "conversation_id": "agent"})
    return {"response": resp, "agents_used": result.get("agents_used", []), "pipeline": result.get("pipeline", {})}


@router.post("/workflow/schedule")
async def schedule_workflow(
    name: str,
    workflow_type: str,
    cron: str = "",
    hours: int = 0,
    minutes: int = 0,
    current_user: UserInDB = Depends(get_current_active_user),
):
    from workflows.scheduler import workflow_scheduler

    if cron:
        job = workflow_scheduler.add_cron_job(
            name=name,
            user_id=str(current_user.id),
            workflow_type=workflow_type,
            cron_expr=cron,
            func=lambda jid: None,
        )
    else:
        job = workflow_scheduler.add_interval_job(
            name=name,
            user_id=str(current_user.id),
            workflow_type=workflow_type,
            hours=hours,
            minutes=minutes or 1,
            func=lambda jid: None,
        )
    return {"message": "Workflow scheduled", "job": job.to_dict()}


@router.get("/workflow/jobs")
async def list_workflow_jobs(
    current_user: UserInDB = Depends(get_current_active_user),
):
    from workflows.scheduler import workflow_scheduler
    return {"jobs": workflow_scheduler.get_jobs(str(current_user.id))}


@router.delete("/workflow/jobs/{job_id}")
async def remove_workflow_job(
    job_id: str,
    current_user: UserInDB = Depends(get_current_active_user),
):
    from workflows.scheduler import workflow_scheduler
    workflow_scheduler.remove_job(job_id)
    return {"message": "Job removed"}


@router.post("/workflow/run")
async def run_workflow(
    workflow_name: str,
    current_user: UserInDB = Depends(get_current_active_user),
):
    from workflows.automation import execute_workflow
    result = await execute_workflow(workflow_name, str(current_user.id))
    return result


@router.get("/workflow/list")
async def list_available_workflows():
    from workflows.automation import list_workflows
    return {"workflows": list_workflows()}


# ─── Gmail Integration ──────────────────────────────────────────────

_pending_states: dict = {}


@router.get("/integrations/gmail/auth")
async def gmail_auth():
    from integrations.google_oauth import GMAIL_SCOPES

    state = str(uuid.uuid4())
    _pending_states[state] = {"claimed": False, "service": "gmail"}

    import urllib.parse
    params = urllib.parse.urlencode({
        "client_id": settings.google_client_id,
        "redirect_uri": settings.google_redirect_uri,
        "response_type": "code",
        "scope": " ".join(GMAIL_SCOPES),
        "access_type": "offline",
        "prompt": "consent",
        "state": state,
    })
    from fastapi.responses import RedirectResponse
    return RedirectResponse(url=f"https://accounts.google.com/o/oauth2/v2/auth?{params}")


@router.get("/integrations/status")
async def integrations_status(
    current_user: UserInDB = Depends(get_current_active_user),
):
    # Google (Gmail)
    from integrations.gmail import GmailIntegration
    gmail = GmailIntegration(str(current_user.id))
    gmail_connected = False
    try:
        gmail_connected = gmail.is_authenticated()
    except Exception:
        pass

    # Calendar
    from integrations.calendar import CalendarIntegration
    cal = CalendarIntegration(str(current_user.id))
    cal_connected = False
    try:
        cal_connected = cal.is_authenticated()
    except Exception:
        pass

    # Drive
    from integrations.drive import GoogleDriveIntegration
    drive = GoogleDriveIntegration(str(current_user.id))
    drive_connected = False
    try:
        drive_connected = drive.is_authenticated()
    except Exception:
        pass

    # GitHub
    github_connected = False
    if settings.github_token:
        try:
            from integrations.github import github_integration
            github_integration.get_user()
            github_connected = True
        except Exception:
            pass

    # Slack
    slack_connected = False
    try:
        from integrations.slack import slack_integration
        slack_connected = slack_integration.is_configured()
    except Exception:
        pass

    # LinkedIn
    linkedin_connected = False
    try:
        from integrations.linkedin import linkedin_integration
        linkedin_connected = linkedin_integration.is_configured() or bool(linkedin_integration._access_token)
    except Exception:
        pass

    return {
        "google": gmail_connected,
        "calendar": cal_connected,
        "drive": drive_connected,
        "github": github_connected,
        "slack": slack_connected,
        "linkedin": linkedin_connected,
    }


@router.post("/integrations/{service}/disconnect")
async def disconnect_integration(
    service: str,
    current_user: UserInDB = Depends(get_current_active_user),
):
    service = service.lower()
    if service in ["gmail", "google", "drive", "calendar"]:
        services_to_disconnect = [service]
        if service == "google":
            services_to_disconnect = ["gmail", "drive", "calendar"]
        elif service == "gmail":
            services_to_disconnect = ["gmail"]

        import os
        s = get_settings()
        token_dir = os.path.join(s.chroma_persist_dir, "tokens")
        
        for s_name in services_to_disconnect:
            token_path = os.path.join(token_dir, f"{s_name}_{current_user.id}.pickle")
            if os.path.exists(token_path):
                try:
                    os.remove(token_path)
                except Exception:
                    pass
        return {"status": "disconnected"}
        
    elif service == "github":
        return {"status": "disconnected", "message": "GitHub is configured globally via environment variable."}
        
    elif service == "slack":
        return {"status": "disconnected", "message": "Slack is configured globally via environment variable."}
        
    elif service == "linkedin":
        try:
            from integrations.linkedin import linkedin_integration
            linkedin_integration._access_token = None
        except Exception:
            pass
        return {"status": "disconnected"}
        
    raise HTTPException(status_code=400, detail=f"Unsupported service: {service}")


@router.get("/integrations/google/callback")
async def google_callback(code: str, state: str = "", error: str = ""):
    if error:
        return {"error": error}

    from integrations.google_oauth import exchange_code_for_token

    service = _pending_states.get(state, {}).get("service", "gmail")
    creds = exchange_code_for_token(code, service=service)

    import os, pickle
    s = get_settings()
    token_dir = os.path.join(s.chroma_persist_dir, "tokens")
    os.makedirs(token_dir, exist_ok=True)

    pending_path = os.path.join(token_dir, f"pending_{state}.pickle")
    with open(pending_path, "wb") as f:
        pickle.dump(creds, f)

    from fastapi.responses import RedirectResponse
    return RedirectResponse(
        url=f"http://localhost:3000/integrations/callback?service={service}&state={state}"
    )


@router.post("/integrations/gmail/claim")
async def gmail_claim(
    body: ClaimRequest,
    current_user: UserInDB = Depends(get_current_active_user),
):
    state = body.state
    import os, pickle
    s = get_settings()
    token_dir = os.path.join(s.chroma_persist_dir, "tokens")
    pending_path = os.path.join(token_dir, f"pending_{state}.pickle")
    if not os.path.exists(pending_path):
        raise HTTPException(status_code=404, detail="Pending auth not found. Re-authenticate.")

    with open(pending_path, "rb") as f:
        creds = pickle.load(f)

    from integrations.google_oauth import save_token
    save_token(str(current_user.id), "gmail", creds)
    os.remove(pending_path)

    return {"status": "connected", "service": "gmail"}


@router.get("/integrations/gmail/status")
async def gmail_status(
    current_user: UserInDB = Depends(get_current_active_user),
):
    from integrations.gmail import GmailIntegration
    gmail = GmailIntegration(str(current_user.id))
    return {"authenticated": gmail.is_authenticated()}


@router.get("/integrations/gmail/inbox")
async def gmail_inbox(
    max_results: int = 20,
    query: str = "",
    current_user: UserInDB = Depends(get_current_active_user),
):
    from integrations.gmail import GmailIntegration
    gmail = GmailIntegration(str(current_user.id))
    return {"messages": gmail.list_messages(max_results, query)}


@router.get("/integrations/gmail/message/{msg_id}")
async def gmail_message(
    msg_id: str,
    current_user: UserInDB = Depends(get_current_active_user),
):
    from integrations.gmail import GmailIntegration
    gmail = GmailIntegration(str(current_user.id))
    return gmail.get_message(msg_id)


@router.post("/integrations/gmail/send")
async def gmail_send(
    to: str,
    subject: str,
    body: str,
    current_user: UserInDB = Depends(get_current_active_user),
):
    from integrations.gmail import GmailIntegration
    gmail = GmailIntegration(str(current_user.id))
    return gmail.send_message(to, subject, body)


@router.get("/integrations/gmail/search")
async def gmail_search(
    query: str,
    max_results: int = 20,
    current_user: UserInDB = Depends(get_current_active_user),
):
    from integrations.gmail import GmailIntegration
    gmail = GmailIntegration(str(current_user.id))
    return {"messages": gmail.search_messages(query, max_results)}


# ─── Calendar Integration ────────────────────────────────────────────

@router.get("/integrations/calendar/auth")
async def calendar_auth():
    from integrations.google_oauth import CALENDAR_SCOPES

    state = str(uuid.uuid4())
    _pending_states[state] = {"claimed": False, "service": "calendar"}

    import urllib.parse
    params = urllib.parse.urlencode({
        "client_id": settings.google_client_id,
        "redirect_uri": settings.google_redirect_uri,
        "response_type": "code",
        "scope": " ".join(CALENDAR_SCOPES),
        "access_type": "offline",
        "prompt": "consent",
        "state": state,
    })
    from fastapi.responses import RedirectResponse
    return RedirectResponse(url=f"https://accounts.google.com/o/oauth2/v2/auth?{params}")


@router.post("/integrations/calendar/claim")
async def calendar_claim(
    body: ClaimRequest,
    current_user: UserInDB = Depends(get_current_active_user),
):
    state = body.state
    import os, pickle
    s = get_settings()
    token_dir = os.path.join(s.chroma_persist_dir, "tokens")
    pending_path = os.path.join(token_dir, f"pending_{state}.pickle")
    if not os.path.exists(pending_path):
        raise HTTPException(status_code=404, detail="Pending auth not found. Re-authenticate.")

    with open(pending_path, "rb") as f:
        creds = pickle.load(f)

    from integrations.google_oauth import save_token
    save_token(str(current_user.id), "calendar", creds)
    os.remove(pending_path)

    return {"status": "connected", "service": "calendar"}


@router.get("/integrations/calendar/status")
async def calendar_status(
    current_user: UserInDB = Depends(get_current_active_user),
):
    from integrations.calendar import CalendarIntegration
    cal = CalendarIntegration(str(current_user.id))
    return {"authenticated": cal.is_authenticated()}


@router.get("/integrations/calendar/events")
async def calendar_events(
    max_results: int = 20,
    time_min: str = "",
    time_max: str = "",
    current_user: UserInDB = Depends(get_current_active_user),
):
    from integrations.calendar import CalendarIntegration
    cal = CalendarIntegration(str(current_user.id))
    return {
        "events": cal.list_events(
            max_results=max_results,
            time_min=time_min or None,
            time_max=time_max or None,
        )
    }


@router.post("/integrations/calendar/events")
async def calendar_create_event(
    summary: str,
    start_time: str,
    end_time: str,
    description: str = "",
    location: str = "",
    attendees: str = "",
    current_user: UserInDB = Depends(get_current_active_user),
):
    from integrations.calendar import CalendarIntegration
    cal = CalendarIntegration(str(current_user.id))
    attendee_list = [a.strip() for a in attendees.split(",") if a.strip()] if attendees else None
    return cal.create_event(
        summary=summary,
        start_time=start_time,
        end_time=end_time,
        description=description,
        location=location,
        attendees=attendee_list,
    )


@router.put("/integrations/calendar/events/{event_id}")
async def calendar_update_event(
    event_id: str,
    summary: str = "",
    start_time: str = "",
    end_time: str = "",
    description: str = "",
    current_user: UserInDB = Depends(get_current_active_user),
):
    from integrations.calendar import CalendarIntegration
    cal = CalendarIntegration(str(current_user.id))
    return cal.update_event(
        event_id=event_id,
        summary=summary or None,
        start_time=start_time or None,
        end_time=end_time or None,
        description=description or None,
    )


@router.delete("/integrations/calendar/events/{event_id}")
async def calendar_delete_event(
    event_id: str,
    current_user: UserInDB = Depends(get_current_active_user),
):
    from integrations.calendar import CalendarIntegration
    cal = CalendarIntegration(str(current_user.id))
    return cal.delete_event(event_id)


# ─── GitHub Integration ──────────────────────────────────────────────

@router.get("/integrations/github/user")
async def github_user(
    current_user: UserInDB = Depends(get_current_active_user),
):
    from integrations.github import github_integration
    return github_integration.get_user()


@router.get("/integrations/github/repos")
async def github_repos(
    repo_type: str = "owner",
    sort: str = "updated",
    current_user: UserInDB = Depends(get_current_active_user),
):
    from integrations.github import github_integration
    return {"repos": github_integration.list_repos(repo_type=repo_type, sort=sort)}


@router.get("/integrations/github/repos/{full_name:path}")
async def github_repo(
    full_name: str,
    current_user: UserInDB = Depends(get_current_active_user),
):
    from integrations.github import github_integration
    return github_integration.get_repo(full_name)


@router.post("/integrations/github/repos")
async def github_create_repo(
    name: str,
    description: str = "",
    private: bool = False,
    current_user: UserInDB = Depends(get_current_active_user),
):
    from integrations.github import github_integration
    return github_integration.create_repo(name=name, description=description, private=private)


@router.get("/integrations/github/repos/{full_name:path}/issues")
async def github_issues(
    full_name: str,
    state: str = "open",
    current_user: UserInDB = Depends(get_current_active_user),
):
    from integrations.github import github_integration
    return {"issues": github_integration.list_issues(full_name, state=state)}


@router.post("/integrations/github/repos/{full_name:path}/issues")
async def github_create_issue(
    full_name: str,
    title: str,
    body: str = "",
    labels: str = "",
    current_user: UserInDB = Depends(get_current_active_user),
):
    from integrations.github import github_integration
    label_list = [l.strip() for l in labels.split(",") if l.strip()] if labels else None
    return github_integration.create_issue(full_name, title=title, body=body, labels=label_list)


@router.get("/integrations/github/repos/{full_name:path}/pulls")
async def github_pull_requests(
    full_name: str,
    state: str = "open",
    current_user: UserInDB = Depends(get_current_active_user),
):
    from integrations.github import github_integration
    return {"pull_requests": github_integration.list_pull_requests(full_name, state=state)}


@router.post("/integrations/github/repos/{full_name:path}/pulls")
async def github_create_pr(
    full_name: str,
    title: str,
    head: str,
    base: str = "main",
    body: str = "",
    current_user: UserInDB = Depends(get_current_active_user),
):
    from integrations.github import github_integration
    return github_integration.create_pull_request(
        full_name, title=title, head=head, base=base, body=body
    )


@router.get("/integrations/github/repos/{full_name:path}/branches")
async def github_branches(
    full_name: str,
    current_user: UserInDB = Depends(get_current_active_user),
):
    from integrations.github import github_integration
    return {"branches": github_integration.list_branches(full_name)}


# ─── Google Drive Integration ────────────────────────────────────────

@router.get("/integrations/drive/auth")
async def drive_auth():
    from integrations.google_oauth import DRIVE_SCOPES

    state = str(uuid.uuid4())
    _pending_states[state] = {"claimed": False, "service": "drive"}

    import urllib.parse
    params = urllib.parse.urlencode({
        "client_id": settings.google_client_id,
        "redirect_uri": settings.google_redirect_uri,
        "response_type": "code",
        "scope": " ".join(DRIVE_SCOPES),
        "access_type": "offline",
        "prompt": "consent",
        "state": state,
    })
    from fastapi.responses import RedirectResponse
    return RedirectResponse(url=f"https://accounts.google.com/o/oauth2/v2/auth?{params}")


@router.post("/integrations/drive/claim")
async def drive_claim(
    body: ClaimRequest,
    current_user: UserInDB = Depends(get_current_active_user),
):
    state = body.state
    import os, pickle
    s = get_settings()
    token_dir = os.path.join(s.chroma_persist_dir, "tokens")
    pending_path = os.path.join(token_dir, f"pending_{state}.pickle")
    if not os.path.exists(pending_path):
        raise HTTPException(status_code=404, detail="Pending auth not found. Re-authenticate.")

    with open(pending_path, "rb") as f:
        creds = pickle.load(f)

    from integrations.google_oauth import save_token
    save_token(str(current_user.id), "drive", creds)
    os.remove(pending_path)

    return {"status": "connected", "service": "drive"}


@router.get("/integrations/drive/status")
async def drive_status(
    current_user: UserInDB = Depends(get_current_active_user),
):
    from integrations.drive import GoogleDriveIntegration
    drive = GoogleDriveIntegration(str(current_user.id))
    return {"authenticated": drive.is_authenticated()}


@router.get("/integrations/drive/files")
async def drive_list_files(
    page_size: int = 20,
    query: str = "",
    current_user: UserInDB = Depends(get_current_active_user),
):
    from integrations.drive import GoogleDriveIntegration
    drive = GoogleDriveIntegration(str(current_user.id))
    return {"files": drive.list_files(page_size=page_size, query=query)}


@router.get("/integrations/drive/files/{file_id}")
async def drive_get_file(
    file_id: str,
    current_user: UserInDB = Depends(get_current_active_user),
):
    from integrations.drive import GoogleDriveIntegration
    drive = GoogleDriveIntegration(str(current_user.id))
    return drive.get_file(file_id)


@router.get("/integrations/drive/files/{file_id}/download")
async def drive_download_file(
    file_id: str,
    current_user: UserInDB = Depends(get_current_active_user),
):
    from integrations.drive import GoogleDriveIntegration
    drive = GoogleDriveIntegration(str(current_user.id))
    return drive.download_file(file_id)


@router.post("/integrations/drive/upload")
async def drive_upload_file(
    name: str,
    content_base64: str,
    mime_type: str = "application/octet-stream",
    folder_id: str = "",
    current_user: UserInDB = Depends(get_current_active_user),
):
    from integrations.drive import GoogleDriveIntegration
    drive = GoogleDriveIntegration(str(current_user.id))
    return drive.upload_file(
        name=name,
        content_base64=content_base64,
        mime_type=mime_type,
        folder_id=folder_id or None,
    )


@router.delete("/integrations/drive/files/{file_id}")
async def drive_delete_file(
    file_id: str,
    current_user: UserInDB = Depends(get_current_active_user),
):
    from integrations.drive import GoogleDriveIntegration
    drive = GoogleDriveIntegration(str(current_user.id))
    return drive.delete_file(file_id)


@router.get("/integrations/drive/search")
async def drive_search_files(
    query: str,
    page_size: int = 20,
    current_user: UserInDB = Depends(get_current_active_user),
):
    from integrations.drive import GoogleDriveIntegration
    drive = GoogleDriveIntegration(str(current_user.id))
    return {"files": drive.search_files(query=query, page_size=page_size)}


# ─── Slack Integration ──────────────────────────────────────────────

@router.get("/integrations/slack/status")
async def slack_status():
    from integrations.slack import slack_integration
    return {"configured": slack_integration.is_configured()}


@router.post("/integrations/slack/message")
async def slack_post_message(
    channel: str,
    text: str,
    current_user: UserInDB = Depends(get_current_active_user),
):
    from integrations.slack import slack_integration
    return slack_integration.post_message(channel=channel, text=text)


@router.get("/integrations/slack/channels")
async def slack_list_channels(
    current_user: UserInDB = Depends(get_current_active_user),
):
    from integrations.slack import slack_integration
    return {"channels": slack_integration.list_channels()}


@router.get("/integrations/slack/history")
async def slack_channel_history(
    channel: str,
    limit: int = 20,
    current_user: UserInDB = Depends(get_current_active_user),
):
    from integrations.slack import slack_integration
    return {"messages": slack_integration.get_channel_history(channel=channel, limit=limit)}


@router.post("/integrations/slack/dm")
async def slack_send_dm(
    user: str,
    text: str,
    current_user: UserInDB = Depends(get_current_active_user),
):
    from integrations.slack import slack_integration
    return slack_integration.send_dm(user=user, text=text)


@router.post("/integrations/slack/reaction")
async def slack_add_reaction(
    channel: str,
    timestamp: str,
    reaction: str,
    current_user: UserInDB = Depends(get_current_active_user),
):
    from integrations.slack import slack_integration
    return slack_integration.add_reaction(channel=channel, timestamp=timestamp, reaction=reaction)


# ─── LinkedIn Integration ───────────────────────────────────────────

@router.get("/integrations/linkedin/auth")
async def linkedin_auth():
    from integrations.linkedin import linkedin_integration
    url = linkedin_integration.get_auth_url()
    from fastapi.responses import RedirectResponse
    return RedirectResponse(url=url)


@router.get("/integrations/linkedin/callback")
async def linkedin_callback(code: str, error: str = ""):
    if error:
        return {"error": error}
    from integrations.linkedin import linkedin_integration
    result = linkedin_integration.authenticate(code)
    return result


@router.get("/integrations/linkedin/profile")
async def linkedin_profile(
    current_user: UserInDB = Depends(get_current_active_user),
):
    from integrations.linkedin import linkedin_integration
    return linkedin_integration.get_profile()


@router.get("/integrations/linkedin/email")
async def linkedin_email(
    current_user: UserInDB = Depends(get_current_active_user),
):
    from integrations.linkedin import linkedin_integration
    return linkedin_integration.get_email()


@router.get("/integrations/linkedin/jobs")
async def linkedin_search_jobs(
    keywords: str = "",
    location: str = "",
    count: int = 10,
    current_user: UserInDB = Depends(get_current_active_user),
):
    from integrations.linkedin import linkedin_integration
    return {"jobs": linkedin_integration.search_jobs(keywords=keywords, location=location, count=count)}


# ─── Web Search Integration ─────────────────────────────────────────

@router.get("/integrations/web-search")
async def web_search(
    query: str,
    num_results: int = 10,
    current_user: UserInDB = Depends(get_current_active_user),
):
    from integrations.web_search import web_search_integration
    return {"results": web_search_integration.search(query=query, num_results=num_results)}


@router.get("/integrations/web-search/news")
async def web_search_news(
    query: str,
    num_results: int = 10,
    current_user: UserInDB = Depends(get_current_active_user),
):
    from integrations.web_search import web_search_integration
    return {"results": web_search_integration.search_news(query=query, num_results=num_results)}


@router.get("/integrations/web-search/images")
async def web_search_images(
    query: str,
    num_results: int = 10,
    current_user: UserInDB = Depends(get_current_active_user),
):
    from integrations.web_search import web_search_integration
    return {"results": web_search_integration.search_images(query=query, num_results=num_results)}


# ─── Autonomous Agents ──────────────────────────────────────────────

@router.post("/autonomous/goal")
async def autonomous_create_goal(
    goal: str,
    current_user: UserInDB = Depends(get_current_active_user),
):
    from agents.autonomous import autonomous_agent
    g = await autonomous_agent.create_goal(str(current_user.id), goal)
    g = await autonomous_agent.plan_goal(g.id)
    return g.to_dict()


@router.post("/autonomous/goal/{goal_id}/execute")
async def autonomous_execute_goal(
    goal_id: str,
    current_user: UserInDB = Depends(get_current_active_user),
):
    from agents.autonomous import autonomous_agent
    g = await autonomous_agent.execute_goal(goal_id)
    return g.to_dict()


@router.get("/autonomous/goal/{goal_id}")
async def autonomous_get_goal(
    goal_id: str,
    current_user: UserInDB = Depends(get_current_active_user),
):
    from agents.autonomous import autonomous_agent
    g = autonomous_agent.get_goal(goal_id)
    if not g:
        raise HTTPException(status_code=404, detail="Goal not found")
    return g.to_dict()


@router.get("/autonomous/goals")
async def autonomous_list_goals(
    current_user: UserInDB = Depends(get_current_active_user),
):
    from agents.autonomous import autonomous_agent
    goals = autonomous_agent.list_goals(str(current_user.id))
    return {"goals": [g.to_dict() for g in goals]}


# ─── Dashboard ──────────────────────────────────────────────────────

@router.get("/dashboard")
async def get_dashboard(
    current_user: UserInDB = Depends(get_current_active_user),
):
    from dashboard.stats import analytics
    return analytics.get_dashboard(str(current_user.id))


@router.get("/dashboard/analytics")
async def get_analytics(
    current_user: UserInDB = Depends(get_current_active_user),
):
    from dashboard.stats import analytics
    return analytics.get_analytics()


@router.get("/dashboard/activities")
async def get_activities(
    limit: int = 20,
    current_user: UserInDB = Depends(get_current_active_user),
):
    from dashboard.stats import analytics
    activities = [
        a for a in analytics._activities[-limit:]
        if a["user_id"] == str(current_user.id)
    ]
    return {"activities": activities}


# ─── Agent Marketplace ──────────────────────────────────────────────

@router.post("/marketplace/agents")
async def marketplace_create_agent(
    body: dict,
    current_user: UserInDB = Depends(get_current_active_user),
):
    name = body.get("name", "")
    description = body.get("description", "")
    system_prompt = body.get("system_prompt", "")
    from agents.marketplace import marketplace
    agent = marketplace.create_agent(name, description, system_prompt, str(current_user.id))
    return agent.to_dict()


@router.get("/marketplace/agents")
async def marketplace_list_agents(
    current_user: UserInDB = Depends(get_current_active_user),
):
    from agents.marketplace import marketplace
    return {"agents": marketplace.list_agents(str(current_user.id))}


@router.post("/marketplace/agents/{agent_id}/run")
async def marketplace_run_agent(
    agent_id: str,
    body: AgentChatRequest,
    current_user: UserInDB = Depends(get_current_active_user),
):
    message = body.message
    from agents.marketplace import marketplace
    try:
        response = await marketplace.run_agent(agent_id, str(current_user.id), message)
        return {"response": response}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.delete("/marketplace/agents/{agent_id}")
async def marketplace_delete_agent(
    agent_id: str,
    current_user: UserInDB = Depends(get_current_active_user),
):
    from agents.marketplace import marketplace
    if marketplace.delete_agent(agent_id, str(current_user.id)):
        return {"message": "Agent deleted"}
    raise HTTPException(status_code=404, detail="Agent not found or not authorized")


# ─── Meeting Assistant ──────────────────────────────────────────────

@router.post("/assistant/meeting/process")
async def meeting_process(
    transcript: str,
    title: str = "",
    current_user: UserInDB = Depends(get_current_active_user),
):
    from assistants.meeting import meeting_assistant
    result = await meeting_assistant.process_transcript(
        transcript=transcript,
        title=title,
        user_id=str(current_user.id),
    )
    return result


@router.get("/assistant/meeting/{meeting_id}")
async def meeting_get(
    meeting_id: str,
    current_user: UserInDB = Depends(get_current_active_user),
):
    from assistants.meeting import meeting_assistant
    meeting = meeting_assistant.get_meeting(meeting_id)
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")
    return meeting


@router.get("/assistant/meetings")
async def meeting_list(
    current_user: UserInDB = Depends(get_current_active_user),
):
    from assistants.meeting import meeting_assistant
    return {"meetings": meeting_assistant.list_meetings(str(current_user.id))}


# ─── Voice Assistant ────────────────────────────────────────────────

@router.post("/assistant/voice/stt")
async def voice_speech_to_text(
    audio_base64: str,
    mime_type: str = "audio/wav",
    current_user: UserInDB = Depends(get_current_active_user),
):
    from assistants.voice import voice_assistant
    result = await voice_assistant.speech_to_text(audio_base64, mime_type)
    return result


@router.post("/assistant/voice/tts")
async def voice_text_to_speech(
    text: str,
    voice: str = "default",
    current_user: UserInDB = Depends(get_current_active_user),
):
    from assistants.voice import voice_assistant
    result = await voice_assistant.text_to_speech(text, voice)
    return result


@router.get("/assistant/voice/status")
async def voice_status():
    from assistants.voice import voice_assistant
    return voice_assistant.is_available()


# ─── Knowledge Base ──────────────────────────────────────────────────

@router.post("/knowledge/ingest")
async def ingest_knowledge(
    text: str,
    source: str = "manual",
    current_user: UserInDB = Depends(get_current_active_user),
):
    doc_ids = rag_retriever.index_document(
        text=text,
        user_id=str(current_user.id),
        metadata={"source": source},
    )
    return {
        "message": f"Ingested {len(doc_ids)} chunks",
        "document_ids": doc_ids,
    }


@router.get("/knowledge/search")
async def search_knowledge(
    query: str,
    k: int = 5,
    current_user: UserInDB = Depends(get_current_active_user),
):
    results = rag_retriever.retrieve(
        query=query,
        user_id=str(current_user.id),
        k=k,
    )
    return {"results": results}


@router.post("/memory/context")
async def update_context(
    key: str,
    value: Any,
    current_user: UserInDB = Depends(get_current_active_user),
):
    context_manager.set(str(current_user.id), key, value)
    return {"message": f"Context updated: {key}"}


@router.get("/memory/context")
async def get_context(
    current_user: UserInDB = Depends(get_current_active_user),
):
    return context_manager.get_all(str(current_user.id))


# ─── Documents Management ───────────────────────────────────────────

@router.get("/documents")
async def list_documents(
    current_user: UserInDB = Depends(get_current_active_user),
):
    from database.operations import get_user_documents
    docs = await get_user_documents(current_user.id)
    return [
        {
            "id": doc.id,
            "filename": doc.filename,
            "content_type": doc.content_type,
            "chunk_count": doc.chunk_count,
            "created_at": doc.created_at.isoformat() if hasattr(doc.created_at, "isoformat") else str(doc.created_at),
        }
        for doc in docs
    ]


@router.post("/documents/upload")
async def upload_document(
    file: UploadFile = File(...),
    current_user: UserInDB = Depends(get_current_active_user),
):
    import io
    from database.operations import create_document
    
    filename = file.filename
    content_type = file.content_type
    contents = await file.read()
    text = ""
    
    if filename.endswith(".txt") or filename.endswith(".md"):
        try:
            text = contents.decode("utf-8")
        except UnicodeDecodeError:
            text = contents.decode("latin-1")
    elif filename.endswith(".pdf"):
        try:
            import pypdf
            pdf_file = io.BytesIO(contents)
            reader = pypdf.PdfReader(pdf_file)
            extracted_text = []
            for page in reader.pages:
                extracted_text.append(page.extract_text() or "")
            text = "\n".join(extracted_text)
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Failed to parse PDF file: {str(e)}")
    elif filename.endswith(".docx"):
        try:
            import docx
            docx_file = io.BytesIO(contents)
            doc = docx.Document(docx_file)
            text = "\n".join([p.text for p in doc.paragraphs])
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Failed to parse DOCX file: {str(e)}")
    else:
        raise HTTPException(
            status_code=400,
            detail="Unsupported file format. Please upload PDF, DOCX, TXT, or MD."
        )
        
    if not text.strip():
        raise HTTPException(status_code=400, detail="The uploaded file is empty or contains no extractable text.")
        
    try:
        chunks = rag_retriever.chunk_document(text)
        chunk_count = len(chunks)
        
        doc = await create_document(
            user_id=current_user.id,
            filename=filename,
            content_type=content_type or "application/octet-stream",
            chunk_count=chunk_count
        )
        
        if not doc:
            raise HTTPException(status_code=500, detail="Failed to save document metadata.")
            
        doc_ids = rag_retriever.index_document(
            text=text,
            user_id=str(current_user.id),
            metadata={
                "source": filename,
                "document_id": doc.id,
            }
        )
        
        return {
            "id": doc.id,
            "filename": doc.filename,
            "content_type": doc.content_type,
            "chunk_count": doc.chunk_count,
            "created_at": doc.created_at.isoformat() if hasattr(doc.created_at, "isoformat") else str(doc.created_at),
            "message": f"Successfully indexed {len(doc_ids)} chunks."
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to index document: {str(e)}")


@router.delete("/documents/{document_id}")
async def delete_document(
    document_id: int,
    current_user: UserInDB = Depends(get_current_active_user),
):
    from database.operations import get_document, delete_document_db
    
    doc = await get_document(document_id, current_user.id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found.")
        
    try:
        rag_retriever.vector_store.collection.delete(where={"document_id": document_id})
    except Exception as e:
        import logging
        logging.getLogger(__name__).warning("Failed to delete vectors for document %s: %s", document_id, e)
        
    success = await delete_document_db(document_id, current_user.id)
    if not success:
        raise HTTPException(status_code=500, detail="Failed to delete document from database.")
        
    return {"message": "Document deleted successfully."}
