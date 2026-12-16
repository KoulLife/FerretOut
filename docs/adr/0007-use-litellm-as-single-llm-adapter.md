# 0007. LLM 호출은 LiteLLM 단일 어댑터 + 중간 계층으로 한다

- 상태: 확정
- 날짜: 2026-12-16
- [0004](0004-llm-provider-adapters.md)를 대체한다

## 맥락
특정 모델을 쓴다고 해서 어떤 기능은 되고 어떤 기능은 안 되는 상황을 없애고 싶다. 모델 사이의 차이는 "얼마나 똑똑하냐" 정도로만 남기고 싶다.

OpenAI SDK + `base_url` 방식은 단순하지만, Bedrock·Vertex 같은 클라우드 경로를 쓸 수 없다. Claude·Gemini의 OpenAI 호환 API에서는 캐싱이나 thinking 같은 제공자 고유 기능도 잃는다.

## 기준
1. **모델에 치우치지 않는다.** 어떤 모델을 쓰든 같은 기능(캐싱, 도구 사용, thinking)이 동작해야 한다. 모델의 차이는 얼마나 똑똑하냐 정도로만 남는다.
2. **호환성.** Anthropic, OpenAI 같은 직접 API뿐 아니라 Bedrock 같은 클라우드 경로와 온프레미스(사내 모델)도 쓸 수 있어야 한다.
3. **제공자의 장점을 가져간다.** 호환 API로 낮춰 쓰지 않고, 각 제공자의 캐싱·도구 사용 같은 기능을 살린다.
4. **코드량이 적어야 한다.** 제공자를 늘릴 때마다 어댑터 코드가 늘어나는 구조는 피한다.
5. **시간이 중요하다.** 호출마다 붙는 지연이 작아야 한다.
6. **제공자 차이는 중간 계층에서 처리한다.** 캐싱이나 메모리처럼 우리가 정할 수 있는 것은 모델에 맡기지 않고 우리 코드의 정책으로 다룬다.

## 검토한 선택지
1. **공식 SDK별 어댑터 + LiteLLM (0004 방식):** 제공자 기능을 가장 온전히 쓸 수 있다. 대신 제공자를 늘릴 때마다 어댑터 코드가 늘어나고, 우리 공통 타입으로 바꾸는 번역도 한 번 더 생긴다.
2. **LiteLLM 단일 어댑터:** 번역(캐싱·thinking 등을 각 제공자 형식으로), 응답 통일, 오류 통일, 모델 정보(토큰·가격·기능 지원 여부), 재시도를 LiteLLM이 맡는다. 대신 LiteLLM이 신기능을 늦게 반영하거나 버그가 있으면 피해 갈 길이 없다.
3. **OpenAI SDK + `base_url` 단일:** 가장 단순하다. 하지만 Bedrock·Vertex 경로가 없고, Claude·Gemini 호환 API는 캐싱과 thinking에 제약이 있다.

## 결정과 이유 (본인 말로)
**2번, LiteLLM 단일 어댑터.** 에이전트 루프와 LiteLLM 사이에 중간 계층(`LLMProvider`)을 둔다.

> "제일 베스트는 SDK를 하나씩 하는 건데 사실 굉장히 코드량이 많아지는 게 단점인 거 같아. LiteLLM을 사용하면 캐싱이라던가 도구 사용 등을 할 수도 있고, 그렇기에 LiteLLM을 가는 방식으로 하려고 해."
>
> "호환성에서 OpenAI SDK 방식은 문제가 되니까, 중요한 것은 중간 계층이라고 보이거든."

### 중간 계층이 맡을 일
LiteLLM은 번역만 해 주고, 아래 일은 우리에게 남긴다.

