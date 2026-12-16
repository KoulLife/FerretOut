"""중간 계층의 정책. 제공자마다 다른 부분을 여기서 하나의 규칙으로 다룬다. (ADR 0007)"""

from typing import Any


def add_cache_markers(messages: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """캐시 지점(cache_control)을 붙인다.

    지원 여부는 확인하지 않는다. 지원되지 않는 제공자에서는 무시될 뿐이다.
    """
    raise NotImplementedError


def ensure_tool_support(model: str) -> None:
    """모델이 도구 호출을 지원하는지 확인한다. 지원하지 않으면 예외를 던져 시작을 막는다."""
    raise NotImplementedError
