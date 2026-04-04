from __future__ import annotations

from typing import Annotated, TypedDict

from langgraph.graph.message import add_messages

from app.models.contracts import ActionCommand, AgentDebugInfo
from app.npc.template_models import NPCTemplate


class AgentGraphState(TypedDict, total=False):
    messages: Annotated[list, add_messages]  # 历史消息列表，包含玩家输入和NPC回复，用于LLM决策时的上下文参考
    request_id: str  # 本次请求的唯一标识符，用于日志记录和调试
    session_id: str  # 会话标识符，用于关联同一玩家的多轮对话和记忆管理
    player_input: str  # 玩家本轮输入的文本内容
    environment_summary: str  # 环境摘要，包含位置、目标可见性、距离、血量等关键信息，供LLM决策使用
    allowed_actions: list[str]  # 本轮允许的动作列表，LLM必须从中选择一个动作进行输出
    npc_template: NPCTemplate  # NPC模板，包含系统规则、人格设定、对话风格等信息，供LLM决策使用
    raw_action_name: str  # LLM输出的原始动作名称，可能不合法，需要后续验证和映射
    action_command: ActionCommand  # 最终确定的动作命令，包含动作类型、目标和参数，供游戏引擎执行
    final_dialogue: str  # 最终确定的NPC台词，供游戏引擎展示
    final_emotion: str  # 最终确定的NPC情绪标签，供游戏引擎展示
    state_patch: dict  # 状态补丁，包含本轮决策后需要更新的NPC状态字段和值，供游戏引擎应用
    debug_info: AgentDebugInfo  # 调试信息，包含NPC模板ID、决策耗时、警告信息等，用于开发和调试阶段的日志记录
