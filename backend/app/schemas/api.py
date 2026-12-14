from pydantic import BaseModel, Field, HttpUrl


class RepositoryCreate(BaseModel):
    url: HttpUrl


class RepositorySummary(BaseModel):
    id: str
    name: str
    url: str
    status: str
    indexed_at: str | None = None
    total_files: int = 0
    total_chunks: int = 0
    total_imports: int = 0
    total_function_calls: int = 0
    error: str | None = None


class ChatRequest(BaseModel):
    repository_id: str
    question: str = Field(min_length=3, max_length=4000)
    use_graph_context: bool = True


class Citation(BaseModel):
    file_path: str
    start_line: int
    end_line: int
    name: str
    chunk_id: str


class TokenUsage(BaseModel):
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0


class ChatResponse(BaseModel):
    answer: str
    citations: list[Citation]
    retrieval_mode: str
    generation_note: str | None = None
    provider: str
    model: str
    generation_status: str
    latency_ms: float
    usage: TokenUsage


class SourceResponse(BaseModel):
    file_path: str
    start_line: int
    end_line: int
    name: str
    code: str
