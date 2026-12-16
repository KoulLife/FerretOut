"""LLMProvider 인터페이스. 에이전트 루프가 아는 유일한 LLM 타입이다."""

from abc import ABC, abstractmethod

from ferretout_agent.engine.llm.types import ChatResponse, Message, ToolSpec


class LLMProvider(ABC):
    """메시지를 받아 LLM 응답을 돌려준다."""

    @abstractmethod
    def chat(
        self,
        messages: list[Message],
        tools: list[ToolSpec] | None = None,
    ) -> ChatResponse:
        """대화 기록과 쓸 수 있는 도구를 보내고 응답 한 번을 받는다."""
        ...
