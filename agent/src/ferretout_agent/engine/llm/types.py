"""LLM 호출에 쓰는 공통 데이터 모양. 에이전트 루프는 litellm 형식이 아니라 이 타입만 다룬다."""

from enum import StrEnum
from typing import Any, Literal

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


class TextPart(BaseModel):
    """메시지 조각: 글."""

    type: Literal["text"] = "text"
    text: str


class ImagePart(BaseModel):
    """메시지 조각: 이미지. url에는 인터넷 주소나 data:image/...;base64,... 를 넣는다."""

    type: Literal["image"] = "image"
    url: str
    detail: str = "auto"  # 해상도: low / high / auto


class FilePart(BaseModel):
    """메시지 조각: PDF 같은 문서. data에는 data:application/pdf;base64,... 를 넣는다."""

    type: Literal["file"] = "file"
    data: str
    filename: str | None = None


ContentPart = TextPart | ImagePart | FilePart


class Message(BaseModel):
    """대화 메시지 한 개."""

    role: Role
    content: str | list[ContentPart] | None = None  # 글만이면 문자열, 이미지·문서가 섞이면 조각 목록
    tool_calls: list[ToolCall] = []
    tool_call_id: str | None = None  # role이 TOOL일 때, 어떤 호출에 대한 결과인지
    reasoning_content: str | None = None  # thinking 텍스트. 읽기용 (모든 제공자)
    thinking_blocks: list[dict[str, Any]] | None = None  # thinking 블록. 돌려보내기용 (Anthropic). 서명이 있어 그대로 보관한다
    refusal: str | None = None  # 모델이 답을 거부했을 때 그 사유


class ToolSpec(BaseModel):
    """모델에게 알려 주는 도구 정의."""

    name: str
    description: str
    parameters: dict[str, Any]  # JSON Schema


class Usage(BaseModel):
    """토큰 사용량. 캐시 적중 여부를 여기서 확인한다."""

    input_tokens: int = 0
    output_tokens: int = 0
    total_tokens: int = 0
    cache_read_tokens: int = 0
    cache_write_tokens: int = 0


class ChatResponse(BaseModel):
    """LLM 응답 한 번."""

    message: Message
    usage: Usage
    finish_reason: str | None = None
