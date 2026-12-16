"""우리 오류 타입. 루프는 litellm 오류가 아니라 이 타입만 잡는다.

오류는 "루프가 어떻게 대응하는가"를 기준으로 나눈다.
"""

from litellm import exceptions as litellm_errors


class LLMError(Exception):
    """LLM 호출 실패의 기본 타입. 따로 대응할 방법이 없는 오류(버그, 알 수 없는 오류)도 이것으로 받는다."""


class RateLimited(LLMError):
    """요청이 너무 많다. 잠시 뒤 다시 시도할 수 있다."""


class ContextTooLong(LLMError):
    """대화가 모델의 컨텍스트 길이를 넘었다. 기록을 줄여야 한다."""


class ProviderUnavailable(LLMError):
    """제공자 쪽 오류나 시간 초과, 연결 실패. 나중에 다시 시도할 수 있다."""


class InvalidConfig(LLMError):
    """키·권한·모델 이름·결제 같은 설정이나 계정 문제. 재시도해도 소용없고 설정을 고쳐야 한다."""


class ContentBlocked(LLMError):
    """보낸 내용이 제공자의 안전 정책에 걸렸다. 설정은 문제없고 이 요청만 실패한다."""


def from_litellm(exc: Exception) -> LLMError:
    """litellm 예외를 우리 오류 타입으로 바꾼다.

    BadRequestError의 자식(컨텍스트 초과, 정책 위반, 결제)을 부모보다 먼저 확인해야 한다.
    """
    message = str(exc)

    if isinstance(exc, litellm_errors.ContextWindowExceededError):
        return ContextTooLong(message)

    if isinstance(exc, litellm_errors.ContentPolicyViolationError):
        return ContentBlocked(message)

    if isinstance(
        exc,
        (
            litellm_errors.PaymentRequiredError,
            litellm_errors.AuthenticationError,
            litellm_errors.PermissionDeniedError,
            litellm_errors.NotFoundError,
        ),
    ):
        return InvalidConfig(message)

    if isinstance(exc, litellm_errors.RateLimitError):
        return RateLimited(message)

    if isinstance(
        exc,
        (
            litellm_errors.ServiceUnavailableError,
            litellm_errors.BadGatewayError,
            litellm_errors.InternalServerError,
            litellm_errors.Timeout,
            litellm_errors.APIConnectionError,
        ),
    ):
        return ProviderUnavailable(message)

    return LLMError(message)
