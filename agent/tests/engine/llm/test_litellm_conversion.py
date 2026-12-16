"""LiteLLMProvider의 변환 함수 3개: 우리 타입 ↔ litellm(OpenAI 형식)."""

import json

import litellm
import pytest

from ferretout_agent.engine.llm.errors import LLMError
from ferretout_agent.engine.llm.litellm_provider import LiteLLMProvider
from ferretout_agent.engine.llm.types import (
    FilePart,
    ImagePart,
    Message,
    Role,
    TextPart,
    ToolCall,
    ToolSpec,
)

to_messages = LiteLLMProvider._to_litellm_messages
to_tools = LiteLLMProvider._to_litellm_tools
from_response = LiteLLMProvider._from_litellm_response


# ============ 보낼 때: _to_litellm_messages ============


def test_plain_text_message() -> None:
    assert to_messages([Message(role=Role.USER, content="API 서버가 느려")]) == [
        {"role": "user", "content": "API 서버가 느려"}
    ]


def test_empty_fields_are_not_sent() -> None:
    # 3번: 값이 있는 키만 / 2번: 도구 호출이 없으면 tool_calls 키를 뺀다
    assert to_messages([Message(role=Role.ASSISTANT)]) == [{"role": "assistant"}]


def test_parts_are_renamed_to_openai_format() -> None:
    msg = Message(
        role=Role.USER,
        content=[
            TextPart(text="이거 봐 줘"),
            ImagePart(url="data:image/png;base64,AAAA", detail="low"),
            FilePart(data="data:application/pdf;base64,BBBB", filename="r.pdf"),
            FilePart(data="data:application/pdf;base64,CCCC"),
        ],
    )
    assert to_messages([msg])[0]["content"] == [
        {"type": "text", "text": "이거 봐 줘"},
        {"type": "image_url", "image_url": {"url": "data:image/png;base64,AAAA", "detail": "low"}},
        {"type": "file", "file": {"file_data": "data:application/pdf;base64,BBBB", "filename": "r.pdf"}},
        {"type": "file", "file": {"file_data": "data:application/pdf;base64,CCCC"}},
    ]


def test_tool_call_arguments_become_json_string_with_korean_kept() -> None:
    # 1번: 한글 그대로
    msg = Message(
        role=Role.ASSISTANT,
        tool_calls=[ToolCall(id="c1", name="search_logs", arguments={"q": "느림"})],
    )
    assert to_messages([msg])[0]["tool_calls"] == [
        {"id": "c1", "type": "function", "function": {"name": "search_logs", "arguments": '{"q": "느림"}'}}
    ]


def test_tool_result_message() -> None:
    msg = Message(role=Role.TOOL, tool_call_id="c1", content="p99 3.2초")
    assert to_messages([msg]) == [{"role": "tool", "tool_call_id": "c1", "content": "p99 3.2초"}]


def test_thinking_and_refusal_are_sent_back() -> None:
    # 4번, 5번: 다시 보낸다. thinking_blocks는 손대지 않는다
    blocks = [{"type": "thinking", "thinking": "먼저 지연을 보자", "signature": "sig-123"}]
    msg = Message(
        role=Role.ASSISTANT,
        content="확인해 볼게요",
        reasoning_content="먼저 지연을 보자",
        thinking_blocks=blocks,
        refusal="일부는 도와드릴 수 없습니다",
    )
    d = to_messages([msg])[0]
    assert d["reasoning_content"] == "먼저 지연을 보자"
    assert d["thinking_blocks"] == blocks
    assert d["refusal"] == "일부는 도와드릴 수 없습니다"


# ============ 보낼 때: _to_litellm_tools ============


def test_tools_are_wrapped_as_functions() -> None:
    spec = ToolSpec(name="search_logs", description="로그 검색", parameters={"type": "object"})
    assert to_tools([spec]) == [
        {
            "type": "function",
            "function": {"name": "search_logs", "description": "로그 검색", "parameters": {"type": "object"}},
        }
    ]


def test_no_tools_becomes_empty_list() -> None:
    # 6번: 빈 배열
    assert to_tools([]) == []


# ============ 받을 때: _from_litellm_response ============


def _response(message: dict, finish_reason: str = "stop", usage: litellm.Usage | None = None) -> litellm.ModelResponse:
    """API를 부르지 않고 litellm 응답 객체를 직접 만든다."""
    return litellm.ModelResponse(
        choices=[litellm.Choices(finish_reason=finish_reason, index=0, message=litellm.Message(**message))],
        usage=usage or litellm.Usage(prompt_tokens=0, completion_tokens=0, total_tokens=0),
    )


