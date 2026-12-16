"""LiteLLMProvider.chat(): litellm.completion을 가짜로 바꿔서, 무엇을 넘기고 어떻게 돌려받는지 확인한다.

실제 API는 부르지 않는다.
"""

from typing import Any

import litellm
import pytest
from pydantic import SecretStr

from ferretout_agent.engine.llm.errors import RateLimited
from ferretout_agent.engine.llm.litellm_provider import LiteLLMProvider
from ferretout_agent.engine.llm.settings import LLMSettings
from ferretout_agent.engine.llm.types import Message, Role, ToolSpec


def _fake_response(content: str = "안녕하세요") -> litellm.ModelResponse:
    return litellm.ModelResponse(
        choices=[litellm.Choices(finish_reason="stop", index=0, message=litellm.Message(role="assistant", content=content))],
        usage=litellm.Usage(prompt_tokens=10, completion_tokens=3, total_tokens=13),
    )


@pytest.fixture
def calls(monkeypatch: pytest.MonkeyPatch) -> list[dict[str, Any]]:
    """litellm.completion에 넘어간 인자를 기록하는 가짜."""
    recorded: list[dict[str, Any]] = []

    def fake_completion(**kwargs: Any) -> litellm.ModelResponse:
        recorded.append(kwargs)
        return _fake_response()

    monkeypatch.setattr(litellm, "completion", fake_completion)
    return recorded


def _provider(**overrides: Any) -> LiteLLMProvider:
    settings = LLMSettings.model_construct(
        model="anthropic/claude-sonnet-4-5",
        api_key=None,
        api_base=None,
        reasoning_effort=None,
        timeout=120.0,
        num_retries=2,
    )
    return LiteLLMProvider(settings.model_copy(update=overrides))


HELLO = [Message(role=Role.USER, content="안녕")]


def test_returns_chat_response(calls: list[dict[str, Any]]) -> None:
    result = _provider().chat(HELLO)
    assert result.message.content == "안녕하세요"
    assert result.usage.total_tokens == 13


def test_basic_arguments(calls: list[dict[str, Any]]) -> None:
    _provider().chat(HELLO)
    kw = calls[0]
    assert kw["model"] == "anthropic/claude-sonnet-4-5"
    assert kw["messages"] == [{"role": "user", "content": "안녕"}]
    assert kw["drop_params"] is True
    assert kw["timeout"] == 120.0
    assert kw["num_retries"] == 2
    assert kw["cache_control_injection_points"] == [{"location": "message", "index": -1}]


def test_empty_settings_are_not_sent(calls: list[dict[str, Any]]) -> None:
    _provider().chat(HELLO)
    for key in ("api_key", "base_url", "reasoning_effort", "tools", "tool_choice"):
        assert key not in calls[0]


def test_optional_settings_are_sent(calls: list[dict[str, Any]]) -> None:
    _provider(api_key=SecretStr("sk-test"), api_base="http://localhost:11434", reasoning_effort="low").chat(HELLO)
    kw = calls[0]
    assert kw["api_key"] == "sk-test"  # SecretStr에서 꺼낸 실제 값
    assert kw["base_url"] == "http://localhost:11434"
    assert kw["reasoning_effort"] == "low"
    assert kw["allowed_openai_params"] == ["reasoning_effort"]


def test_no_cache_options_for_gemini(calls: list[dict[str, Any]]) -> None:
    _provider(model="gemini/gemini-2.5-pro").chat(HELLO)
    assert "cache_control_injection_points" not in calls[0]


def test_tools_are_sent_with_auto_choice(calls: list[dict[str, Any]]) -> None:
    spec = ToolSpec(name="search_logs", description="로그 검색", parameters={"type": "object"})
    _provider().chat(HELLO, tools=[spec])
    kw = calls[0]
    assert kw["tools"][0]["function"]["name"] == "search_logs"
    assert kw["tool_choice"] == "auto"


def test_empty_tool_list_is_sent_as_empty_list(calls: list[dict[str, Any]]) -> None:
    # 6번 결정: 도구 0개면 빈 배열
    _provider().chat(HELLO, tools=[])
    assert calls[0]["tools"] == []
    assert "tool_choice" not in calls[0]


def test_litellm_error_becomes_our_error(monkeypatch: pytest.MonkeyPatch) -> None:
    def failing(**kwargs: Any) -> None:
        raise litellm.RateLimitError(message="slow down", model="m", llm_provider="p")

    monkeypatch.setattr(litellm, "completion", failing)
    with pytest.raises(RateLimited) as info:
        _provider().chat(HELLO)
    assert isinstance(info.value.__cause__, litellm.RateLimitError)  # 원래 오류도 붙어 있다
