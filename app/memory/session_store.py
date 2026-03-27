from __future__ import annotations

from langgraph.checkpoint.memory import MemorySaver


class SessionMemoryStore:
    def __init__(self) -> None:
        self._memory = MemorySaver()

    @property
    def checkpointer(self) -> MemorySaver:
        return self._memory

    def build_thread_config(self, session_id: str) -> dict:
        return {"configurable": {"thread_id": session_id}}
