"""LiteLLMProvider: 중간 계층의 구현. 정책을 적용하고 litellm을 부른다."""

from typing import Any

from ferretout_agent.engine.llm import policies
from ferretout_agent.engine.llm.errors import from_litellm
from ferretout_agent.engine.llm.provider import LLMProvider
from ferretout_agent.engine.llm.settings import LLMSettings
from ferretout_agent.engine.llm.types import ChatResponse, Message, ToolSpec


class LiteLLMProvider(LLMProvider):
    """litellm으로 모든 제공자를 부른다."""

    def __init__(self, settings: LLMSettings) -> None:
        """설정을 받고, 시작 시점에 도구 호출 지원 여부를 확인한다."""
        self._settings = settings
        policies.ensure_tool_support(settings.model)

    def chat(
        self,
        messages: list[Message],
        tools: list[ToolSpec] | None = None,
    ) -> ChatResponse:
        """정책 적용 → litellm 형식 변환 → litellm.completion → ChatResponse.

        litellm 오류는 from_litellm으로 우리 오류 타입으로 바꿔 던진다.
        """
        raise NotImplementedError

    def _to_litellm_messages(self, messages: list[Message]) -> list[dict[str, Any]]:
        """우리 Message를 litellm(OpenAI 형식) 메시지로 바꾼다."""
        raise NotImplementedError

    def _to_litellm_tools(self, tools: list[ToolSpec]) -> list[dict[str, Any]]:
        """우리 ToolSpec을 litellm(OpenAI 형식) tools로 바꾼다."""
        raise NotImplementedError

    def _from_litellm_response(self, response: Any) -> ChatResponse:
        """litellm 응답을 ChatResponse로 바꾼다. 캐시 토큰 수도 Usage에 담는다."""
        raise NotImplementedError
