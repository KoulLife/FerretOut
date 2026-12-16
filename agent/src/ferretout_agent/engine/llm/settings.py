"""LLM 설정. 환경 변수(FERRETOUT_LLM_*)에서 읽는다."""

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class LLMSettings(BaseSettings):
    """어떤 모델을 어떻게 부를지."""

    model_config = SettingsConfigDict(env_prefix="FERRETOUT_LLM_")

    model: str  # litellm 모델 이름. 예: "anthropic/claude-...", "bedrock/...", "openai/..."
    api_key: SecretStr | None = None
    api_base: str | None = None  # 온프레미스·프록시 주소
    reasoning_effort: str | None = None  # thinking 정책. None이면 끈다
    timeout: float = 120.0
    num_retries: int = 2
