"""from_litellm: litellm 오류가 우리 오류 타입으로 맞게 바뀌는지 확인한다."""

import httpx
import pytest
from litellm import exceptions as le

from ferretout_agent.engine.llm.errors import (
    ContentBlocked,
    ContextTooLong,
    InvalidConfig,
    LLMError,
    ProviderUnavailable,
    RateLimited,
    from_litellm,
)

MODEL = "test-model"
PROVIDER = "test-provider"


def _response(status: int) -> httpx.Response:
    """일부 litellm 오류는 만들 때 HTTP 응답 객체가 꼭 필요하다."""
    return httpx.Response(status, request=httpx.Request("POST", "https://example.invalid"))


def _common() -> dict:
    return {"message": "boom", "model": MODEL, "llm_provider": PROVIDER}


# (litellm 오류, 기대하는 우리 오류)
MAPPED = [
    # BadRequestError의 자식들: 부모(LLMError)가 아니라 각자의 타입으로 가야 한다
    (le.ContextWindowExceededError(**_common()), ContextTooLong),
    (le.ContentPolicyViolationError(**_common()), ContentBlocked),
    (le.PaymentRequiredError(**_common()), InvalidConfig),
    # 설정·계정
    (le.AuthenticationError(**_common()), InvalidConfig),
    (le.PermissionDeniedError(**_common(), response=_response(403)), InvalidConfig),
    (le.NotFoundError(**_common()), InvalidConfig),
    # 요청 초과
    (le.RateLimitError(**_common()), RateLimited),
    # 제공자 쪽 문제
    (le.ServiceUnavailableError(**_common()), ProviderUnavailable),
    (le.BadGatewayError(**_common()), ProviderUnavailable),
    (le.InternalServerError(**_common()), ProviderUnavailable),
    (le.Timeout(**_common()), ProviderUnavailable),
    (le.APIConnectionError(**_common()), ProviderUnavailable),
]

# 따로 대응할 방법이 없어서 LLMError 그 자체로 가야 하는 것들
FALLBACK = [
    le.BadRequestError(**_common()),  # 자식들의 부모. 일반 400
    le.UnsupportedParamsError(**_common()),  # BadRequestError의 다른 자식
    le.UnprocessableEntityError(**_common(), response=_response(422)),
    le.APIError(status_code=500, **_common()),
    ValueError("litellm 오류가 아닌 것"),
]


@pytest.mark.parametrize(
    ("litellm_exc", "expected"),
    MAPPED,
    ids=lambda v: type(v).__name__ if isinstance(v, Exception) else v.__name__,
)
def test_mapped_errors(litellm_exc: Exception, expected: type[LLMError]) -> None:
    result = from_litellm(litellm_exc)
    assert type(result) is expected


@pytest.mark.parametrize("litellm_exc", FALLBACK, ids=lambda v: type(v).__name__)
def test_unclassified_errors_become_plain_llm_error(litellm_exc: Exception) -> None:
    result = from_litellm(litellm_exc)
    assert type(result) is LLMError  # 자식 타입이 아니라 LLMError 그 자체


@pytest.mark.parametrize(
    "litellm_exc",
    [exc for exc, _ in MAPPED] + FALLBACK,
    ids=lambda v: type(v).__name__,
)
def test_every_result_can_be_caught_as_llm_error(litellm_exc: Exception) -> None:
    with pytest.raises(LLMError):
        raise from_litellm(litellm_exc)


def test_message_is_kept() -> None:
    original = le.RateLimitError(message="1분에 50번을 넘었습니다", model=MODEL, llm_provider=PROVIDER)
    result = from_litellm(original)
    assert "1분에 50번을 넘었습니다" in str(result)
