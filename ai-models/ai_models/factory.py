"""
Build LangChain chat and embedding models from settings.
"""

import logging
import os
from typing import Any, Dict, Optional

from langchain.chat_models import init_chat_model
from langchain.embeddings import init_embeddings
from langchain_core.embeddings import Embeddings
from langchain_core.language_models import BaseChatModel

from ai_models.settings import (
    ChatModelSettings,
    EmbeddingSettings,
    load_chat_settings,
    load_embedding_settings,
)

logger = logging.getLogger(__name__)

# Current Claude models think before answering, and thinking counts toward
# max_tokens, so a small cap cuts answers off. Used when LLM_MAX_TOKENS is unset.
ANTHROPIC_DEFAULT_MAX_TOKENS = 16000


def _base_url_kwargs(provider: str, base_url: Optional[str]) -> Dict[str, Any]:
    if not base_url:
        return {}
    kwargs: Dict[str, Any] = {"base_url": base_url}
    # The OpenAI client refuses to start without a key, but local
    # OpenAI-compatible servers (LM Studio, vLLM, ...) don't check it.
    if provider == "openai" and not os.environ.get("OPENAI_API_KEY", "").strip():
        kwargs["api_key"] = "not-needed"
    return kwargs


def _chat_kwargs(s: ChatModelSettings) -> Dict[str, Any]:
    kwargs = _base_url_kwargs(s.provider, s.base_url)

    if s.temperature is not None:
        if s.provider == "anthropic":
            logger.warning("LLM_TEMPERATURE is ignored for anthropic: current Claude models reject it")
        else:
            kwargs["temperature"] = s.temperature

    max_tokens = s.max_tokens
    if max_tokens is None and s.provider == "anthropic":
        max_tokens = ANTHROPIC_DEFAULT_MAX_TOKENS
    if max_tokens is not None:
        # Ollama calls this option num_predict.
        kwargs["num_predict" if s.provider == "ollama" else "max_tokens"] = max_tokens

    return kwargs


def create_chat_model(settings: Optional[ChatModelSettings] = None) -> BaseChatModel:
    """Create the chat model described by `settings` (default: from the environment)."""
    s = settings or load_chat_settings()
    logger.info(f"Chat model: {s.provider}:{s.model}" + (f" at {s.base_url}" if s.base_url else ""))
    return init_chat_model(s.model, model_provider=s.provider, **_chat_kwargs(s))


def create_embeddings(settings: Optional[EmbeddingSettings] = None) -> Embeddings:
    """Create the embedding model described by `settings` (default: from the environment)."""
    s = settings or load_embedding_settings()
    kwargs = _base_url_kwargs(s.provider, s.base_url)
    if s.base_url and s.provider == "openai":
        # OpenAI-compatible servers expect plain text, not OpenAI's token IDs.
        kwargs["check_embedding_ctx_length"] = False
    logger.info(f"Embedding model: {s.provider}:{s.model}" + (f" at {s.base_url}" if s.base_url else ""))
    return init_embeddings(s.model, provider=s.provider, **kwargs)
