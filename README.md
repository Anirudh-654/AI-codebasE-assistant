# AI Codebase Assistant

An end-to-end RAG application for understanding GitHub repositories. It indexes source code, combines semantic and BM25 retrieval, expands context through dependency/function-call graphs, and returns grounded answers with clickable source citations.

## Run with Docker

1. Copy `backend/.env.example` to `backend/.env`.
2. Configure an LLM in that file. Strict generation is enabled by default; chat requests fail clearly if the selected provider cannot generate an answer.
3. Run `docker compose up --build`.
4. Open `http://localhost:5173`.

The API documentation is available at `http://localhost:8000/docs`.

## LLM providers

The backend supports provider-specific official SDKs:

- OpenAI (`LLM_PROVIDER=openai`)
- Groq (`LLM_PROVIDER=groq`)
- Google Gemini (`LLM_PROVIDER=gemini`)
- Ollama (`LLM_PROVIDER=ollama`)

Set the provider-specific key and model in `backend/.env`. Only the selected
cloud provider key is required. Ollama does not require an API key.

Example Groq configuration:

```text
LLM_PROVIDER=groq
GROQ_API_KEY=your-groq-key
GROQ_MODEL=llama-3.3-70b-versatile
```

The Gemini, OpenAI, and Ollama examples are in `backend/.env.example`. Provider
models can change; select a model available to your account or local Ollama
installation.

### Ollama connectivity

When running the backend directly on Windows, Ollama is reachable at
`http://localhost:11434` because both processes share the Windows host network.

When the backend runs inside Docker Desktop, `localhost` refers to the backend
container itself. Use `http://host.docker.internal:11434` so the container can
reach Ollama on the Windows host:

```text
LLM_PROVIDER=ollama
OLLAMA_BASE_URL=http://host.docker.internal:11434
OLLAMA_MODEL=llama3.1
```

Pull the model on the Windows host before starting a chat:

```text
ollama pull llama3.1
```

`GET /api/health/llm` reports selected provider/model, configuration validity,
connectivity, model availability, and generation mode without exposing secrets.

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
