"""LLM 설정. 환경 변수(FERRETOUT_LLM_*)와 .env 파일에서 읽는다.

같은 값이 둘 다 있으면 환경 변수가 이긴다.
"""

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class LLMSettings(BaseSettings):
    """어떤 모델을 어떻게 부를지."""

    model_config = SettingsConfigDict(
        env_prefix="FERRETOUT_LLM_",
        env_file=".env",  # 실행하는 폴더(agent/)의 .env
        env_file_encoding="utf-8",
        env_ignore_empty=True,  # .env에 비워 둔 줄(KEY=)은 없는 것으로 본다. 빈 문자열이 주소나 키로 들어가지 않게
        extra="ignore",  # .env에 다른 설정이 섞여 있어도 오류 내지 않는다
    )

    model: str  # litellm 모델 이름. 예: "anthropic/claude-...", "bedrock/...", "openai/..."
    api_key: SecretStr | None = None
    api_base: str | None = None  # 온프레미스·프록시 주소
    reasoning_effort: str | None = None  # thinking 정책. None이면 끈다
    timeout: float = 120.0
    num_retries: int = 2
