<div align="center">

<img src="frontend/public/logo.png" alt="AI OS Logo" width="160"/>

# AI OS — Autonomous Personal & Business Operating System

**Version 0.4.0** · Phase 4

[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Next.js](https://img.shields.io/badge/Next.js-15-black?logo=next.js)](https://nextjs.org/)
[![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)](https://python.org/)
[![Groq](https://img.shields.io/badge/LLM-Groq%20Llama--3.3--70b-F55036)](https://groq.com/)
[![ChromaDB](https://img.shields.io/badge/Vector%20DB-ChromaDB-6366f1)](https://trychroma.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow)](LICENSE)

AI OS is a full-stack, multi-agent AI operating system that acts as your autonomous personal and business assistant.  
It has **persistent memory**, **live real-time web search**, **autonomous goal execution**, **voice I/O**, **third-party integrations**, and a premium glassmorphism UI with animated effects.

[Quick Start](#-quick-start) · [Architecture](#️-architecture) · [Agents](#-agents) · [Integrations](#-integrations) · [API Reference](#-api-reference) · [Environment Variables](#-environment-variables)

</div>

---

## ✨ Feature Overview

| Category | Features |
|---|---|
| **Memory** | Persistent user profile, conversation history, ChromaDB semantic search, auto-extraction from chat |
| **Web Search** | arXiv papers (live 2026 data), Internshala job scraper, DuckDuckGo, LinkedIn/Naukri direct links |
| **Agents** | General Chat, Research, Coding, Career, Content, Resume + Autonomous goal planner |
| **Integrations** | Google (Calendar, Gmail, Drive), GitHub, LinkedIn, Slack |
| **Voice** | Speech-to-text (Google STT), text-to-speech (gTTS) |
| **Workflows** | APScheduler cron/interval jobs, autonomous multi-step goal execution |
| **UI** | Dark glassmorphism, Framer Motion lamp effect, agent marketplace, memory center |
| **Database** | PostgreSQL (prod) with SQLite auto-fallback (dev), SQLAlchemy async |
| **Auth** | JWT tokens, bcrypt password hashing, demo account auto-created |

---

## 🏗️ Architecture

```
d:\AI OS\
│
├── backend/                    # FastAPI application core
│   ├── main.py                 # App entry point, CORS, lifespan, demo user creation
│   ├── config.py               # Pydantic settings, reads backend/.env
│   ├── llm.py                  # LLM providers: Groq (default) + OpenRouter fallback
│   ├── auth.py                 # JWT creation/validation, bcrypt
│   └── requirements.txt        # All Python dependencies
│
├── api/
│   └── routes.py               # All REST endpoints (~1200 lines)
│                               # /auth, /chat, /agent, /memory, /documents,
│                               # /rag, /voice, /integrations, /workflows, /autonomous
│
├── agents/                     # Multi-agent system
│   ├── base_agent.py           # Abstract base with context retrieval
│   ├── coordinator.py          # Intent detection, agent routing, RAG, live search
│   ├── research_agent.py       # arXiv + Semantic Scholar (real-time)
│   ├── career_agent.py         # Internship & job search assistance
│   ├── coding_agent.py         # Code generation, review, debugging
│   ├── content_agent.py        # Blog posts, LinkedIn, emails, copywriting
│   ├── resume_agent.py         # Resume review, ATS optimisation, cover letters
│   ├── marketplace.py          # Agent registry metadata for UI
│   └── autonomous.py           # Autonomous goal planner & executor
│                               # (GoalStatus, TaskStatus, AutonomousTask, AutonomousGoal)
│
├── memory/
│   ├── memory_engine.py        # Core memory engine (disk + ChromaDB)
│   │                           # - Short-term: short_term_memory.json (per user)
│   │                           # - Long-term: ChromaDB vector store
│   │                           # - User profiles: user_profiles.json
│   │                           # - Auto-extraction: name, location, skills, goals, education
│   ├── context_manager.py      # Profile context helper
│   └── vector_store.py         # ChromaDB collection wrapper
│
├── rag/
│   ├── embedding.py            # sentence-transformers/all-MiniLM-L6-v2
│   └── retriever.py            # RAG retrieval: embed query → top-k ChromaDB chunks
│
├── tools/
│   └── web_search.py           # Real-time search tools:
│                               # - arxiv_search()          → live papers via arXiv API
│                               # - semantic_scholar_search() → cross-ref + abstracts
│                               # - duckduckgo_search()     → general web (with retry)
│                               # - job_search()            → Internshala scraper
│                               # - smart_research()        → smart router for all above
│
├── database/
│   ├── connection.py           # AsyncEngine factory, PostgreSQL + SQLite fallback
│   ├── models.py               # SQLAlchemy ORM: User, Conversation, Message, Document
│   ├── operations.py           # CRUD helpers
│   └── schema.sql              # Raw SQL schema reference
│
├── integrations/
│   ├── calendar.py             # Google Calendar (read/create events)
│   ├── gmail.py                # Gmail (read/send messages)
│   ├── drive.py                # Google Drive (list/upload files)
│   ├── google_oauth.py         # Google OAuth2 flow
│   ├── github.py               # GitHub (repos, issues, PRs, commits)
│   ├── linkedin.py             # LinkedIn OAuth + profile
│   ├── slack.py                # Slack bot (send messages, list channels)
│   └── web_search.py           # Legacy web search integration wrapper
│
├── workflows/
│   ├── scheduler.py            # APScheduler wrapper: cron + interval jobs
│   └── automation.py          # Workflow automation helpers
│
├── assistants/
│   ├── voice.py                # VoiceAssistant: STT (Google) + TTS (gTTS)
│   └── meeting.py              # Meeting assistant
│
├── dashboard/
│   └── stats.py                # Dashboard statistics aggregator
│
├── data/                       # Runtime data (auto-created)
│   ├── short_term_memory.json  # Per-user conversation history
│   └── user_profiles.json      # Persistent user profile store
│
├── chroma_db/                  # ChromaDB vector store (auto-created)
│
├── docs/
│   └── AI OS – Autonomous Personal & Business Operating System.pdf
│
├── docker/                     # Docker configs (future)
├── start-dev.bat               # Windows one-click dev launcher
│
└── frontend/                   # Next.js 15 + TypeScript + Tailwind CSS
    └── src/
        ├── app/
        │   ├── layout.tsx          # Root layout, Inter + JetBrains Mono fonts
        │   ├── globals.css         # Full design system (glassmorphism, animations)
        │   ├── page.tsx            # Root redirect → /dashboard
        │   ├── login/              # Lamp Container hero + auth form
        │   ├── register/           # Registration page
        │   ├── dashboard/          # Live stats, profile preview, quick actions, recent chat
        │   ├── workspace/          # Multi-agent chat (agent picker, typing indicator)
        │   ├── agents/             # Agent Marketplace with colored cards + Launch
        │   ├── memory/             # Memory Center: profile editor, history, facts
        │   ├── settings/           # Account info, system health, sign-out
        │   ├── documents/          # Document management (placeholder)
        │   ├── knowledge/          # Knowledge base (placeholder)
        │   ├── tasks/              # Task tracker (placeholder)
        │   ├── workflows/          # Workflow builder (placeholder)
        │   └── integrations/       # Integration settings (placeholder)
        ├── components/
        │   ├── LampContainer.tsx   # Framer Motion animated lamp hero effect
        │   ├── Sidebar.tsx         # Navigation: logo, nav items, user avatar, sign-out
        │   ├── DashboardLayout.tsx # Shell: Sidebar + main content area
        │   ├── MessageContent.tsx  # Markdown renderer for chat messages
        │   └── ui/                 # Shared UI primitives
        ├── context/
        │   └── AuthContext.tsx     # JWT auth context + login/register/logout
        └── lib/
            └── api.ts              # API client: GET/POST/PUT/PATCH/DELETE with auth header
```

---

## 🚀 Quick Start

### Prerequisites
- **Python 3.11+**
- **Node.js 18+**

### 1. Clone the Repository
```bash
git clone https://github.com/HitenKatariya/AIOS.git
cd AIOS
```

### 2. Configure Backend
Create `backend/.env`:
```env
# ── LLM (Required — get free key at console.groq.com) ──────────────────────
GROQ_API_KEY=gsk_xxxxxxxxxxxxxxxxxxxx
GROQ_MODEL=llama-3.3-70b-versatile

# ── Optional: OpenRouter as fallback LLM ───────────────────────────────────
OPENROUTER_API_KEY=
OPENROUTER_MODEL=openai/gpt-4o

# ── Security ────────────────────────────────────────────────────────────────
SECRET_KEY=change-me-to-something-random-in-production

# ── Database (SQLite used automatically if PostgreSQL not available) ─────────
DATABASE_URL=postgresql+asyncpg://aios:aios@localhost:5432/aios

# ── Integrations (all optional) ─────────────────────────────────────────────
GOOGLE_CLIENT_ID=
GOOGLE_CLIENT_SECRET=
GITHUB_TOKEN=
SLACK_BOT_TOKEN=
SLACK_SIGNING_SECRET=
LINKEDIN_CLIENT_ID=
LINKEDIN_CLIENT_SECRET=
```

### 3. Install & Start Backend
```bash
pip install -r backend/requirements.txt
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```

### 4. Install & Start Frontend
```bash
cd frontend
npm install
npm run dev
```

### 5. Open the App
```
http://localhost:3000
```

> A **demo account** (`demo` / `demo123`) is auto-created on first startup.

---

## 🤖 Agents

All agents are registered in `agents/coordinator.py` and dispatched via LLM intent detection.

| Agent ID | Class | Description |
|---|---|---|
| `general` | Coordinator | Default — identity-aware, auto live-search for any time-sensitive query |
| `research` | `ResearchAgent` | Live arXiv + Semantic Scholar papers; fetches real 2025/2026 data |
| `career` | `CareerAgent` | Internship hunting, job tips, career planning |
| `coding` | `CodingAgent` | Code generation, bug fixing, code review, refactoring |
| `content` | `ContentAgent` | Blog posts, LinkedIn content, emails, ad copy |
| `resume` | `ResumeAgent` | Resume review, ATS optimisation, cover letters |

### Autonomous Agent (`agents/autonomous.py`)
Goes beyond single-turn: accepts a **high-level goal**, decomposes it into sub-tasks using the LLM, dispatches each sub-task to the appropriate specialist agent via the coordinator, and synthesises a final summary.

```
Goal: "Help me find a Python ML internship in Surat and prepare for the interview"
  → Task 1 [career]:  Find Python/ML internships in Surat
  → Task 2 [research]: Research ML interview topics 2025
  → Task 3 [content]:  Draft a cover letter
  → Final summary generated
```

**API:**
```http
POST /api/v1/autonomous/goals         # Create + plan + execute goal
GET  /api/v1/autonomous/goals         # List goals for current user
GET  /api/v1/autonomous/goals/{id}    # Get goal + tasks + results
```

---

## 🧠 Memory System (`memory/memory_engine.py`)

### Three-Layer Memory

| Layer | Storage | Content |
|---|---|---|
| **Short-term** | `data/short_term_memory.json` | Conversation turns (role + content + timestamp) |
| **Long-term** | ChromaDB (`chroma_db/`) | Semantically embedded knowledge chunks |
| **Profile** | `data/user_profiles.json` | Structured facts: name, email, location, skills, goals, education, occupation, projects, facts |

### Auto-Extraction
Every user message is scanned with regex patterns to automatically populate the profile:
- **Name**: `"my name is ..."` → `profile.name`
- **Location**: `"I'm from Surat"` → `profile.location`
- **Skills**: `"I know Python, React"` → `profile.skills[]`
- **Goals**: `"I want to find an ML internship"` → `profile.goals[]`
- **Occupation**: `"I am an AIML student"` → `profile.occupation`
- **Education**: `"pursuing B.Tech Computer Science"` → `profile.education[]`

### Context Budget
To avoid LLM token overflow, context is capped before every LLM call:
- Live search results: ≤ 4,000 chars
- Memory/profile context: ≤ 2,000 chars
- Web search timeout: 12 seconds max

---

## 🔍 Web Search (`tools/web_search.py`)

All search is **real-time**, requires **no API keys**, and runs automatically.

### Smart Router (`smart_research()`)
Detects query type and routes to the right source:

```
Job query    → job_search()          → Internshala scraper + direct links
Paper query  → arxiv_search()        → arXiv API (live 2026 data)
             + semantic_scholar_search()
General      → duckduckgo_search()   → DuckDuckGo with retry/backoff
```

### Auto-Trigger Keywords
The `/chat` endpoint auto-triggers live search when the message contains:
`internship, job, hiring, find, search, list, latest, recent, 2024, 2025, 2026, papers, research, news, trending, salary, vacancy, in surat, in india, ...`

### Sources
| Source | What It Provides | API Key |
|---|---|---|
| arXiv API | Live papers in cs.AI, cs.LG, cs.CL, cs.CV, etc. | None |
| Semantic Scholar | Paper metadata, abstracts, DOI/arXiv links | None |
| Internshala | Real job/internship listings by city & domain | None |
| DuckDuckGo | General web results (3-attempt backoff) | None |

---

## 🔌 Integrations (`integrations/`)

| Integration | Module | Features |
|---|---|---|
| **Google Calendar** | `calendar.py` | List/create events, check availability |
| **Gmail** | `gmail.py` | Read inbox, send emails |
| **Google Drive** | `drive.py` | List files, upload documents |
| **GitHub** | `github.py` | List repos/issues/PRs, read commits |
| **LinkedIn** | `linkedin.py` | OAuth2 login, profile access |
| **Slack** | `slack.py` | Send messages, list channels |

Configure via `backend/.env`. OAuth flows handled at:
```
GET /api/v1/integrations/google/auth
GET /api/v1/integrations/google/callback
GET /api/v1/integrations/linkedin/auth
GET /api/v1/integrations/linkedin/callback
```

---

## 🎤 Voice (`assistants/voice.py`)

| Feature | Engine | Fallback |
|---|---|---|
| Speech-to-Text | Google STT via `SpeechRecognition` | Informative error message |
| Text-to-Speech | gTTS (Google TTS) | Informative error message |

```http
POST /api/v1/voice/stt   # { "audio_base64": "...", "mime_type": "audio/wav" }
POST /api/v1/voice/tts   # { "text": "Hello world" }
```

---

## ⏰ Workflows (`workflows/scheduler.py`)

APScheduler-powered background job system, started automatically on app launch.

```http
POST /api/v1/workflows/cron      # Add cron job (expression + workflow_type)
POST /api/v1/workflows/interval  # Add interval job (hours + minutes)
GET  /api/v1/workflows           # List all jobs for current user
DELETE /api/v1/workflows/{id}    # Remove a job
```

---

## 📡 API Reference

### Authentication
```http
POST /api/v1/auth/register    { username, email, password }
POST /api/v1/auth/login       { username, password }   → { access_token }
```

### Chat (General — with live search)
```http
POST /api/v1/chat
Authorization: Bearer <token>
{ "message": "find internship in surat", "conversation_id": "optional-uuid" }

→ {
    "response": "Here are current internships in Surat...",
    "context": {
      "conversation_id": "...",
      "memories_used": 3,
      "knowledge_used": 1,
      "live_search_used": true
    }
  }
```

### Agent Endpoint (Specialist)
```http
POST /api/v1/agent
Authorization: Bearer <token>
{ "message": "list AI papers 2026", "agent_id": "research" }
```

### Memory & Profile
```http
GET    /api/v1/memory/profile      → { profile: { name, email, skills[], goals[], ... } }
PATCH  /api/v1/memory/profile      { name, location, skills[], goals[], ... }
GET    /api/v1/memory/history      → { history: [ { role, content, timestamp }... ] }
DELETE /api/v1/memory/history      # Clear all conversation history
```

### Documents & RAG
```http
POST /api/v1/documents/upload      # Upload PDF/TXT, chunked into ChromaDB
GET  /api/v1/documents             # List uploaded documents
POST /api/v1/rag/query             { query }  → top-k relevant chunks
```

### System
```http
GET /api/health    → { status: "ok", version: "0.4.0", phase: "4" }
GET /api/docs      # Swagger UI (FastAPI auto-generated)
```

---

## 🛠️ Tech Stack

| Layer | Technology | Version |
|---|---|---|
| Frontend Framework | Next.js | 15 |
| Frontend Language | TypeScript | 5 |
| Styling | Tailwind CSS + Vanilla CSS | 4 |
| Animations | Framer Motion | 11 |
| Backend Framework | FastAPI | 0.115 |
| Backend Language | Python | 3.11 |
| ASGI Server | Uvicorn | 0.30 |
| Primary LLM | Groq (Llama-3.3-70b-versatile) | — |
| Fallback LLM | OpenRouter (GPT-4o) | — |
| Embeddings | sentence-transformers/all-MiniLM-L6-v2 | 3.1 |
| Vector Database | ChromaDB | 0.5.5 |
| Relational Database | PostgreSQL (prod) / SQLite (dev) | — |
| ORM | SQLAlchemy (async) | 2.0 |
| Auth | python-jose (JWT) + passlib (bcrypt) | — |
| Scheduler | APScheduler | 3.10 |
| HTTP Client | httpx | 0.27 |
| STT | SpeechRecognition | 3.11 |
| TTS | gTTS | 2.5 |

---

## 📁 Key Files Reference

| File | Purpose |
|---|---|
| [`backend/main.py`](backend/main.py) | FastAPI app, CORS, demo user, scheduler startup |
| [`backend/config.py`](backend/config.py) | All config settings loaded from `backend/.env` |
| [`backend/llm.py`](backend/llm.py) | Groq/OpenRouter LLM wrappers |
| [`api/routes.py`](api/routes.py) | All ~40 REST endpoints |
| [`agents/coordinator.py`](agents/coordinator.py) | Intent detection + agent routing + live search |
| [`agents/autonomous.py`](agents/autonomous.py) | Goal → plan → execute → summarise engine |
| [`agents/research_agent.py`](agents/research_agent.py) | Live arXiv + Semantic Scholar |
| [`memory/memory_engine.py`](memory/memory_engine.py) | 3-layer memory: disk + ChromaDB + profiles |
| [`tools/web_search.py`](tools/web_search.py) | arXiv, Internshala, DuckDuckGo, smart router |
| [`workflows/scheduler.py`](workflows/scheduler.py) | APScheduler cron/interval job manager |
| [`assistants/voice.py`](assistants/voice.py) | STT + TTS voice assistant |
| [`database/models.py`](database/models.py) | SQLAlchemy models: User, Conversation, Message, Document |
| [`frontend/src/app/globals.css`](frontend/src/app/globals.css) | Full design system — glassmorphism, animations |
| [`frontend/src/components/LampContainer.tsx`](frontend/src/components/LampContainer.tsx) | Framer Motion lamp hero effect |
| [`frontend/src/components/Sidebar.tsx`](frontend/src/components/Sidebar.tsx) | Navigation with logo, active states, user footer |
| [`frontend/src/lib/api.ts`](frontend/src/lib/api.ts) | Typed API client with JWT + GET/POST/PUT/PATCH/DELETE |
| [`start-dev.bat`](start-dev.bat) | Windows one-click: starts backend + frontend |

---

## 🌐 Environment Variables

All settings live in `backend/.env` (see `backend/config.py` for full list):

| Variable | Required | Description |
|---|---|---|
| `GROQ_API_KEY` | ✅ Yes | Groq API key (free at [console.groq.com](https://console.groq.com)) |
| `SECRET_KEY` | ✅ Yes | JWT signing secret |
| `GROQ_MODEL` | No | Default: `llama-3.3-70b-versatile` |
| `OPENROUTER_API_KEY` | No | Fallback LLM |
| `DATABASE_URL` | No | PostgreSQL URL — SQLite used if unavailable |
| `GOOGLE_CLIENT_ID` | No | Google OAuth (Calendar/Gmail/Drive) |
| `GOOGLE_CLIENT_SECRET` | No | Google OAuth |
| `GITHUB_TOKEN` | No | GitHub API personal access token |
| `SLACK_BOT_TOKEN` | No | Slack bot token |
| `LINKEDIN_CLIENT_ID` | No | LinkedIn OAuth |
| `LINKEDIN_CLIENT_SECRET` | No | LinkedIn OAuth |

---

## 🗺️ Roadmap

- [x] Multi-agent system with intent routing
- [x] Persistent memory (disk + ChromaDB)
- [x] Auto-profile extraction from conversation
- [x] Live web search (arXiv, Internshala, DuckDuckGo)
- [x] Autonomous goal planner & executor
- [x] Voice STT/TTS
- [x] Google/GitHub/Slack/LinkedIn integrations
- [x] APScheduler workflow engine
- [x] Premium glassmorphism UI + Framer Motion lamp effect
- [ ] Document upload UI (backend ready, frontend WIP)
- [ ] Knowledge base management UI
- [ ] Task tracker UI with autonomous execution
- [ ] Workflow builder drag-and-drop UI
- [ ] Integration settings dashboard UI
- [ ] Mobile PWA support
- [ ] Real-time collaboration (WebSockets)
- [ ] Docker Compose production setup

---

## 🤝 Contributing

1. Fork the repo
2. Create your feature branch: `git checkout -b feat/amazing-feature`
3. Commit your changes: `git commit -m 'feat: add amazing feature'`
4. Push: `git push origin feat/amazing-feature`
5. Open a Pull Request

---

## 📄 License

MIT © [Hiten Katariya](https://github.com/HitenKatariya)

---

<div align="center">

Built by **Hiten Katariya** · Powered by Groq · arXiv · ChromaDB · Next.js

⭐ Star the repo if you find it useful!

</div>
