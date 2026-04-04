from __future__ import annotations

from typing import Any

from langgraph.graph import END, START, StateGraph

from app.graph.nodes.agent_nodes import GraphNodes
from app.memory.session_store import SessionMemoryStore
from app.models.agent_state import AgentGraphState


class AgentGraphBuilder:
    def __init__(self, llm_with_structured_output: Any, memory_store: SessionMemoryStore) -> None:
        self.nodes = GraphNodes(llm_with_structured_output)
        self.memory_store = memory_store

    def build(self):
        workflow = StateGraph(AgentGraphState)
        # 这个节点负责将原始的环境信息、玩家输入等感知数据进行规范化，生成一个统一格式的环境摘要，供后续决策使用。
        workflow.add_node("normalize_perception", self.nodes.normalize_perception)
        # 这个节点负责根据规范化后的环境摘要、NPC模板中的系统规则和允许的动作列表，调用LLM进行决策，输出一个动作名称、台词和情绪标签。
        workflow.add_node("decide", self.nodes.decide)
        # 这个节点负责验证LLM输出的动作名称是否合法，如果不合法则替换为默认动作，并记录警告信息。
        workflow.add_node("validate_action", self.nodes.validate_action)

        workflow.add_edge(START, "normalize_perception")
        workflow.add_edge("normalize_perception", "decide")
        workflow.add_edge("decide", "validate_action")
        workflow.add_edge("validate_action", END)

        return workflow.compile(checkpointer=self.memory_store.checkpointer)
