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
    """
    大语言模型（LLM）应该返回的结构化决策输出基类。
    利用 Function Calling/Structured Output 确保 LLM 稳定返回这四个字段，
    避免传统大模型胡乱回复导致 JSON 解析失败。
    """
    action: str = Field(default=DEFAULT_ACTION_NAME, description="NPC 决定的行为名称，默认值为待机")
    dialogue: str = Field(default="...", description="NPC 要对玩家说出的话")
    emotion: str = Field(default="neutral", description="NPC 当前的情感状态，用于切换客户端动画/表情")
    state_patch: dict[str, Any] = Field(default_factory=dict, description="状态黑板的补丁，用于更新好感度、任务进度等数值")


class GraphNodes:
    """
    LangGraph 工作流的节点集合。
    这里面的每个方法对应着思考图流（Graph）中的一个处理步骤（Node）。
    每一步都会接收当前的状态字典 (AgentGraphState)，执行逻辑后返回增量状态。
    """
    def __init__(self, llm_with_structured_output: Any) -> None:
        # 已绑定了 LLMDecision 结构化输出能力的大模型实例
        self.llm = llm_with_structured_output
        self.prompt_service = PromptService()
        self.action_mapper = ActionMapper()

    def normalize_perception(self, state: AgentGraphState) -> AgentGraphState:  
        """
        感知与前处理节点：
        将 Unity 客户端传来的繁杂环境信息（例如血量比例、是否看见目标等）
        转化为人类/大模型可以轻易理解的自然语言总结。
        """
        npc_template: NPCTemplate = state["npc_template"]
        # 获取当前允许的动作列表（如果是请求中透传的优先，否则读取模板默认列表）
        allowed_actions = state.get("allowed_actions") or npc_template.allowed_actions
        summary = self.prompt_service.build_environment_summary_from_state(state)
        
        # 返回部分字典，LangGraph 底层会自动将其与现有状态进行合并/更新
        return {
            "allowed_actions": allowed_actions,
            "environment_summary": summary,
        }

    def decide(self, state: AgentGraphState) -> AgentGraphState:
        """
        核心思考节点：
        将设定背景、当前环境片段以及被限制的可选动作组合成系统提示词，
        加上玩家的历史对话消息，一并发送给大语言模型进行决策，获取最终输出。
        """
        npc_template: NPCTemplate = state["npc_template"]
        allowed_actions = state.get("allowed_actions") or npc_template.allowed_actions
        
        # 组装庞大且详细的 System Prompt 以约束大模型的行为
        system_prompt = self.prompt_service.build_system_prompt(
            npc_template=npc_template,
            environment_summary=state.get("environment_summary", ""),
            allowed_actions=allowed_actions,
        )

        # 拼接最新的环境系统提示条和历史聊天记录发送给大模型处理
        messages = [SystemMessage(content=system_prompt)] + state["messages"]   
        decision: LLMDecision = self.llm.invoke(messages)

        # 把用于调试的信息记录下来（只截取前面部分防止日志过长）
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
        """
        动作校验与后处理节点：
        针对带有极大随机性的大模型，如果它擅自发明/伪造了一些不存在于游戏中的动作，
        此节点会负责拦截不合规的动作，将其降级或映射为默认安全指令，防止 Unity 侧运行时崩溃。
        """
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