# ADR (Architecture Decision Record)

큰 기술 결정 하나를 파일 하나로 남긴다. `docs/rules/`가 **무엇을 지키는가**라면, 여기는 **왜 그렇게 정했는가**다.

## 작성법
- 파일 이름: `NNNN-<결정-요약>.md` (예: `0002-use-fastapi.md`)
- [template.md](template.md)를 복사해서 쓴다.
- **결정과 이유, 재검토 조건은 개발자가 직접 쓴다.** (`docs/rules/dev-workflow.md` 참고)
- 결정을 뒤집을 때는 기존 파일을 지우지 않는다. 새 ADR을 쓰고, 예전 것의 상태를 `대체됨 → NNNN`으로 바꾼다.

## 목록

| 번호 | 결정 | 상태 |
|---|---|---|
| [0001](0001-use-python.md) | 주 언어로 Python을 쓴다 | 확정, 이유 작성 필요 |
| [0002](0002-use-fastapi.md) | 웹 서버로 FastAPI를 쓴다 | 확정, 이유 작성 필요 |
| [0003](0003-use-pydantic.md) | 데이터 검증·설정에 Pydantic을 쓴다 | 확정, 이유 작성 필요 |
| [0004](0004-llm-provider-adapters.md) | LLM 호출은 공통 인터페이스 + 어댑터 3종 | 대체됨 → 0007 |
| [0005](0005-split-agent-and-dashboard-services.md) | AI와 대시보드를 별도 서비스로, 안은 기능별로 | 확정, 기준·재검토 조건 작성 필요 |
| [0006](0006-python-3-13-and-uv.md) | agent는 Python 3.13 + uv | 확정, 이유 작성 필요 |
| [0007](0007-use-litellm-as-single-llm-adapter.md) | LLM 호출은 LiteLLM 단일 어댑터 + 중간 계층 | 확정 |
