from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.api import chat, inventory, purchase, rag, report
from app.core.config import settings
from app.db.init_db import init_db


WEB_DIR = Path(__file__).resolve().parent / "web"


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.app_name,
        version=settings.version,
        description="AI-powered warehouse inventory, purchasing, reporting and RAG Q&A service.",
        lifespan=lifespan,
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(chat.router)
    app.include_router(inventory.router)
    app.include_router(purchase.router)
    app.include_router(rag.router)
    app.include_router(report.router)
    app.mount("/static", StaticFiles(directory=WEB_DIR), name="static")

    @app.get("/", tags=["web"])
    def web_console() -> FileResponse:
        return FileResponse(WEB_DIR / "index.html")

    @app.get("/api/health", tags=["health"])
    def health() -> dict[str, str]:
        return {"status": "ok", "service": settings.app_name, "version": settings.version}

    return app


app = create_app()
