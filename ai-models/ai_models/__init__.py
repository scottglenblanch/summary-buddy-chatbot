"""
Chat and embedding models for Summary Buddy, selected from environment variables.

    from ai_models import create_chat_model, create_embeddings

    llm = create_chat_model()          # LangChain BaseChatModel
    embeddings = create_embeddings()   # LangChain Embeddings

See settings.py for the environment variables that pick the provider and model.
"""

from ai_models.factory import create_chat_model, create_embeddings
from ai_models.settings import (
    ChatModelSettings,
    EmbeddingSettings,
    ModelConfigError,
    load_chat_settings,
    load_embedding_settings,
)

__all__ = [
    "ChatModelSettings",
    "EmbeddingSettings",
    "ModelConfigError",
    "create_chat_model",
    "create_embeddings",
    "load_chat_settings",
    "load_embedding_settings",
]
