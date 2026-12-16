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
| LLM 호출 | **공통 인터페이스 + 어댑터 3종** | [0004](../adr/0004-llm-provider-adapters.md) |
| 프롬프트 템플릿 | (보류: 개발 방식 상담 후 다시 결정) | |

### LLM 어댑터 구성
에이전트 루프는 `LLMProvider` 인터페이스만 알고, 구체적인 제공자는 설정으로 고른다.

| 어댑터 | SDK | 커버 범위 |
|---|---|---|
| `AnthropicProvider` | `anthropic` | Claude (Anthropic API, Bedrock, Vertex) |
| `OpenAIProvider` | `openai` + `base_url` | GPT(OpenAI, Azure), OpenAI 호환 업체(DeepSeek, Qwen, Kimi, GLM 등), Gemini, 로컬(Ollama, vLLM) |
| `LiteLLMProvider` | `litellm` (선택 설치) | 위 두 개로 안 되는 나머지. 버전을 고정한다 |
