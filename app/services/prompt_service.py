from __future__ import annotations

from app.models.agent_state import AgentGraphState
from app.models.contracts import AgentRequest
from app.npc.template_models import NPCTemplate


class PromptService:
    def build_environment_summary(self, request: AgentRequest) -> str:
        environment = request.environment
        fragments: list[str] = []

        if environment.location:
            fragments.append(f"位置: {environment.location}")
        fragments.append(f"目标可见: {'是' if environment.target_visible else '否'}")

        if environment.target_distance is not None:
            fragments.append(f"目标距离: {environment.target_distance}")
        if environment.self_hp_ratio is not None:
            fragments.append(f"自身血量比例: {environment.self_hp_ratio}")
        if environment.threat_level:
            fragments.append(f"威胁等级: {environment.threat_level}")
        if environment.notes:
            fragments.append(f"环境备注: {'; '.join(environment.notes)}")
        if request.blackboard.state_name:
            fragments.append(f"当前状态机状态: {request.blackboard.state_name}")
        if request.blackboard.variables:
            fragments.append(f"黑板变量: {request.blackboard.variables}")

        return " | ".join(fragments)

    def build_environment_summary_from_state(self, state: AgentGraphState) -> str:
        """
            从 AgentGraphState 中构建环境摘要字符串，供系统提示词使用。
            优先使用已经存在的 environment_summary 字段，如果没有则根据 player_input 和 allowed_actions
        """
        fragments: list[str] = []

        if state.get("environment_summary"):
            return state["environment_summary"]

        if state.get("player_input"):
            fragments.append(f"玩家输入: {state['player_input']}")
        if state.get("allowed_actions"):
            fragments.append(f"允许动作: {', '.join(state['allowed_actions'])}")

        return " | ".join(fragments)

    def build_system_prompt(self, npc_template: NPCTemplate, environment_summary: str, allowed_actions: list[str]) -> str:
        rules = "\n".join(f"- {rule}" for rule in npc_template.system_rules)
        actions = ", ".join(allowed_actions or npc_template.allowed_actions)

        return (
            f"你正在扮演 NPC: {npc_template.display_name}\n"
            f"人格设定: {npc_template.persona}\n"
            f"对话风格: {npc_template.dialogue_style}\n"
            f"默认情绪: {npc_template.default_emotion}\n"
            f"系统规则:\n{rules}\n"
            f"当前环境: {environment_summary}\n"
            f"本回合允许动作: {actions}\n"
            "你必须根据当前环境、历史记忆和玩家输入，返回一个动作名称、一句简短台词，以及一个情绪标签。"
        )
