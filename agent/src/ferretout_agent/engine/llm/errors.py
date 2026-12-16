"""우리 오류 타입. 루프는 litellm 오류가 아니라 이 타입만 잡는다."""


class LLMError(Exception):
    """LLM 호출 실패의 기본 타입."""


class RateLimited(LLMError):
    """요청이 너무 많다. 잠시 뒤 다시 시도할 수 있다."""


class ContextTooLong(LLMError):
    """대화가 모델의 컨텍스트 길이를 넘었다. 기록을 줄여야 한다."""


class ProviderUnavailable(LLMError):
    """제공자 쪽 오류나 시간 초과."""


def from_litellm(exc: Exception) -> LLMError:
    """litellm 예외를 우리 오류 타입으로 바꾼다."""
    raise NotImplementedError
