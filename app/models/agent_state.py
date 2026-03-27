from __future__ import annotations

from typing import Annotated, TypedDict

from langgraph.graph.message import add_messages

from app.models.contracts import ActionCommand, AgentDebugInfo
from app.npc.template_models import NPCTemplate


class AgentGraphState(TypedDict, total=False):
    messages: Annotated[list, add_messages]
    request_id: str
    session_id: str
    player_input: str
    environment_summary: str
    allowed_actions: list[str]
    npc_template: NPCTemplate
    raw_action_name: str
    action_command: ActionCommand
    final_dialogue: str
    final_emotion: str
    state_patch: dict
    debug_info: AgentDebugInfo
