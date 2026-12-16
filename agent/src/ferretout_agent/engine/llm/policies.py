"""중간 계층의 정책. 제공자마다 다른 부분을 여기서 하나의 규칙으로 다룬다. (ADR 0007)"""

from typing import Any


def cache_options(model: str) -> dict[str, Any]:
    """litellm.completion에 넘길 캐시 옵션을 만든다. (HolmesGPT와 같은 방식)

    마지막 메시지에 캐시 지점을 붙이도록 litellm에게 맡긴다(cache_control_injection_points).
    Gemini는 캐시와 system·도구를 함께 보내면 요청을 거부하므로 Gemini 경로에서는 붙이지 않는다.
    """
    if _is_gemini_route(model):
        return {}
    return {"cache_control_injection_points": [{"location": "message", "index": -1}]}


def _is_gemini_route(model: str) -> bool:
    """Google의 Gemini API로 가는 모델인지. Vertex AI에 올라간 Claude 등은 Gemini가 아니다."""
    if model.startswith("gemini/"):
        return True
    if model.startswith(("vertex_ai/", "vertex_ai_beta/")):
        return "gemini" in model.split("/", 1)[1].lower()
    return False
