# 0004. LLM 호출은 공통 인터페이스 + 어댑터 3종으로 한다

- 상태: 대체됨 → [0007](0007-use-litellm-as-single-llm-adapter.md)
- 날짜: 2026-12-16

## 맥락
Claude, GPT, 중국 모델(DeepSeek, Qwen, Kimi, GLM 등), 로컬 모델, LiteLLM까지 모두 지원하고 싶다.

## 기준
<!-- TODO(본인 작성) -->

## 검토한 선택지
- **LiteLLM 단독 (HolmesGPT 방식):** 100개 이상 제공자를 한 형식으로 통일. 의존성이 무겁고 보안 패치가 잦으며, 제공자 고유 기능 반영이 늦을 수 있다.
- **공식 SDK 단독:** 안정적이고 신기능을 바로 쓰지만, 제공자를 늘릴 때마다 코드를 따로 짜야 한다.
- **Pydantic AI:** Pydantic과 궁합이 좋지만 에이전트 프레임워크 성격이 섞여 있어 루프를 직접 짜는 방향과 겹친다.
- **공통 인터페이스 + 어댑터:** 에이전트 루프는 `LLMProvider`만 알고, 구현체를 설정으로 고른다.

## 결정
| 어댑터 | SDK | 커버 범위 |
|---|---|---|
| `AnthropicProvider` | `anthropic` | Claude (Anthropic API, Bedrock, Vertex) |
| `OpenAIProvider` | `openai` + `base_url` | GPT, OpenAI 호환 업체(중국 모델 대부분), Gemini, 로컬(Ollama, vLLM) |
| `LiteLLMProvider` | `litellm` (선택 설치) | 나머지 전부 |

## 이유 (본인 말로)
<!-- TODO(본인 작성) -->

## 재검토 조건
<!-- TODO(본인 작성) -->

## 근거
<!-- TODO: 직접 확인한 문서 링크 (예: 각 업체의 OpenAI 호환 API 문서) -->
