from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.responses import JSONResponse

from app.api.routes.agent import router as agent_router
from app.api.routes.health import router as health_router
from app.core.config import get_settings
from app.core.logging import attach_request_id, configure_logging


@asynccontextmanager
async def lifespan(_: FastAPI):
    configure_logging()
    yield


settings = get_settings()
app = FastAPI(title=settings.app.name, version=settings.app.version, lifespan=lifespan)
app.middleware("http")(attach_request_id)
app.include_router(health_router)
app.include_router(agent_router)


@app.exception_handler(Exception)
async def global_exception_handler(_, exc: Exception):
    import traceback
    traceback.print_exc()
    return JSONResponse(
        status_code=500,
        content={
            "error": {
                "code": "internal_error",
                "message": str(exc),
                "retryable": False,
            }
        },
    )
