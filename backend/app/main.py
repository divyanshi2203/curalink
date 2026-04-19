"""
CuraLink – FastAPI application entry point.
"""
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.db import close_db
from app.routers import chat, session

settings = get_settings()

logging.basicConfig(
    level=getattr(logging, settings.log_level.upper(), logging.INFO),
    format="%(asctime)s | %(levelname)-8s | %(name)s – %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("🚀 CuraLink backend starting up…")
    yield
    logger.info("🛑 CuraLink backend shutting down…")
    await close_db()


app = FastAPI(
    title="CuraLink API",
    description="AI Medical Research Assistant – backend service",
    version="1.0.0",
    lifespan=lifespan,
)

# ── CORS ───────────────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin, "https://*.vercel.app"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routers ────────────────────────────────────────────────────────────────────
app.include_router(chat.router,    tags=["Chat"])
app.include_router(session.router, tags=["Session"])


@app.get("/health", tags=["Health"])
async def health():
    return {"status": "ok", "service": "curalink-backend", "version": "1.0.0"}
