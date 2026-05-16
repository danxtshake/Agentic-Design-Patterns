from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

@dataclass(frozen=True)
class ProviderConfig:
    name: str
    label: str
    env_var: str
    model: str
    base_url: str | None = None


PROVIDER_CONFIGS: dict[str, ProviderConfig] = {
    "gemini": ProviderConfig(
        name="gemini",
        label="Gemini free tier demo",
        env_var="GEMINI_API_KEY",
        model="gemini-2.5-flash-lite", # Stable low-latency Gemini model
        base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
    ),
    "openai": ProviderConfig(
        name="openai",
        label="OpenAI",
        env_var="OPENAI_API_KEY",
        model="gpt-4.1-mini",
        base_url=None,
    ),
}


def load_local_env(start_dir: Path | None = None) -> Path | None:
    search_root = start_dir or Path.cwd()
    for directory in [search_root, *search_root.parents]:
        env_path = directory / ".env"
        if not env_path.exists():
            continue

        for raw_line in env_path.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue

            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))
        return env_path
    return None


def get_provider_config(provider: str | None = None) -> ProviderConfig:
    selected = (provider or os.getenv("DEMO_LLM_PROVIDER", "gemini")).strip().lower()
    config = PROVIDER_CONFIGS.get(selected)
    if config is None:
        supported = ", ".join(sorted(PROVIDER_CONFIGS))
        raise ValueError(
            f"Unsupported DEMO_LLM_PROVIDER='{selected}'. Use one of: {supported}."
        )
    return config


def build_chat_llm(
    provider: str | None = None,
    model: str | None = None,
    **kwargs,
) -> tuple["ChatOpenAI", ProviderConfig]:
    from langchain_openai import ChatOpenAI

    load_local_env()
    config = get_provider_config(provider)
    api_key = os.getenv(config.env_var)

    if not api_key:
        raise EnvironmentError(
            f"{config.env_var} is not set. Set DEMO_LLM_PROVIDER={config.name} and provide the matching API key before running this example."
        )

    llm = ChatOpenAI(
        model=model or config.model,
        api_key=api_key,
        base_url=config.base_url,
        **kwargs,
    )
    return llm, config