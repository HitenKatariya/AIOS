<div align="center">

<img src="frontend/public/logo.png" alt="AI OS Logo" width="180" />

# AI OS — Autonomous Personal & Business Operating System

[![Next.js](https://img.shields.io/badge/Next.js-15-black?logo=next.js)](https://nextjs.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi)](https://fastapi.tiangolo.com/)
[![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python)](https://python.org/)
[![Groq](https://img.shields.io/badge/LLM-Groq%20Llama--3.3--70b-orange)](https://groq.com/)
[![ChromaDB](https://img.shields.io/badge/Vector%20DB-ChromaDB-6366f1)](https://www.trychroma.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

**AI OS** is a full-stack, multi-agent AI operating system that acts as your autonomous personal and business assistant — with persistent memory, real-time web search, live internship/job discovery, academic paper research, and a premium glassmorphism UI.

[🚀 Quick Start](#-quick-start) · [✨ Features](#-features) · [🏗️ Architecture](#️-architecture) · [🤖 Agents](#-agents) · [📡 API Reference](#-api-reference)

</div>

---

## ✨ Features

### 🧠 Persistent Memory & Identity
- **Long-term user profile** — remembers your name, location, skills, goals, occupation, education across all sessions
- **Conversation history** — stores and recalls past chats, always in context
- **Auto-extraction** — learns from natural conversation (e.g. "I'm an AIML student from Surat" auto-saves to profile)
- **Semantic recall** — ChromaDB vector search finds relevant past memories for every query

### 🔍 Real-Time Web Access
- **arXiv integration** — fetches live research papers published today (27,000+ papers in 2026)
- **Internshala scraper** — real-time internship listings in any Indian city
- **LinkedIn / Naukri / Indeed** — direct apply links generated for any job search
- **Smart query routing** — detects job vs paper vs general queries automatically
- **Zero API keys needed** — all search uses free public endpoints

### 🤖 Multi-Agent System
| Agent | Capability |
|---|---|
| **General Chat** | Identity-aware assistant with live web access |
| **Research Agent** | Academic papers, arXiv, Semantic Scholar (real-time) |
| **Career Agent** | Internships, job listings, resume help |
| **Coding Agent** | Code generation, review, debugging |
| **Content Agent** | Blog posts, LinkedIn posts, emails |

### 💎 Premium UI
- **Glassmorphism** dark theme with gradient borders and glow effects
- **Lamp Container** hero effect on login — animated cyan light beams (Framer Motion)
- **Agent Marketplace** with colored cards and one-click launch
- **Memory Center** — editable profile, conversation history, auto-extracted facts
- **Live typing indicators**, gradient message bubbles, avatar chips

### 🔧 Technical Highlights
- **FastAPI** async backend with JWT auth
- **SQLite fallback** (no PostgreSQL setup required for dev)
- **ChromaDB** vector store for RAG (Retrieval-Augmented Generation)
- **Context budget management** — smart truncation to avoid LLM token overflow
- **12s search timeout guard** — never blocks responses

---

## 🏗️ Architecture

```
AI OS
├── frontend/               # Next.js 15 + Tailwind CSS + Framer Motion
│   └── src/
│       ├── app/
│       │   ├── dashboard/  # Live stats, profile preview, quick actions
│       │   ├── workspace/  # Multi-agent chat interface
│       │   ├── agents/     # Agent Marketplace
│       │   ├── memory/     # Profile editor + history viewer
│       │   ├── settings/   # Account & system info
│       │   ├── login/      # Lamp Container hero + auth
│       │   └── register/
│       └── components/
│           ├── LampContainer.tsx  # Framer Motion lamp effect
│           ├── Sidebar.tsx        # Navigation with logo
│           └── DashboardLayout.tsx
│
├── backend/                # FastAPI application
│   ├── main.py
│   ├── config.py           # Pydantic settings (.env)
│   └── llm.py              # Groq / OpenRouter provider
│
├── api/
│   └── routes.py           # All REST endpoints + live search injection
│
├── agents/                 # Multi-agent system
│   ├── coordinator.py      # Intent routing + context building
│   ├── research_agent.py   # arXiv + Semantic Scholar
│   ├── career_agent.py
│   ├── coding_agent.py
│   └── content_agent.py
│
├── memory/
│   └── memory_engine.py    # Persistent profile + history + ChromaDB
│
├── tools/
│   └── web_search.py       # arXiv, Internshala, DuckDuckGo, job search
│
├── rag/                    # Document ingestion + vector retrieval
├── database/               # SQLAlchemy + SQLite fallback
└── docs/
    └── AI OS – Autonomous Personal & Business Operating System.pdf
```

---

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+
- Git

### 1. Clone & Install Backend
```bash
git clone https://github.com/HitenKatariya/AIOS.git
cd AIOS

pip install -r backend/requirements.txt
```

### 2. Configure Environment
Create `backend/.env`:
```env
# Required — get free key at https://console.groq.com
GROQ_API_KEY=your_groq_api_key_here

# Optional — fallback LLM
OPENROUTER_API_KEY=

# Auth
SECRET_KEY=your-secret-key-change-in-production

# Database (SQLite used automatically if PostgreSQL unavailable)
DATABASE_URL=postgresql+asyncpg://aios:aios@localhost:5432/aios
```

### 3. Start Backend
```bash
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```

### 4. Install & Start Frontend
```bash
cd frontend
npm install
npm run dev
```

### 5. Open Browser
```
http://localhost:3000
```

Register an account, then start chatting with AI OS!

---

## 🤖 Agents

### General Chat (`/workspace`)
The default agent with **live web access**. Automatically triggers real-time search for:
- Job/internship queries → scrapes Internshala + LinkedIn links
- Research paper queries → fetches live arXiv results
- Time-sensitive queries (2024/2025/2026, "latest", "current")

**Example prompts:**
- `"find internship in surat for aiml"`
- `"list AI papers published in 2026"`
- `"who am I?"` *(uses your saved profile)*

### Research Agent (`/agents → Research Agent`)
Dedicated academic research with dual-source search:
- **arXiv** — 27,000+ papers in cs.AI, cs.LG, cs.CL, cs.CV
- **Semantic Scholar** — cross-reference and abstracts

### Career Agent
Job/internship discovery, resume review, and interview preparation.

### Coding Agent
Code generation, bug fixing, code review across any language.

### Content Agent
Blog posts, LinkedIn content, email drafts, copywriting.

---

## 📡 API Reference

### Authentication
```http
POST /api/v1/auth/register
POST /api/v1/auth/login
```

### Chat (General + Live Search)
```http
POST /api/v1/chat
Authorization: Bearer <token>
{"message": "find internship in surat", "conversation_id": "optional"}

→ {"response": "...", "context": {"live_search_used": true}}
```

### Agent Endpoint
```http
POST /api/v1/agent
Authorization: Bearer <token>
{"message": "list AI ML papers 2026", "agent_id": "research"}
```

### Memory & Profile
```http
GET    /api/v1/memory/profile      # Get user profile
PATCH  /api/v1/memory/profile      # Update profile fields
GET    /api/v1/memory/history      # Get conversation history
DELETE /api/v1/memory/history      # Clear history
```

### System Health
```http
GET /api/health
→ {"status": "ok", "version": "0.4.0", "phase": 4}
```

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| **Frontend** | Next.js 15, TypeScript, Tailwind CSS, Framer Motion |
| **Backend** | FastAPI, Python 3.11, Uvicorn |
| **LLM** | Groq (Llama-3.3-70b) / OpenRouter (GPT-4o) |
| **Vector DB** | ChromaDB |
| **Database** | SQLite (dev) / PostgreSQL (prod) |
| **Auth** | JWT (python-jose) + bcrypt |
| **Embeddings** | sentence-transformers/all-MiniLM-L6-v2 |
| **Web Search** | arXiv API, Internshala, DuckDuckGo |

---

## 📁 Key Files

| File | Purpose |
|---|---|
| [`api/routes.py`](api/routes.py) | All API endpoints + live search injection |
| [`agents/coordinator.py`](agents/coordinator.py) | Intent detection + agent routing |
| [`agents/research_agent.py`](agents/research_agent.py) | Live arXiv + Semantic Scholar |
| [`tools/web_search.py`](tools/web_search.py) | All web search tools |
| [`memory/memory_engine.py`](memory/memory_engine.py) | Persistent memory (disk + ChromaDB) |
| [`frontend/src/components/LampContainer.tsx`](frontend/src/components/LampContainer.tsx) | Animated lamp hero effect |
| [`frontend/src/app/globals.css`](frontend/src/app/globals.css) | Full design system |

---

## 🗺️ Roadmap

- [ ] Voice input/output (SpeechRecognition + gTTS)
- [ ] Google Calendar & Gmail integration
- [ ] GitHub integration (code review via PR)
- [ ] Workflow automation (APScheduler)
- [ ] Document upload & RAG pipeline UI
- [ ] Agent-to-Agent collaboration
- [ ] Mobile PWA

---

## 📄 License

MIT © [Hiten Katariya](https://github.com/HitenKatariya)

---

<div align="center">

Built with ❤️ by Hiten Katariya · Powered by Groq + arXiv + ChromaDB

</div>
