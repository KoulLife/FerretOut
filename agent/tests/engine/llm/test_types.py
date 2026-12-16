"""types.py: 메시지와 사용량 모양이 정한 대로 만들어지고 검사되는지 확인한다."""

import pytest
from pydantic import ValidationError

from ferretout_agent.engine.llm.types import (
    FilePart,
    ImagePart,
    Message,
    Role,
    TextPart,
    Usage,
)

# --- content: 문자열 ---


def test_content_can_be_plain_text() -> None:
    msg = Message(role=Role.USER, content="API 서버가 느려")
    assert msg.content == "API 서버가 느려"


def test_content_can_be_empty() -> None:
    msg = Message(role=Role.ASSISTANT)
    assert msg.content is None


# --- content: 조각 목록 ---


def test_content_can_mix_text_image_and_file_parts() -> None:
    msg = Message(
        role=Role.USER,
        content=[
            TextPart(text="이 그래프와 문서를 봐 줘"),
            ImagePart(url="data:image/png;base64,AAAA"),
            FilePart(data="data:application/pdf;base64,BBBB", filename="report.pdf"),
        ],
    )
    assert [type(p) for p in msg.content] == [TextPart, ImagePart, FilePart]


def test_parts_from_dicts_are_turned_into_the_right_class_by_type() -> None:
    # dict로 들어와도 type 값을 보고 맞는 클래스로 바뀌어야 한다
    msg = Message(
        role=Role.USER,
        content=[
            {"type": "text", "text": "hi"},
            {"type": "image", "url": "https://example.com/a.png"},
            {"type": "file", "data": "data:application/pdf;base64,BBBB"},
        ],
    )
    assert [type(p) for p in msg.content] == [TextPart, ImagePart, FilePart]


def test_part_defaults() -> None:
    assert ImagePart(url="https://example.com/a.png").detail == "auto"
    assert FilePart(data="data:application/pdf;base64,BBBB").filename is None


def test_unknown_part_type_is_rejected() -> None:
    with pytest.raises(ValidationError):
        Message(role=Role.USER, content=[{"type": "audio", "data": "..."}])


def test_part_missing_required_field_is_rejected() -> None:
    with pytest.raises(ValidationError):
        Message(role=Role.USER, content=[{"type": "image"}])  # url 없음


# --- role ---


def test_role_accepts_plain_string() -> None:
    assert Message(role="user").role is Role.USER


def test_unknown_role_is_rejected() -> None:
    with pytest.raises(ValidationError):
        Message(role="developer")


# --- thinking, refusal ---


def test_thinking_and_refusal_are_empty_by_default() -> None:
    msg = Message(role=Role.ASSISTANT)
    assert msg.reasoning_content is None
    assert msg.thinking_blocks is None
    assert msg.refusal is None


def test_thinking_blocks_are_kept_as_is() -> None:
    # 서명이 있는 블록은 한 글자도 바뀌면 안 된다
    blocks = [
        {"type": "thinking", "thinking": "먼저 지연을 보자", "signature": "sig-123"},
        {"type": "redacted_thinking", "data": "encrypted"},
    ]
    msg = Message(role=Role.ASSISTANT, reasoning_content="먼저 지연을 보자", thinking_blocks=blocks)
    assert msg.thinking_blocks == blocks


def test_refusal_is_kept() -> None:
    msg = Message(role=Role.ASSISTANT, refusal="도와드릴 수 없습니다")
    assert msg.content is None
    assert msg.refusal == "도와드릴 수 없습니다"


# --- usage ---


def test_usage_defaults_to_zero() -> None:
    usage = Usage()
    assert (
        usage.input_tokens,
        usage.output_tokens,
        usage.total_tokens,
        usage.cache_read_tokens,
        usage.cache_write_tokens,
    ) == (0, 0, 0, 0, 0)
