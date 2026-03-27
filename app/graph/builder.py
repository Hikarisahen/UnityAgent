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
        workflow.add_node("normalize_perception", self.nodes.normalize_perception)
        workflow.add_node("decide", self.nodes.decide)
        workflow.add_node("validate_action", self.nodes.validate_action)

        workflow.add_edge(START, "normalize_perception")
        workflow.add_edge("normalize_perception", "decide")
        workflow.add_edge("decide", "validate_action")
        workflow.add_edge("validate_action", END)

        return workflow.compile(checkpointer=self.memory_store.checkpointer)
