from __future__ import annotations

from typing import Any, Literal
from uuid import uuid4

from pydantic import BaseModel, Field


class EnvironmentContext(BaseModel):
    location: str | None = None
    target_visible: bool = False
    target_distance: float | None = None
    self_hp_ratio: float | None = None
    threat_level: str | None = None
    notes: list[str] = Field(default_factory=list)
    raw: dict[str, Any] = Field(default_factory=dict)


class BlackboardData(BaseModel):
    state_name: str | None = None
    variables: dict[str, Any] = Field(default_factory=dict)


class ActionCommand(BaseModel):
    action_type: Literal[
        "wait",
        "move",
        "attack",
        "interact",
        "speak",
        "emote",
        "trigger_state",
        "fallback",
    ] = "wait"
    target_type: Literal["player", "npc", "point", "self", "object", "none"] = "none"
    target_id: str | None = None
    parameters: dict[str, Any] = Field(default_factory=dict)
    priority: int = 0
    can_interrupt: bool = True


class AgentDebugInfo(BaseModel):
    npc_template_id: str | None = None
    system_prompt_excerpt: str | None = None
    filtered_actions: list[str] = Field(default_factory=list)
    latency_ms: int | None = None
    warnings: list[str] = Field(default_factory=list)


class AgentError(BaseModel):
    code: str
    message: str
    retryable: bool = False


class AgentRequest(BaseModel):
    request_id: str = Field(default_factory=lambda: str(uuid4()))
    session_id: str
    npc_template_id: str | None = None
    player_input: str = ""
    environment: EnvironmentContext = Field(default_factory=EnvironmentContext)
    blackboard: BlackboardData = Field(default_factory=BlackboardData)
    allowed_actions: list[str] = Field(default_factory=list)
    debug: bool = False


class AgentResponse(BaseModel):
    request_id: str
    session_id: str
    npc_template_id: str
    action: ActionCommand
    dialogue: str = "..."
    emotion: str | None = None
    state_patch: dict[str, Any] = Field(default_factory=dict)
    debug_info: AgentDebugInfo | None = None
    error: AgentError | None = None
