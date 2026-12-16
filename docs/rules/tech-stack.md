# 기술 스택

> 무엇을 쓰는지만 적는다. **왜 그렇게 정했는지는 `docs/adr/`에 있다.**

## 언어
- **Python**을 주 언어로 쓴다. → [ADR 0001](../adr/0001-use-python.md)
- agent 서비스는 **Python 3.13**, 패키지 관리는 **uv**. → [ADR 0006](../adr/0006-python-3-13-and-uv.md)
  - 의존성 추가: `uv add <패키지>` / 실행: `uv run <명령>` (`agent/` 폴더에서)

## 라이브러리·도구

| 역할 | 선택 | ADR |
|---|---|---|
| 웹 서버 | **FastAPI** (+ uvicorn) | [0002](../adr/0002-use-fastapi.md) |
| 데이터 검증·설정 | **Pydantic** (+ pydantic-settings) | [0003](../adr/0003-use-pydantic.md) |
| LLM 호출 | **LiteLLM 단일 어댑터 + 중간 계층** | [0007](../adr/0007-use-litellm-as-single-llm-adapter.md) |
| 프롬프트 템플릿 | (보류: 개발 방식 상담 후 다시 결정) | |

### LLM 호출 구조
```
에이전트 루프 → LLMProvider (중간 계층, 우리 코드) → litellm → 각 제공자 API
```
- 에이전트 루프는 `LLMProvider`만 안다. 제공자와 모델은 설정으로 고른다.
- `litellm`은 버전을 고정한다.
- 캐싱 지점, 파라미터 정리, 도구 호출 지원 확인 같은 정책은 중간 계층이 맡는다. (ADR 0007 참고)
