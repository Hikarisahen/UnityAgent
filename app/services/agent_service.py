from __future__ import annotations

from time import perf_counter
from typing import Any

from langchain_core.messages import HumanMessage
from langchain_openai import ChatOpenAI

from app.core.config import get_settings
from app.graph.builder import AgentGraphBuilder
from app.memory.session_store import SessionMemoryStore
from app.models.contracts import AgentDebugInfo, AgentRequest, AgentResponse
from app.npc.registry import NPCTemplateRegistry


class AgentService:
    def __init__(self) -> None:
        self.settings = get_settings()
        self.template_registry = NPCTemplateRegistry()
        self.memory_store = SessionMemoryStore()
        self.llm = self._build_llm()
        self.graph = AgentGraphBuilder(self.llm, self.memory_store).build()

    def _build_llm(self) -> Any:
        raw_llm = ChatOpenAI(
            model=self.settings.llm.model,
            temperature=self.settings.llm.temperature,
            openai_api_key=self.settings.llm.api_key,
            base_url=self.settings.llm.base_url,
            timeout=self.settings.llm.timeout_seconds,
        )

        from app.graph.nodes.agent_nodes import LLMDecision

        return raw_llm.with_structured_output(LLMDecision)

    def handle_request(self, request: AgentRequest) -> AgentResponse:
        started_at = perf_counter()
        npc_template_id = request.npc_template_id or self.settings.app.default_npc_template_id
        npc_template = self.template_registry.load_template(npc_template_id)
        debug_info = AgentDebugInfo(npc_template_id=npc_template_id) if request.debug else None

        result = self.graph.invoke(
            {
                "request_id": request.request_id,
                "session_id": request.session_id,
                "player_input": request.player_input,
                "messages": [HumanMessage(content=request.player_input)],
                "environment_summary": self._build_environment_summary(request),
                "allowed_actions": request.allowed_actions or npc_template.allowed_actions,
                "npc_template": npc_template,
                "debug_info": debug_info,
            },
            config=self.memory_store.build_thread_config(request.session_id),
        )

        latency_ms = int((perf_counter() - started_at) * 1000)
        if debug_info:
            debug_info.latency_ms = latency_ms

        return AgentResponse(
            request_id=request.request_id,
            session_id=request.session_id,
            npc_template_id=npc_template.template_id,
            action=result["action_command"],
            dialogue=result.get("final_dialogue", "..."),
            emotion=result.get("final_emotion", npc_template.default_emotion),
            state_patch=result.get("state_patch", {}),
            debug_info=debug_info,
        )

    def _build_environment_summary(self, request: AgentRequest) -> str:
        from app.services.prompt_service import PromptService

        return PromptService().build_environment_summary(request)
