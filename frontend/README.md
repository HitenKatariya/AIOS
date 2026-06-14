# AI OS — Frontend

## Quick Start

### Option 1: Start everything (recommended)
Run from the project root (`d:\AI OS`):

```bash
start-dev.bat
```

This starts both:
- Backend: http://localhost:8000 (FastAPI + Uvicorn)
- Frontend: http://localhost:3000 (Next.js)

### Option 2: Start separately

**Backend:**
```bash
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```

**Frontend:**
```bash
cd frontend && npm run dev
```

## Troubleshooting

### "Failed to proxy" / ECONNRESET errors
The Next.js dev server proxies `/api/*` requests to `http://localhost:8000`.
If you see `socket hang up` or `ECONNRESET`, the backend is not running.
Start the backend server first, then the frontend.

### "Cannot connect to server"
The frontend detected that the backend is unreachable. Ensure:
1. Backend is running on port 8000
2. No firewall is blocking localhost traffic
3. The backend hasn't crashed (check the terminal running it)

### "Failed to fetch"
Usually means the backend is not running or the browser blocked the request due to CORS. The backend has CORS configured for `http://localhost:3000`.
