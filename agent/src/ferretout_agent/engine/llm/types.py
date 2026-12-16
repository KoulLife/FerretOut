"""LLM 호출에 쓰는 공통 데이터 모양. 에이전트 루프는 litellm 형식이 아니라 이 타입만 다룬다."""

from enum import StrEnum
from typing import Any

from pydantic import BaseModel


class Role(StrEnum):
    """메시지를 보낸 쪽."""

    SYSTEM = "system"
    USER = "user"
    ASSISTANT = "assistant"
    TOOL = "tool"


class ToolCall(BaseModel):
    """모델이 요청한 도구 호출 한 건."""

    id: str
    name: str
    arguments: dict[str, Any]


class Message(BaseModel):
    """대화 메시지 한 개."""

    role: Role
    content: str | None = None
    tool_calls: list[ToolCall] = []
    tool_call_id: str | None = None  # role이 TOOL일 때, 어떤 호출에 대한 결과인지
    reasoning: Any | None = None  # 모델의 thinking 내용. 도구 사용 시 그대로 돌려보내야 한다


class ToolSpec(BaseModel):
    """모델에게 알려 주는 도구 정의."""

    name: str
    description: str
    parameters: dict[str, Any]  # JSON Schema


class Usage(BaseModel):
    """토큰 사용량. 캐시 적중 여부를 여기서 확인한다."""

    input_tokens: int = 0
    output_tokens: int = 0
    cache_read_tokens: int = 0
    cache_write_tokens: int = 0


class ChatResponse(BaseModel):
    """LLM 응답 한 번."""

    message: Message
    usage: Usage
    finish_reason: str | None = None
