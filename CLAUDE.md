# FerretOut

AI 에이전트 기반 모니터링 서비스. (HolmesGPT를 참고 사례로 삼는다.)

이 파일은 Claude Code가 세션마다 자동으로 읽는다. 규칙 본문은 `docs/rules/`에 두고 여기서는 불러오기만 한다.

## 확정된 규칙

<!-- 확정된 규칙만 여기에 '@경로' 형식으로 한 줄씩 추가한다. -->
@docs/rules/dev-workflow.md
@docs/rules/git-commit.md
@docs/rules/project-structure.md
@docs/rules/tech-stack.md

## 문서 구조

- `docs/rules/` — 무엇을 지키는가 (현재 규칙, 하나의 주제 = 하나의 파일)
- `docs/adr/` — 왜 그렇게 정했는가 (결정 기록, 이유는 개발자가 직접 씀)
- `docs/references/` — 참고 사례 분석 (규칙이 아님, 판단 근거용)
- `spikes/` — 모르는 기술을 직접 만져 본 실험 코드와 메모 (버려도 되는 코드)
