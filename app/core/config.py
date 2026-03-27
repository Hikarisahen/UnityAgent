from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parents[2]
DEFAULT_CONFIG_PATH = BASE_DIR / "config.yaml"


class LLMSettings(BaseModel):
    provider: str = "openai-compatible"
    model: str = "gpt-4o-mini"
    api_key: str = ""
    base_url: str | None = None
    temperature: float = 0.7
    timeout_seconds: int = 30


class AppSettings(BaseModel):
    name: str = "Unity Agent Server"
    version: str = "0.1.0"
    host: str = "127.0.0.1"
    port: int = 8000
    debug: bool = False
    default_npc_template_id: str = "goblin_guard"


class ObservabilitySettings(BaseModel):
    log_level: str = "INFO"
    enable_debug_fields: bool = False


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="AGENT_",
        env_nested_delimiter="__",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app: AppSettings = Field(default_factory=AppSettings)
    llm: LLMSettings = Field(default_factory=LLMSettings)
    observability: ObservabilitySettings = Field(default_factory=ObservabilitySettings)
    npc_template_dir: str = "app/npc/templates"

    @classmethod
    def from_yaml(cls, path: str | Path | None = None) -> "Settings":
        config_path = Path(path) if path else DEFAULT_CONFIG_PATH
        if not config_path.exists():
            return cls()

        with config_path.open("r", encoding="utf-8") as file:
            raw_data: dict[str, Any] = yaml.safe_load(file) or {}

        return cls(**raw_data)


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    yaml_settings = Settings.from_yaml()
    return Settings(**yaml_settings.model_dump())
