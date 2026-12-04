"""FastAPI application entrypoint for LeafLens AI."""

from contextlib import asynccontextmanager
from pathlib import Path
from typing import AsyncIterator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import router
from app.core.config import DB_PATH, DEFAULT_MODEL_PATH, GUIDANCE_PATH
from app.db.database import HistoryDatabase
from app.services.guidance_service import GuidanceService
from app.services.ml_inference import ModelService


def create_app(
    model_path: Path = DEFAULT_MODEL_PATH,
    guidance_path: Path = GUIDANCE_PATH,
    db_path: Path = DB_PATH,
) -> FastAPI:
    """Create configured FastAPI instance with independent service dependencies."""

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        app.state.model_service.load()
        yield

    application = FastAPI(
        title="LeafLens AI API",
        description="Preliminary plant disease and pest-related condition screening API.",
        version="1.0.0",
        lifespan=lifespan,
    )

    application.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
        allow_credentials=False,
        allow_methods=["GET", "POST"],
        allow_headers=["*"],
    )

    application.state.model_service = ModelService(model_path=model_path)
    application.state.guidance_service = GuidanceService(guidance_path=guidance_path)
    application.state.history_db = HistoryDatabase(db_path=db_path)
    application.include_router(router)
    return application


app = create_app()
