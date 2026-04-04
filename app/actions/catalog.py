from __future__ import annotations

from typing import Any

from app.models.contracts import ActionCommand


ACTION_CATALOG: dict[str, dict[str, Any]] = {   # 行动目录，定义了每个行动的类型、目标和参数
    "wait": {
        "action_type": "wait",
        "target_type": "none",
        "parameters": {"duration": 1.0},
    },
    "move_to_player": {
        "action_type": "move",
        "target_type": "player",
        "parameters": {"stop_distance": 2.0, "speed": "walk"},
    },
    "attack": {
        "action_type": "attack",
        "target_type": "player",
        "parameters": {"skill_slot": "basic_attack", "range": 2.0},
    },
    "run_away": {
        "action_type": "move",
        "target_type": "point",
        "parameters": {"mode": "flee", "desired_distance": 8.0},
    },
    "alert": {
        "action_type": "trigger_state",
        "target_type": "self",
        "parameters": {"state": "Alert"},
    },
    "taunt": {
        "action_type": "emote",
        "target_type": "player",
        "parameters": {"emote": "taunt"},
    },
}


DEFAULT_ACTION_NAME = "wait"


def get_action_names() -> list[str]:
    return sorted(ACTION_CATALOG.keys())



def resolve_action(action_name: str) -> ActionCommand:
    payload = ACTION_CATALOG.get(action_name, ACTION_CATALOG[DEFAULT_ACTION_NAME])
    return ActionCommand(**payload)
