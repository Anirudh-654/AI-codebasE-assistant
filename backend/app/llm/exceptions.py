class LLMError(Exception):
    code = "LLM_ERROR"


class LLMConfigurationError(LLMError):
    code = "LLM_CONFIGURATION_ERROR"


class LLMProviderUnavailableError(LLMError):
    code = "LLM_PROVIDER_UNAVAILABLE"


class LLMAuthenticationError(LLMError):
    code = "LLM_AUTHENTICATION_FAILED"


class LLMRateLimitError(LLMError):
    code = "LLM_RATE_LIMITED"


class LLMTimeoutError(LLMError):
    code = "LLM_TIMEOUT"


class LLMModelNotFoundError(LLMError):
    code = "LLM_MODEL_NOT_FOUND"


class LLMEmptyResponseError(LLMError):
    code = "LLM_EMPTY_RESPONSE"


class LLMConnectionError(LLMError):
    code = "LLM_CONNECTION_FAILED"
