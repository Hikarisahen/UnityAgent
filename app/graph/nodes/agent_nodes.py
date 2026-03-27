from __future__ import annotations

from typing import Any

from langchain_core.messages import HumanMessage, SystemMessage
from pydantic import BaseModel, Field

from app.actions.catalog import DEFAULT_ACTION_NAME
from app.models.agent_state import AgentGraphState
from app.npc.template_models import NPCTemplate
from app.services.action_mapper import ActionMapper
from app.services.prompt_service import PromptService


class LLMDecision(BaseModel):
    action: str = Field(default=DEFAULT_ACTION_NAME)
    dialogue: str = Field(default="...")
    emotion: str = Field(default="neutral")
    state_patch: dict[str, Any] = Field(default_factory=dict)


class GraphNodes:
    def __init__(self, llm_with_structured_output: Any) -> None:
        self.llm = llm_with_structured_output
        self.prompt_service = PromptService()
        self.action_mapper = ActionMapper()

    def normalize_perception(self, state: AgentGraphState) -> AgentGraphState:
        npc_template: NPCTemplate = state["npc_template"]
        allowed_actions = state.get("allowed_actions") or npc_template.allowed_actions
        summary = self.prompt_service.build_environment_summary_from_state(state)
        return {
            "allowed_actions": allowed_actions,
            "environment_summary": summary,
        }

    def decide(self, state: AgentGraphState) -> AgentGraphState:
        npc_template: NPCTemplate = state["npc_template"]
        allowed_actions = state.get("allowed_actions") or npc_template.allowed_actions
        system_prompt = self.prompt_service.build_system_prompt(
            npc_template=npc_template,
            environment_summary=state.get("environment_summary", ""),
            allowed_actions=allowed_actions,
        )

        messages = [SystemMessage(content=system_prompt)] + state["messages"]
        decision: LLMDecision = self.llm.invoke(messages)

        debug_info = state.get("debug_info")
        if debug_info:
            debug_info.system_prompt_excerpt = system_prompt[:280]

        return {
            "raw_action_name": decision.action,
            "final_dialogue": decision.dialogue,
            "final_emotion": decision.emotion,
            "state_patch": decision.state_patch,
            "debug_info": debug_info,
        }

    def validate_action(self, state: AgentGraphState) -> AgentGraphState:
        action_command, warnings = self.action_mapper.map_action(
            raw_action_name=state.get("raw_action_name", DEFAULT_ACTION_NAME),
            allowed_actions=state.get("allowed_actions"),
        )
        debug_info = state.get("debug_info")
        if debug_info:
            debug_info.filtered_actions.extend(warnings)
            debug_info.warnings.extend(warnings)
        return {
            "action_command": action_command,
            "debug_info": debug_info,
        }
