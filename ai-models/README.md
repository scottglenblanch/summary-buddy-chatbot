# ai-models

Picks the chat model and the embedding model from environment variables, so the
api-server can run on local models (Ollama), Claude, or OpenAI without code changes.
Built on LangChain's `init_chat_model` and `init_embeddings`.

This project also runs the local model server (Ollama) in Docker.

## Run local models

```bash
nx run ai-models:up      # starts Ollama and downloads the models named in ../.env
```

The first run downloads the models (about 2 GB for `llama3.2`), so the
`summary-buddy-ollama-pull-dev` container takes a while before it prints
`Models ready.` Downloads are kept in a Docker volume. Without a GPU, small models
like `llama3.2` (3B) are usable; 7–8B models are slow. With an NVIDIA GPU,
uncomment `gpus: all` in `compose.dev.yml`.

## Configuration

Set in the root `.env` (Docker) or `api-server/.env` + `api-server/config/*.yaml`
(running the api-server directly):

| Variable | Values | Notes |
|---|---|---|
| `LLM_PROVIDER` | `ollama` (default), `anthropic`, `openai` | `openai` also covers OpenAI-compatible servers (LM Studio, vLLM) via `LLM_BASE_URL` |
| `LLM_MODEL` | e.g. `llama3.2`, `claude-opus-5-5`, `gpt-4o-mini` | required |
| `LLM_BASE_URL` | e.g. `http://ollama:11434` | leave empty for Anthropic and OpenAI |
| `LLM_TEMPERATURE` | e.g. `0.3` | optional; ignored for Anthropic (current Claude models reject it) |
| `LLM_MAX_TOKENS` | e.g. `500` | optional; defaults to 16000 for Anthropic, since Claude's thinking counts toward it |
| `EMBEDDING_PROVIDER` | `ollama` (default), `openai` | Anthropic has no embedding model |
| `EMBEDDING_MODEL` | e.g. `nomic-embed-text`, `text-embedding-3-large` | required |
| `EMBEDDING_BASE_URL` | e.g. `http://ollama:11434` | leave empty for OpenAI |
| `ANTHROPIC_API_KEY`, `OPENAI_API_KEY` | | only for the hosted provider you choose |

Example: Claude for answers, local embeddings:

```bash
LLM_PROVIDER=anthropic
LLM_MODEL=claude-opus-5-5
LLM_BASE_URL=
ANTHROPIC_API_KEY=...
EMBEDDING_PROVIDER=ollama
EMBEDDING_MODEL=nomic-embed-text
EMBEDDING_BASE_URL=http://ollama:11434
```

**Changing the embedding model** starts a new, empty vector collection
(`summary_buddy__<provider>_<model>`), because vectors from different models can't
be compared. Re-upload your documents after switching.

## Use from Python

```python
from ai_models import create_chat_model, create_embeddings

llm = create_chat_model()          # LangChain BaseChatModel
embeddings = create_embeddings()   # LangChain Embeddings
```

## Develop

```bash
nx run ai-models:install
nx run ai-models:test
```

The api-server installs this package from `../ai-models` (`[tool.uv.sources]` locally,
an extra Docker build context in Docker). Its dev container mounts `ai_models/`, so
edits apply after restarting the backend, without a rebuild.