def test_plain_answer() -> None:
    result = from_response(_response({"role": "assistant", "content": "원인은 DB 커넥션 부족입니다"}))
    assert result.message.role is Role.ASSISTANT
    assert result.message.content == "원인은 DB 커넥션 부족입니다"
    assert result.message.tool_calls == []
    assert result.finish_reason == "stop"  # 9번: 문자열 그대로


def test_empty_answer_becomes_none() -> None:
    # 8번: "" → None
    assert from_response(_response({"role": "assistant", "content": ""})).message.content is None


def test_tool_calls_are_parsed_into_dict() -> None:
    raw_args = json.dumps({"q": "느림", "limit": 10}, ensure_ascii=False)
    result = from_response(
        _response(
            {
                "role": "assistant",
                "content": None,
                "tool_calls": [{"id": "c1", "type": "function", "function": {"name": "search_logs", "arguments": raw_args}}],
            },
            finish_reason="tool_calls",
        )
    )
    assert result.message.tool_calls == [ToolCall(id="c1", name="search_logs", arguments={"q": "느림", "limit": 10})]
    assert result.finish_reason == "tool_calls"


def test_tool_call_with_empty_arguments_becomes_empty_dict() -> None:
    result = from_response(
        _response(
            {
                "role": "assistant",
                "tool_calls": [{"id": "c1", "type": "function", "function": {"name": "list_pods", "arguments": ""}}],
            }
        )
    )
    assert result.message.tool_calls[0].arguments == {}


@pytest.mark.parametrize("bad_args", ['{"q": "느림"', "not json", "[1, 2]"], ids=["cut-off", "not-json", "not-object"])
def test_broken_tool_arguments_raise_llm_error(bad_args: str) -> None:
    # 7번: 깨진 도구 인자는 오류
    with pytest.raises(LLMError):
        from_response(
            _response(
                {
                    "role": "assistant",
                    "tool_calls": [{"id": "c1", "type": "function", "function": {"name": "search_logs", "arguments": bad_args}}],
                }
            )
        )


def test_thinking_and_refusal_are_kept() -> None:
    blocks = [{"type": "thinking", "thinking": "먼저 지연을 보자", "signature": "sig-123"}]
    result = from_response(
        _response(
            {
                "role": "assistant",
                "content": "확인해 볼게요",
                "reasoning_content": "먼저 지연을 보자",
                "thinking_blocks": blocks,
                "refusal": "일부는 도와드릴 수 없습니다",
            }
        )
    )
    assert result.message.reasoning_content == "먼저 지연을 보자"
    assert result.message.thinking_blocks == blocks
    assert result.message.refusal == "일부는 도와드릴 수 없습니다"


def test_missing_thinking_and_refusal_stay_none() -> None:
    m = from_response(_response({"role": "assistant", "content": "ok"})).message
    assert (m.reasoning_content, m.thinking_blocks, m.refusal) == (None, None, None)


def test_usage_with_anthropic_cache_fields() -> None:
    # litellm이 Anthropic 이름(cache_read_input_tokens 등)을 prompt_tokens_details로 모아 준다
    usage = litellm.Usage(
        prompt_tokens=100,
        completion_tokens=20,
        total_tokens=120,
        cache_read_input_tokens=60,
        cache_creation_input_tokens=30,
    )
    u = from_response(_response({"role": "assistant", "content": "ok"}, usage=usage)).usage
    assert (u.input_tokens, u.output_tokens, u.total_tokens, u.cache_read_tokens, u.cache_write_tokens) == (
        100,
        20,
        120,
        60,
        30,
    )


def test_usage_without_cache_fields_is_zero() -> None:
    usage = litellm.Usage(prompt_tokens=10, completion_tokens=5, total_tokens=15)
    u = from_response(_response({"role": "assistant", "content": "ok"}, usage=usage)).usage
    assert (u.cache_read_tokens, u.cache_write_tokens) == (0, 0)


# ============ 왕복 ============


def test_round_trip_keeps_tool_calls_and_thinking() -> None:
    # 받은 답을 기록에 넣었다가 다음 요청에 다시 보낼 때, 서명과 인자가 그대로여야 한다
    blocks = [{"type": "thinking", "thinking": "로그부터", "signature": "sig-abc"}]
    received = from_response(
        _response(
            {
                "role": "assistant",
                "thinking_blocks": blocks,
                "tool_calls": [{"id": "c1", "type": "function", "function": {"name": "search_logs", "arguments": '{"q": "느림"}'}}],
            },
            finish_reason="tool_calls",
        )
    ).message
    sent = to_messages([received])[0]
    assert sent["thinking_blocks"] == blocks
    assert sent["tool_calls"][0]["function"]["arguments"] == '{"q": "느림"}'
