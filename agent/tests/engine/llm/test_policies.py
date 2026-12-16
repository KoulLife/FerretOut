"""policies.py: 캐시 옵션이 모델 경로에 따라 맞게 만들어지는지 확인한다."""

import pytest

from ferretout_agent.engine.llm.policies import cache_options

LAST_MESSAGE = {"cache_control_injection_points": [{"location": "message", "index": -1}]}


@pytest.mark.parametrize(
    "model",
    [
        "anthropic/claude-sonnet-4-5",
        "bedrock/anthropic.claude-sonnet-4-5",
        "openai/gpt-4o",
        "vertex_ai/claude-sonnet-4-5",  # Vertex에 올라간 Claude는 Gemini가 아니다
        "ollama/my-company-model",
    ],
)
def test_cache_marker_on_last_message(model: str) -> None:
    assert cache_options(model) == LAST_MESSAGE


@pytest.mark.parametrize(
    "model",
    [
        "gemini/gemini-2.5-pro",
        "vertex_ai/gemini-2.5-pro",
        "vertex_ai_beta/gemini-2.5-flash",
    ],
)
def test_no_cache_marker_for_gemini(model: str) -> None:
    assert cache_options(model) == {}
