from fastapi import APIRouter

from app.config import get_settings
from app.llm.exceptions import LLMError
from app.llm.factory import get_llm_provider

router = APIRouter(prefix="/api/health", tags=["health"])


@router.get("/llm")
def llm_health() -> dict:
    settings = get_settings()
    config = settings.llm_config
    result = {
        "provider": config.provider,
        "model": config.model,
        "configured": config.is_configured,
        "connected": False,
        "model_available": False,
        "generation_enabled": settings.llm_require_generation,
    }
    if not config.is_configured:
        result["error"] = {
            "code": "LLM_CONFIGURATION_ERROR",
            "message": f"{config.missing_setting} is not configured.",
        }
        return result

    try:
        provider = get_llm_provider(settings)
        result.update(provider.health_check())
    except LLMError as error:
        result["error"] = {"code": error.code, "message": str(error)}
    except Exception as error:
        result["error"] = {
            "code": "LLM_PROVIDER_UNAVAILABLE",
            "message": f"Health check failed: {type(error).__name__}",
        }
    return result
