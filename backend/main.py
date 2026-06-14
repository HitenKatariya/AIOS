from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from api.routes import router
from backend.config import get_settings

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        from database.connection import init_db
        await init_db()
        from database.operations import get_user_by_username, create_user
        demo = await get_user_by_username("demo")
        if not demo:
            await create_user("demo", "demo@example.com", "demo123")
    except Exception:
        pass
    from workflows.scheduler import workflow_scheduler
    workflow_scheduler.start()
    yield
    workflow_scheduler.stop()


app = FastAPI(
    title=settings.app_name,
    description="Autonomous Personal & Business Operating System",
    version="0.4.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    import traceback
    return JSONResponse(
        status_code=500,
        content={"detail": f"Internal server error: {str(exc)}", "trace": traceback.format_exc()},
    )


app.include_router(router)


@app.get("/health")
async def health():
    return {"status": "ok", "version": "0.4.0", "phase": "4"}
