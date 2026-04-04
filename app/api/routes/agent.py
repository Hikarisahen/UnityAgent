from __future__ import annotations

from functools import lru_cache

from fastapi import APIRouter, HTTPException

from app.models.contracts import AgentRequest, AgentResponse
from app.services.agent_service import AgentService

router = APIRouter(prefix="/agent", tags=["agent"])


@lru_cache(maxsize=1)  # 单例模式，缓存 AgentService 实例
def get_agent_service() -> AgentService:
    return AgentService()


@router.post("/act", response_model=AgentResponse)
async def act(request: AgentRequest) -> AgentResponse:
    try:
        service = get_agent_service()
        return service.handle_request(request)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Agent execution failed: {exc}") from exc
