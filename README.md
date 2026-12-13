# AI Codebase Assistant

An end-to-end RAG application for understanding GitHub repositories. It indexes source code, combines semantic and BM25 retrieval, expands context through dependency/function-call graphs, and returns grounded answers with clickable source citations.

## Run with Docker

1. Copy `backend/.env.example` to `backend/.env`.
2. Optionally configure an LLM in that file for generated natural-language answers. The default remains OpenAI, and `OPENAI_API_KEY` is still supported. Without a configured provider, the assistant returns an inspectable extractive answer from retrieved code.
3. Run `docker compose up --build`.
4. Open `http://localhost:5173`.

The API documentation is available at `http://localhost:8000/docs`.

## LLM providers

The backend uses the OpenAI-compatible chat-completions API and can connect to:

- OpenAI (`LLM_PROVIDER=openai`)
- Groq (`LLM_PROVIDER=groq`)
- OpenRouter (`LLM_PROVIDER=openrouter`)
- Google Gemini (`LLM_PROVIDER=google`)
- Ollama (`LLM_PROVIDER=ollama`)
- A custom OpenAI-compatible endpoint (`LLM_PROVIDER=custom`)

Set `LLM_API_KEY`, `LLM_MODEL`, and optionally `LLM_BASE_URL` in `backend/.env`.
Provider presets supply the base URL for Groq, OpenRouter, Google Gemini, and Ollama.
For a custom endpoint, set `LLM_BASE_URL`. Ollama uses a local placeholder API key,
so only `LLM_MODEL` is required.

Example Groq configuration:

```text
LLM_PROVIDER=groq
LLM_API_KEY=your-groq-key
LLM_MODEL=llama-3.1-8b-instant
```

The exact models available on a provider's free tier can change. Check the provider's
current model list and set `LLM_MODEL` to a model available to your account.

## Local development

Start Qdrant with `docker compose up qdrant`, install `backend/requirements.txt` into a supported Python 3.11+ environment, then run:

```text
uvicorn app.main:app --reload --app-dir backend
```

For the UI:

```text
cd frontend
npm install
npm run dev
```

## API surface

- `POST /repositories` - clone, parse, embed, and index a GitHub repository.
- `GET /repositories` - list indexed repositories and their statistics.
- `POST /chat` - answer a repository question with source citations.
- `GET /repositories/{id}/sources` - retrieve code for the explorer.
- `GET /repositories/{id}/architecture` - retrieve dependency and function-call relationships.
