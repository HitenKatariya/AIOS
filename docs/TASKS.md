# AI OS — Task Tracker

## Phase 1 — Core Infrastructure (✅ Complete)

- [x] **Authentication** — JWT signup/login/me endpoints with password hashing
- [x] **Chat System** — Basic chat message endpoint with conversation tracking
- [x] **RAG Pipeline** — Document chunking (RecursiveCharacterTextSplitter), embedding (sentence-transformers), vector storage (ChromaDB), similarity search
- [x] **Memory System** — Short-term (in-memory conversation buffer), Long-term (vector store), Semantic memory, Episodic memory, Context manager (user profile/goals/skills)
- [x] **Database Models** — SQLAlchemy models for users, conversations, messages, documents
- [x] **Docker Setup** — Dockerfile, docker-compose (API + PostgreSQL + Redis), nginx config

## Phase 2 — Multi-Agent System & Workflow Engine

- [ ] **Coordinator Agent** — Route queries to appropriate specialist agents
- [ ] **Research Agent** — Market research, competitor analysis, tech research
- [ ] **Coding Agent** — Code generation, bug fixing, documentation
- [ ] **Career Agent** — Internship/job search, ATS optimization, interview prep
- [ ] **Content Agent** — LinkedIn posts, blogs, emails
- [ ] **Multi-Agent Communication** — Agent-to-agent message passing
- [ ] **Workflow Scheduler** — APScheduler/Celery for recurring jobs
- [ ] **Automation Engine** — Trigger-based workflow execution (e.g., "Every morning check Gmail")

## Phase 3 — External Integrations (✅ Complete)

- [x] **Gmail Integration** — Read emails, send replies, monitor inbox
- [x] **Calendar Integration** — Read/create events, scheduling
- [x] **GitHub Integration** — Repo management, PR review, issue tracking
- [x] **Google Drive Integration** — Document upload/download
- [x] **Slack Integration** — Notifications, commands
- [x] **LinkedIn Integration** — Profile lookup, job search
- [x] **Web Search** — Real-time search capability (DuckDuckGo)

## Phase 4 — Advanced Features (✅ Complete)

- [x] **Autonomous Agents** — Goal-driven autonomous operation (e.g., "Find ML internship")
- [x] **AI Dashboard** — Task status, agent status, memory usage, recent activities
- [x] **Analytics** — Usage metrics, performance tracking
- [x] **Agent Marketplace** — Create and share custom agents
- [x] **AI Meeting Assistant** — Record meeting, generate notes, create action items
- [x] **Voice Assistant** — Speech-to-text, text-to-speech

## Phase 5 — Deployment & Production

- [ ] **AWS EC2 Setup** — Server provisioning
- [ ] **AWS S3** — File storage for uploaded documents
- [ ] **Nginx** — Reverse proxy configuration
- [ ] **SSL/HTTPS** — Certbot/Let's Encrypt
- [ ] **CI/CD Pipeline** — GitHub Actions for automated testing & deployment
- [ ] **Monitoring** — Logging, error tracking, performance monitoring

## Infrastructure Needs

- [ ] PostgreSQL database setup (local or cloud)
- [ ] ChromaDB/Qdrant vector database
- [ ] Redis for caching and task queues
- [ ] OpenAI / Claude / Gemini API keys
- [ ] Docker & Docker Compose installed

## Notes

- Phase 1–4 fully implemented across all modules
- Frontend is a Next.js + Tailwind CSS app (in `frontend/`)
- Backend uses PostgreSQL via SQLAlchemy (async) with asyncpg driver
- If PostgreSQL is unavailable, falls back to in-memory user DB (`fake_users_db`)
- Docker Compose includes PostgreSQL + Redis for full-stack local dev

## Fixes Applied (June 2026)

### ECONNRESET / Proxy Errors (Primary Bug)
**Root cause**: Only `npm run dev` (Next.js frontend) was running. The Next.js proxy forwarded `/api/*` to `http://localhost:8000`, but no backend was listening → `ECONNRESET`.
**Fix**: Created `start-dev.bat` which starts both backend (Uvicorn on :8000) and frontend (Next.js on :3000).

### Bug: Incorrect user_id in signup fallback
**Location**: `api/routes.py` signup endpoint
**Issue**: `len(fake_users_db) + 1` gave wrong IDs after deletion or out-of-order insert
**Fix**: Changed to `max(u["id"] for u in fake_users_db.values(), default=0) + 1`

### Bug: Misleading error messages on 502/503 proxy errors
**Location**: `frontend/src/lib/api.ts`
**Issue**: Generic "Request failed (502)" didn't explain the backend is down
**Fix**: Added specific message for 502/503: "Backend server is not running..."
