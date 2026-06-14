# AI OS — Autonomous Personal & Business Operating System

A multi-agent AI platform that stores knowledge, connects tools (Gmail, GitHub, Calendar), creates AI agents, automates workflows, and executes actions.

Think: **Notion + ChatGPT + Zapier + AI Agents + Memory System**.

## Tech Stack

| Layer          | Technology                        |
|----------------|-----------------------------------|
| Backend        | Python, FastAPI                   |
| AI             | LangChain, LangGraph, OpenAI      |
| Database       | PostgreSQL, Redis                 |
| Vector DB      | ChromaDB / Qdrant                 |
| Frontend       | Next.js, Tailwind CSS             |
| Deployment     | Docker, AWS EC2, S3, Nginx        |

## Project Structure

```
ai-os/
├── backend/          # FastAPI app (auth, chat, config)
├── frontend/         # Next.js UI (coming soon)
├── agents/           # AI agents (research, coding, career, content, autonomous, marketplace)
├── memory/           # Vector store, context manager, memory engine
├── workflows/        # Scheduler & automation engine
├── rag/              # Embedding & retrieval pipeline
├── integrations/     # Gmail, GitHub, Calendar, Drive, Slack, LinkedIn, Web Search
├── dashboard/        # Dashboard & analytics
├── assistants/       # Meeting & voice assistants
├── api/              # API route definitions
├── database/         # SQLAlchemy models & schema
└── docker/           # Docker & Docker Compose setup
```

## Phase 1 (Current) — Core Infrastructure

- [x] JWT Authentication (signup, login, token management)
- [x] Chat System (conversation management, message handling)
- [x] RAG Pipeline (document chunking, embedding, vector search)
- [x] Memory System (short-term, long-term, semantic, episodic memory)

## Quick Start

```bash
# Clone the repo
git clone <repo-url> && cd ai-os

# Install dependencies
pip install -r backend/requirements.txt

# Run with Docker
docker compose -f docker/docker-compose.yml up -d

# Or run directly
uvicorn backend.main:app --reload
```

## API Endpoints

| Method | Path                     | Description            |
|--------|--------------------------|------------------------|
| POST   | `/api/v1/auth/signup`    | Register new user      |
| POST   | `/api/v1/auth/login`     | Login (get JWT token)  |
| GET    | `/api/v1/auth/me`        | Get current user       |
| POST   | `/api/v1/chat`           | Send chat message      |
| POST   | `/api/v1/knowledge/ingest` | Ingest document      |
| GET    | `/api/v1/knowledge/search` | Search knowledge     |
| POST   | `/api/v1/memory/context` | Update user context    |
| GET    | `/api/v1/memory/context` | Get user context       |
| GET    | `/health`                | Health check           |

## Roadmap

- **Phase 1** ✅ Authentication, Chat, RAG, Memory
- **Phase 2** 🔄 Multi-Agent System, Workflow Engine
- **Phase 3** ✅ Gmail, Calendar, GitHub, Drive, Slack, LinkedIn, Web Search
- **Phase 4** ✅ Autonomous Agents, Dashboard, Analytics, Marketplace, Meeting & Voice Assistants
- **Phase 5** ⏳ AWS Deployment, Docker, CI/CD

## License

MIT
