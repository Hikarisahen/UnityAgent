from __future__ import annotations

import uvicorn

from app.core.config import get_settings

settings = get_settings()


if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host=settings.app.host,
        port=settings.app.port,
        reload=settings.app.debug,
    )
