from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any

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
        model="gemini-3.1-flash-lite",
        base_url=None,
    ),
    "openai": ProviderConfig(
        name="openai",
        label="OpenAI",
        env_var="OPENAI_API_KEY",
        model="gpt-4.1-mini",
        base_url=None,
    ),
}


MODEL_ALIASES: dict[str, dict[str, str]] = {
    "gemini": {
        "default": PROVIDER_CONFIGS["gemini"].model,
        "coding": "gemini-2.5-flash",
    },
    "openai": {
        "default": PROVIDER_CONFIGS["openai"].model,
    },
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


def get_model(provider: str | None = None, role: str = "default") -> str:
    config = get_provider_config(provider)
    normalized_role = role.strip().lower()
    provider_models = MODEL_ALIASES.get(config.name, {})
    model = provider_models.get(normalized_role)
    if model is None:
        supported = ", ".join(sorted(provider_models)) or "none"
        raise ValueError(
            f"Unsupported model role '{normalized_role}' for provider '{config.name}'. "
            f"Use one of: {supported}."
        )
    return model


def build_chat_llm(
    provider: str | None = None,
    model: str | None = None,
    **kwargs,
) -> tuple[Any, ProviderConfig]:

    load_local_env()
    config = get_provider_config(provider)
    api_key = os.getenv(config.env_var)

    if not api_key:
        raise EnvironmentError(
            f"{config.env_var} is not set. Set DEMO_LLM_PROVIDER={config.name} and provide the matching API key before running this example."
        )

    if config.name == "gemini":
        from langchain_google_genai import ChatGoogleGenerativeAI

        llm = ChatGoogleGenerativeAI(
            model=model or config.model,
            google_api_key=api_key,
            **kwargs,
        )
    else:
        from langchain_openai import ChatOpenAI

        llm = ChatOpenAI(
            model=model or config.model,
            api_key=api_key,
            base_url=config.base_url,
            **kwargs,
        )
    return llm, config


def build_gemini_client():
    from google import genai

    load_local_env()
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise EnvironmentError(
            "GEMINI_API_KEY is not set. Add it to .env before running Gemini calls."
        )
    return genai.Client(api_key=api_key)
