from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class NPCDecisionPolicy(BaseModel):
    style: str = "reactive"
    fallback_action: str = "wait"
    max_dialogue_length: int = 120


class NPCTemplate(BaseModel):
    template_id: str
    display_name: str
    persona: str
    system_rules: list[str] = Field(default_factory=list)
    allowed_actions: list[str] = Field(default_factory=list)
    default_emotion: str = "neutral"
    dialogue_style: str = "brief"
    decision_policy: NPCDecisionPolicy = Field(default_factory=NPCDecisionPolicy)
    extensions: dict[str, Any] = Field(default_factory=dict)
