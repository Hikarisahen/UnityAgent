from __future__ import annotations

from app.actions.catalog import DEFAULT_ACTION_NAME, get_action_names, resolve_action
from app.models.contracts import ActionCommand


class ActionMapper:
    def map_action(self, raw_action_name: str, allowed_actions: list[str] | None = None) -> tuple[ActionCommand, list[str]]:
        warnings: list[str] = []
        candidate = raw_action_name or DEFAULT_ACTION_NAME
        allowed = allowed_actions or get_action_names()

        if candidate not in allowed:
            warnings.append(f"Action '{candidate}' is not allowed in current context; fallback to '{DEFAULT_ACTION_NAME}'.")
            candidate = DEFAULT_ACTION_NAME

        return resolve_action(candidate), warnings
