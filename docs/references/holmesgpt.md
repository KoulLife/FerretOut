# HolmesGPT 참고 노트

- 저장소: https://github.com/HolmesGPT/holmesgpt (CNCF Sandbox, Python, Apache 2.0)
- 조사일: 2026-12-15

## 개요

- 관측 시스템(Prometheus, Loki, K8s, Datadog 등)을 LLM이 도구로 **조회**해 근본 원인을 찾는 에이전트.
- 프로파일링이나 수집 에이전트는 없다. 데이터는 기존 관측 시스템에 이미 쌓여 있어야 한다.
- Toolset 종류: YAML CLI 명령 템플릿 / Python API 래퍼 / MCP.
- docker-compose: Holmes API 서버(5050) 하나만 띄우고, 호스트의 kubeconfig·AWS·GCP 인증정보를 읽기 전용으로 마운트한다.

## 에이전트 프레임워크

- LangGraph, LangChain, CrewAI, AutoGen 같은 프레임워크는 **쓰지 않는다** (`pyproject.toml` 확인).
- 에이전트 루프는 직접 구현했다: `holmes/core/tool_calling_llm.py` (약 1,750줄)의 `ToolCallingLLM`.
  - 구조: `while` 루프를 돌며 LLM 호출 → `tool_calls`가 있으면 실행 → 결과를 메시지에 추가 → 반복. `max_steps`로 횟수를 제한한다.
  - 승인이 필요한 도구 처리, 결과가 없는 tool_call 정리, 프론트엔드 도구, 스트리밍을 직접 다룬다.
- LLM 호출은 **LiteLLM** 하나로 추상화한다. OpenAI, Anthropic, Bedrock, Gemini 등을 같은 인터페이스로 쓴다.
- 그 밖의 주요 의존성: `mcp`(MCP 클라이언트), `fastapi`·`uvicorn`(서버), `pydantic`(설정), `jinja2`(프롬프트), `typer`(CLI), `kopf`(K8s Operator), `apscheduler`(스케줄), `tenacity`(재시도), `tree-sitter-bash`(bash 명령 파싱과 안전성 검증)

## Git 커밋 규칙

출처: `CONTRIBUTING.md`, `AGENTS.md`, master 커밋 로그 최근 60개

### 명시된 규칙
- 브랜치: `feature/<이름>`
- **DCO 서명 필수**: `git commit -s` (`Signed-off-by:` 트레일러)
- 로컬 pre-commit은 건너뛴다: `git commit -s --no-verify` (CI에서 ruff, mypy를 실행)
- 새 커밋을 만든다. amend 금지
- merge를 쓴다. rebase 금지
- force push 금지
- PR은 작고 하나의 주제에 집중한다. 기능에는 unit test, toolset에는 integration test를 붙인다.

### 관찰된 관례 (문서화되지는 않음)
- master 커밋 = PR 1개 (squash). 제목 끝에 `(#PR번호)`가 붙는다.
- 제목 형식: `<티켓ID> <명령형 영어 문장>`
  - 예: `ROB-1552 Retry LLM rate-limit, overload and 503 errors with backoff instead of failing the run (#2559)`
  - 티켓 접두어: `ROB-` (Robusta 내부), `FRO-` (문서·프론트)
  - Conventional Commits는 의존성 봇만 쓴다: `chore(deps): bump litellm to 1.103.10`
  - 제목이 "무엇을"보다 **"어떤 동작이 어떻게 바뀌는가"**를 설명하는 문장형이다.
- 본문(PR 설명)은 `## What changed`와 `## Tests` 섹션으로 나뉜다. 사용자 영향(설정 변경 필요 여부)도 적는다.
- 트레일러: `Signed-off-by:`, `Co-authored-by:` (AI 공동작성 포함)
- 기본 브랜치는 `master`
