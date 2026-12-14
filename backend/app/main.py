from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.routes.chat import router as chat_router
from app.routes.health import router as health_router
from app.routes.repository import router as repository_router

settings = get_settings()
app = FastAPI(
    title="AI Codebase Assistant API",
    description="Repository ingestion, grounded code retrieval, and architecture exploration.",
    version="1.0.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(repository_router)
app.include_router(chat_router)
app.include_router(health_router)


@app.get("/health", tags=["system"])
def health_check() -> dict:
    llm_config = settings.llm_config
    return {
        "status": "healthy",
        "llm_configured": llm_config.is_configured,
        "provider": llm_config.provider,
        "model": llm_config.model,
    }
