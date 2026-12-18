"""Tests for model selection. No network calls: models are only constructed."""

import pytest
from langchain_anthropic import ChatAnthropic
from langchain_ollama import ChatOllama, OllamaEmbeddings
from langchain_openai import ChatOpenAI, OpenAIEmbeddings

from ai_models import (
    ModelConfigError,
    create_chat_model,
    create_embeddings,
    load_chat_settings,
    load_embedding_settings,
)


@pytest.fixture(autouse=True)
def clean_env(monkeypatch):
    for name in (
        "LLM_PROVIDER", "LLM_MODEL", "LLM_BASE_URL", "LLM_TEMPERATURE", "LLM_MAX_TOKENS",
        "EMBEDDING_PROVIDER", "EMBEDDING_MODEL", "EMBEDDING_BASE_URL",
        "OPENAI_API_KEY", "ANTHROPIC_API_KEY",
    ):
        monkeypatch.delenv(name, raising=False)


# --- settings -----------------------------------------------------------------

def test_provider_defaults_to_ollama():
    s = load_chat_settings({"LLM_MODEL": "llama3.2"})
    assert (s.provider, s.model, s.base_url) == ("ollama", "llama3.2", None)


def test_unknown_provider_is_rejected():
    with pytest.raises(ModelConfigError, match="LLM_PROVIDER"):
        load_chat_settings({"LLM_PROVIDER": "nope", "LLM_MODEL": "x"})


def test_anthropic_embeddings_are_rejected():
    with pytest.raises(ModelConfigError, match="EMBEDDING_PROVIDER"):
        load_embedding_settings({"EMBEDDING_PROVIDER": "anthropic", "EMBEDDING_MODEL": "x"})


def test_model_is_required():
    with pytest.raises(ModelConfigError, match="LLM_MODEL"):
        load_chat_settings({"LLM_PROVIDER": "ollama"})


def test_api_key_is_required_for_hosted_providers():
    with pytest.raises(ModelConfigError, match="ANTHROPIC_API_KEY"):
        load_chat_settings({"LLM_PROVIDER": "anthropic", "LLM_MODEL": "claude-opus-5-5"})
    with pytest.raises(ModelConfigError, match="OPENAI_API_KEY"):
        load_embedding_settings({"EMBEDDING_PROVIDER": "openai", "EMBEDDING_MODEL": "text-embedding-3-large"})


def test_openai_compatible_server_needs_no_key():
    s = load_chat_settings({"LLM_PROVIDER": "openai", "LLM_MODEL": "qwen", "LLM_BASE_URL": "http://lmstudio:1234/v1"})
    assert s.base_url == "http://lmstudio:1234/v1"


def test_bad_number_is_rejected():
    with pytest.raises(ModelConfigError, match="LLM_MAX_TOKENS"):
        load_chat_settings({"LLM_MODEL": "llama3.2", "LLM_MAX_TOKENS": "lots"})


def test_embedding_slug_is_sql_safe():
    s = load_embedding_settings({"EMBEDDING_MODEL": "nomic-embed-text:v1.5"})
    assert s.slug == "ollama_nomic_embed_text_v1_5"


# --- factory --------------------------------------------------------------------

def test_ollama_chat_model(monkeypatch):
    monkeypatch.setenv("LLM_MODEL", "llama3.2")
    monkeypatch.setenv("LLM_BASE_URL", "http://ollama:11434")
    monkeypatch.setenv("LLM_TEMPERATURE", "0.3")
    monkeypatch.setenv("LLM_MAX_TOKENS", "500")
    llm = create_chat_model()
    assert isinstance(llm, ChatOllama)
    assert (llm.model, llm.base_url, llm.temperature, llm.num_predict) == (
        "llama3.2", "http://ollama:11434", 0.3, 500)


def test_openai_chat_model(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "openai")
    monkeypatch.setenv("LLM_MODEL", "gpt-4o-mini")
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
    monkeypatch.setenv("LLM_MAX_TOKENS", "500")
    llm = create_chat_model()
    assert isinstance(llm, ChatOpenAI)
    assert (llm.model_name, llm.max_tokens) == ("gpt-4o-mini", 500)


def test_anthropic_chat_model_drops_temperature_and_raises_token_cap(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "anthropic")
    monkeypatch.setenv("LLM_MODEL", "claude-opus-5-5")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-ant-test")
    monkeypatch.setenv("LLM_TEMPERATURE", "0.3")
    llm = create_chat_model()
    assert isinstance(llm, ChatAnthropic)
    assert llm.model == "claude-opus-5-5"
    assert llm.temperature is None
    assert llm.max_tokens == 16000


def test_ollama_embeddings(monkeypatch):
    monkeypatch.setenv("EMBEDDING_MODEL", "nomic-embed-text")
    monkeypatch.setenv("EMBEDDING_BASE_URL", "http://ollama:11434")
    emb = create_embeddings()
    assert isinstance(emb, OllamaEmbeddings)
    assert (emb.model, emb.base_url) == ("nomic-embed-text", "http://ollama:11434")


def test_openai_compatible_embeddings_send_plain_text(monkeypatch):
    monkeypatch.setenv("EMBEDDING_PROVIDER", "openai")
    monkeypatch.setenv("EMBEDDING_MODEL", "text-embedding-nomic")
    monkeypatch.setenv("EMBEDDING_BASE_URL", "http://lmstudio:1234/v1")
    emb = create_embeddings()
    assert isinstance(emb, OpenAIEmbeddings)
    assert emb.check_embedding_ctx_length is False
