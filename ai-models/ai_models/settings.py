"""
Read model configuration from environment variables.

Chat model:
    LLM_PROVIDER      ollama | openai | anthropic            (default: ollama)
    LLM_MODEL         model name for that provider           (required)
    LLM_BASE_URL      server URL; for ollama, or for any OpenAI-compatible
                      server (LM Studio, vLLM, ...) with LLM_PROVIDER=openai
    LLM_TEMPERATURE   optional; ignored for anthropic (current Claude models reject it)
    LLM_MAX_TOKENS    optional cap on answer length

Embedding model:
    EMBEDDING_PROVIDER  ollama | openai                      (default: ollama)
    EMBEDDING_MODEL     model name for that provider         (required)
    EMBEDDING_BASE_URL  server URL, as for LLM_BASE_URL

API keys use each provider's standard variable: OPENAI_API_KEY, ANTHROPIC_API_KEY.
Ollama needs no key.
"""

import os
import re
from dataclasses import dataclass
from typing import Mapping, Optional

CHAT_PROVIDERS = ("ollama", "openai", "anthropic")
EMBEDDING_PROVIDERS = ("ollama", "openai")

# Providers that need an API key, and the variable each one reads.
API_KEY_VARS = {
    "openai": "OPENAI_API_KEY",
    "anthropic": "ANTHROPIC_API_KEY",
}


class ModelConfigError(ValueError):
    """The environment does not describe a usable model."""


@dataclass(frozen=True)
class ChatModelSettings:
    provider: str
    model: str
    base_url: Optional[str] = None
    temperature: Optional[float] = None
    max_tokens: Optional[int] = None


@dataclass(frozen=True)
class EmbeddingSettings:
    provider: str
    model: str
    base_url: Optional[str] = None

    @property
    def slug(self) -> str:
        """A short, SQL-safe identifier for this embedding model.

        Vectors from different embedding models can't be mixed, so callers use
        this to keep a separate vector collection per model.
        """
        return re.sub(r"[^a-z0-9]+", "_", f"{self.provider}_{self.model}".lower()).strip("_")


def _get(env: Mapping[str, str], name: str) -> Optional[str]:
    value = env.get(name, "").strip()
    return value or None


def _number(env: Mapping[str, str], name: str, kind):
    raw = _get(env, name)
    if raw is None:
        return None
    try:
        return kind(raw)
    except ValueError:
        raise ModelConfigError(f"{name} must be a {kind.__name__}, got {raw!r}") from None


def _provider(env: Mapping[str, str], name: str, allowed) -> str:
    provider = (_get(env, name) or "ollama").lower()
    if provider not in allowed:
        raise ModelConfigError(f"{name}={provider!r} is not supported; use one of: {', '.join(allowed)}")
    return provider


def _require_model(env: Mapping[str, str], name: str, provider: str) -> str:
    model = _get(env, name)
    if model is None:
        raise ModelConfigError(f"{name} must be set (the {provider} model to use)")
    return model


def _require_api_key(env: Mapping[str, str], provider: str, base_url: Optional[str]) -> None:
    key_var = API_KEY_VARS.get(provider)
    # An OpenAI-compatible local server (base_url set) usually needs no key.
    if key_var is None or (provider == "openai" and base_url):
        return
    if _get(env, key_var) is None:
        raise ModelConfigError(f"{key_var} must be set to use provider {provider!r}")


def load_chat_settings(env: Optional[Mapping[str, str]] = None) -> ChatModelSettings:
    env = os.environ if env is None else env
    provider = _provider(env, "LLM_PROVIDER", CHAT_PROVIDERS)
    base_url = _get(env, "LLM_BASE_URL")
    _require_api_key(env, provider, base_url)
    return ChatModelSettings(
        provider=provider,
        model=_require_model(env, "LLM_MODEL", provider),
        base_url=base_url,
        temperature=_number(env, "LLM_TEMPERATURE", float),
        max_tokens=_number(env, "LLM_MAX_TOKENS", int),
    )


def load_embedding_settings(env: Optional[Mapping[str, str]] = None) -> EmbeddingSettings:
    env = os.environ if env is None else env
    provider = _provider(env, "EMBEDDING_PROVIDER", EMBEDDING_PROVIDERS)
    base_url = _get(env, "EMBEDDING_BASE_URL")
    _require_api_key(env, provider, base_url)
    return EmbeddingSettings(
        provider=provider,
        model=_require_model(env, "EMBEDDING_MODEL", provider),
        base_url=base_url,
    )
