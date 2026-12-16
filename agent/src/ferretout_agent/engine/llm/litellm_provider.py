"""LiteLLMProvider: 중간 계층의 구현. 정책을 적용하고 litellm을 부른다."""

import json
from typing import Any

import litellm

from ferretout_agent.engine.llm import policies
from ferretout_agent.engine.llm.errors import LLMError, from_litellm
from ferretout_agent.engine.llm.provider import LLMProvider
from ferretout_agent.engine.llm.settings import LLMSettings
from ferretout_agent.engine.llm.types import (
    ChatResponse,
    ContentPart,
    ImagePart,
    Message,
    Role,
    TextPart,
    ToolCall,
    ToolSpec,
    Usage,
)


class LiteLLMProvider(LLMProvider):
    """litellm으로 모든 제공자를 부른다."""

    def __init__(self, settings: LLMSettings) -> None:
        """설정을 받는다. 도구 호출 지원 여부는 확인하지 않는다. (HolmesGPT와 같은 방식)"""
        self._settings = settings
        # Claude thinking + 도구 왕복 같은 제공자별 규칙에 맞게 litellm이 메시지를 고쳐 보내게 한다.
        # litellm 전역 설정이다. (HolmesGPT와 같음)
        litellm.modify_params = True

    def chat(
        self,
        messages: list[Message],
        tools: list[ToolSpec] | None = None,
    ) -> ChatResponse:
        """정책 적용 → litellm 형식 변환 → litellm.completion → ChatResponse.

        litellm 오류는 from_litellm으로 우리 오류 타입으로 바꿔 던진다.
        """
        s = self._settings
        kwargs: dict[str, Any] = {
            "model": s.model,
            "messages": self._to_litellm_messages(messages),
            "timeout": s.timeout,
            "num_retries": s.num_retries,
            "drop_params": True,  # 모델이 모르는 파라미터는 litellm이 뺀다 (ADR 0007)
            **policies.cache_options(s.model),
        }
        if s.api_key is not None:
            kwargs["api_key"] = s.api_key.get_secret_value()
        if s.api_base is not None:
            kwargs["base_url"] = s.api_base
        if s.reasoning_effort is not None:
            kwargs["reasoning_effort"] = s.reasoning_effort
            kwargs["allowed_openai_params"] = ["reasoning_effort"]
        if tools is not None:  # 도구 없이 부르면(None) tools를 보내지 않는다
            kwargs["tools"] = self._to_litellm_tools(tools)
            if tools:
                kwargs["tool_choice"] = "auto"

        try:
            response = litellm.completion(**kwargs)
        except Exception as e:
            raise from_litellm(e) from e
        return self._from_litellm_response(response)

    @staticmethod
    def _to_litellm_messages(messages: list[Message]) -> list[dict[str, Any]]:
        """우리 Message를 litellm(OpenAI 형식) 메시지로 바꾼다.

        값이 없는 필드는 보내지 않는다. reasoning_content, thinking_blocks, refusal은
        있으면 다시 보낸다. (HolmesGPT와 같은 방식)
        """
        return [_message_to_dict(m) for m in messages]

    @staticmethod
    def _to_litellm_tools(tools: list[ToolSpec]) -> list[dict[str, Any]]:
        """우리 ToolSpec을 litellm(OpenAI 형식) tools로 바꾼다. 0개면 빈 목록."""
        return [
            {
                "type": "function",
                "function": {
                    "name": t.name,
                    "description": t.description,
                    "parameters": t.parameters,
                },
            }
            for t in tools
        ]

    @staticmethod
    def _from_litellm_response(response: Any) -> ChatResponse:
        """litellm 응답을 ChatResponse로 바꾼다. 캐시 토큰 수도 Usage에 담는다.

        도구 인자가 깨진 JSON이면 LLMError를 던진다.
        """
        choice = response.choices[0]
        msg = choice.message

        message = Message(
            role=Role(msg.role),
            content=msg.content or None,  # 빈 답("")은 None으로
            tool_calls=[_tool_call_from_litellm(tc) for tc in (msg.tool_calls or [])],
            reasoning_content=getattr(msg, "reasoning_content", None),
            thinking_blocks=_thinking_blocks_from_litellm(getattr(msg, "thinking_blocks", None)),
            refusal=getattr(msg, "refusal", None),
        )
        return ChatResponse(
            message=message,
            usage=_usage_from_litellm(getattr(response, "usage", None)),
            finish_reason=choice.finish_reason,
        )


# --- 보낼 때: 우리 → litellm ---


def _message_to_dict(m: Message) -> dict[str, Any]:
    d: dict[str, Any] = {"role": m.role.value}

    if isinstance(m.content, list):
        d["content"] = [_part_to_dict(p) for p in m.content]
    elif m.content is not None:
        d["content"] = m.content

    if m.tool_calls:  # 도구 호출이 없으면 키를 뺀다
        d["tool_calls"] = [
            {
                "id": tc.id,
                "type": "function",
                "function": {
                    "name": tc.name,
                    "arguments": json.dumps(tc.arguments, ensure_ascii=False),  # 한글 그대로
                },
            }
            for tc in m.tool_calls
        ]

    if m.tool_call_id is not None:
        d["tool_call_id"] = m.tool_call_id
    if m.reasoning_content is not None:
        d["reasoning_content"] = m.reasoning_content
    if m.thinking_blocks is not None:
        d["thinking_blocks"] = m.thinking_blocks  # 서명이 있으니 손대지 않는다
    if m.refusal is not None:
        d["refusal"] = m.refusal
    return d


def _part_to_dict(p: ContentPart) -> dict[str, Any]:
    if isinstance(p, TextPart):
        return {"type": "text", "text": p.text}
    if isinstance(p, ImagePart):
        return {"type": "image_url", "image_url": {"url": p.url, "detail": p.detail}}
    file: dict[str, Any] = {"file_data": p.data}
    if p.filename is not None:
        file["filename"] = p.filename
    return {"type": "file", "file": file}


# --- 받을 때: litellm → 우리 ---


def _tool_call_from_litellm(tc: Any) -> ToolCall:
    raw = tc.function.arguments
    try:
        arguments = json.loads(raw) if raw else {}  # 인자 없는 도구는 빈 문자열로 올 수 있다
    except json.JSONDecodeError as e:
        raise LLMError(f"도구 '{tc.function.name}'의 인자가 올바른 JSON이 아닙니다: {raw!r}") from e
    if not isinstance(arguments, dict):
        raise LLMError(f"도구 '{tc.function.name}'의 인자가 JSON 객체가 아닙니다: {raw!r}")
    return ToolCall(id=tc.id, name=tc.function.name, arguments=arguments)


def _thinking_blocks_from_litellm(blocks: Any) -> list[dict[str, Any]] | None:
    if not blocks:
        return None
    return [dict(b) for b in blocks]


def _usage_from_litellm(usage: Any) -> Usage:
    if usage is None:
        return Usage()
    details = getattr(usage, "prompt_tokens_details", None)
    return Usage(
        input_tokens=usage.prompt_tokens or 0,
        output_tokens=usage.completion_tokens or 0,
        total_tokens=usage.total_tokens or 0,
        cache_read_tokens=(getattr(details, "cached_tokens", None) or 0) if details else 0,
        cache_write_tokens=(getattr(details, "cache_write_tokens", None) or 0) if details else 0,
    )
