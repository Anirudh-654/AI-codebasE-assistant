from app.config import Settings


def test_openai_legacy_settings_remain_supported() -> None:
    settings = Settings(
        _env_file=None,
        openai_api_key="legacy-key",
        openai_model="legacy-model",
    )

    config = settings.llm_config

    assert config.provider == "openai"
    assert config.api_key == "legacy-key"
    assert config.model == "legacy-model"
    assert config.base_url is None
    assert config.timeout_seconds == 45.0
    assert config.max_retries == 2


def test_provider_preset_supplies_openai_compatible_base_url() -> None:
    settings = Settings(
        _env_file=None,
        llm_provider="groq",
        llm_api_key="groq-key",
        llm_model="groq-model",
    )

    config = settings.llm_config

    assert config.provider == "groq"
    assert config.api_key == "groq-key"
    assert config.model == "groq-model"
    assert config.base_url == "https://api.groq.com/openai/v1"


def test_ollama_uses_local_base_url_and_placeholder_key() -> None:
    settings = Settings(
        _env_file=None,
        llm_provider="ollama",
        llm_model="llama3.1",
    )

    config = settings.llm_config

    assert config.provider == "ollama"
    assert config.api_key == "ollama"
    assert config.model == "llama3.1"
    assert config.base_url == "http://localhost:11434"


def test_custom_base_url_overrides_provider_preset() -> None:
    settings = Settings(
        _env_file=None,
        llm_provider="groq",
        llm_api_key="key",
        llm_model="model",
        llm_base_url="https://example.test/v1",
    )

    assert settings.llm_config.base_url == "https://example.test/v1"


def test_google_host_url_is_normalized_to_openai_compatible_endpoint() -> None:
    settings = Settings(
        _env_file=None,
        llm_provider="google",
        llm_api_key="key",
        llm_model="model",
        llm_base_url="https://generativelanguage.googleapis.com",
    )

    assert settings.llm_config.base_url == (
        "https://generativelanguage.googleapis.com"
    )


def test_custom_provider_requires_base_url() -> None:
    settings = Settings(
        _env_file=None,
        llm_provider="custom",
        llm_api_key="key",
        llm_model="model",
    )

    config = settings.llm_config

    assert config.missing_setting == "base URL"
    assert config.is_configured is False


def test_llm_request_limits_are_configurable() -> None:
    settings = Settings(
        _env_file=None,
        llm_provider="groq",
        llm_api_key="key",
        llm_model="model",
        llm_timeout_seconds=12.5,
        llm_max_retries=4,
    )

    config = settings.llm_config

    assert config.timeout_seconds == 12.5
    assert config.max_retries == 4


def test_provider_must_be_explicitly_configured() -> None:
    settings = Settings(_env_file=None)

    config = settings.llm_config

    assert config.provider == "not-configured"
    assert config.missing_setting == "provider"
    assert config.is_configured is False