| 일 | 정책 | 코드 |
|---|---|---|
| 캐싱 | 마지막 메시지에 캐시 지점을 붙이도록 litellm에 맡긴다(`cache_control_injection_points`). **Gemini 경로는 붙이지 않는다.** Gemini는 캐시와 system·도구를 함께 보내면 무시하지 않고 거부한다. 다른 제공자는 지원하면 쓰고 아니면 무시한다. 실제 적중 여부는 응답의 캐시 토큰 수(`Usage.cache_read_tokens`, `cache_write_tokens`)로 기록한다 | `policies.cache_options` |
| 모르는 파라미터 | `drop_params`로 자동으로 뺀다 | `LiteLLMProvider.chat` |
| 도구 호출 | **지원 여부를 미리 확인하지 않는다.** litellm이 모르는 모델(사내·온프레미스 모델)은 `supports_function_calling()`이 `False`를 돌려줘서, 확인하면 실제로 지원해도 시작을 막게 된다. 정말 지원하지 않으면 첫 호출에서 오류가 난다 | 없음 |
| thinking | `reasoning_effort` 설정이 있을 때만 켠다. 응답의 `reasoning_content`와 `thinking_blocks`는 기록에 남겨 다음 요청에 그대로 다시 보낸다. Claude thinking + 도구 왕복은 `litellm.modify_params = True`로 litellm이 맞춘다 | `LiteLLMProvider` |
| 오류 | litellm 오류를 루프의 대응 방식으로 나눈다: `RateLimited`, `ContextTooLong`, `ProviderUnavailable`, `InvalidConfig`, `ContentBlocked`, 나머지는 `LLMError` | `errors.from_litellm` |
| 가격표에 없는 모델 | 직접 등록한다 (아직 구현하지 않음) | |

캐싱, 도구 호출 확인, thinking 다시 보내기, `modify_params`는 HolmesGPT와 같은 방식이다.

#### 처음 결정에서 바뀐 것 (2026-12-16, 구현하면서)
- **캐싱:** "항상 붙인다, 지원 안 되면 무시될 뿐" → Gemini는 거부하므로 **Gemini만 제외**한다.
- **도구 호출:** "시작할 때 확인하고 안 되면 시작하지 않는다" → **확인하지 않는다.** 온프레미스 모델을 쓸 수 있어야 한다는 기준 2(호환성) 때문이다.

### 성능 메모
비용은 대부분 `import litellm` 시점(대략 수 초)에 든다. 호출당 오버헤드는 ms 수준이라 LLM 응답 시간에 비하면 작다. 숫자는 직접 확인한 값이 아니므로 스파이크로 잴 예정이다.

## 재검토 조건
위 기준이 깨지면 다시 본다.
- **시간:** 스파이크나 운영에서 LiteLLM 때문에 생기는 지연(시작 시간 또는 호출당)이 문제가 될 만큼 크다고 확인되면.
- **장점 손실:** 우리가 쓰는 제공자의 캐싱·도구 사용·thinking 같은 핵심 기능을 LiteLLM이 막거나 너무 늦게 반영해서, 중간 계층으로 피해 갈 수 없으면. 이때는 그 제공자만 공식 SDK 어댑터로 빼는 0004 방식(선택지 1)을 다시 검토한다.
- **호환성:** 필요한 클라우드 경로나 온프레미스 모델을 LiteLLM이 지원하지 않으면.
- **코드량:** 중간 계층에 제공자별 예외 처리가 계속 쌓여서, SDK별 어댑터를 따로 두는 것보다 오히려 코드가 많아지면.

## 근거
- LiteLLM 입력 형식과 번역: https://docs.litellm.ai/docs/completion/input
- 지원하지 않는 파라미터 처리: https://docs.litellm.ai/docs/completion/drop_params
- 오류 통일: https://docs.litellm.ai/docs/exception_mapping
- 프롬프트 캐싱: https://docs.litellm.ai/docs/completion/prompt_caching
- 추론(thinking): https://docs.litellm.ai/docs/reasoning_content
- 도구 호출: https://docs.litellm.ai/docs/completion/function_call
- 토큰·비용·모델 정보: https://docs.litellm.ai/docs/completion/token_usage
- 재시도·대체 모델: https://docs.litellm.ai/docs/completion/reliable_completions
- Claude의 OpenAI 호환 API 제약: https://docs.claude.com/en/api/openai-sdk
- Gemini의 OpenAI 호환 API: https://ai.google.dev/gemini-api/docs/openai
- HolmesGPT의 캐시·Gemini 예외·`modify_params`·도구 전달: https://github.com/HolmesGPT/holmesgpt/blob/07e57dc/holmes/core/llm.py (`_is_gemini_route`, `completion`)
- HolmesGPT가 응답 메시지를 통째로 기록에 넣는 부분: https://github.com/HolmesGPT/holmesgpt/blob/07e57dc/holmes/core/tool_calling_llm.py
<!-- TODO: 직접 열어서 확인한 링크만 남긴다 -->
