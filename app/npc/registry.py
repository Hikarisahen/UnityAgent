from __future__ import annotations

from pathlib import Path

import yaml

from app.core.config import get_settings
from app.npc.template_models import NPCTemplate


class NPCTemplateRegistry:
    def __init__(self, template_dir: str | None = None) -> None:
        settings = get_settings()
        resolved_dir = template_dir or settings.npc_template_dir
        self.template_dir = Path(resolved_dir)
        if not self.template_dir.is_absolute():
            self.template_dir = Path(__file__).resolve().parents[2] / self.template_dir

    def load_template(self, template_id: str) -> NPCTemplate:
        template_path = self.template_dir / f"{template_id}.yaml"
        if not template_path.exists():
            raise FileNotFoundError(f"NPC template not found: {template_id}")

        with template_path.open("r", encoding="utf-8") as file:
            payload = yaml.safe_load(file) or {}

        return NPCTemplate(**payload)

    def list_templates(self) -> list[str]:
        if not self.template_dir.exists():
            return []
        return sorted(file.stem for file in self.template_dir.glob("*.yaml"))
