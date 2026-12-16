# Git 브랜치·커밋 규칙

> 결정 이유: HolmesGPT의 브랜치 방식을 따른다. 아직 외부 기여자가 많은 오픈소스가 아니므로 DCO, 티켓ID 같은 절차는 넣지 않는다. (2026-12-15)

## 브랜치
- 기본 브랜치는 `main`이다.
- 작업은 `feature/<이름>` 브랜치에서 하고, 끝나면 `main`에 합친다.
  - 예: `feature/prometheus-toolset`, `feature/alert-ingest`
- `main`에 직접 커밋하지 않는다.

## 커밋 메시지
- **영어**로 쓴다.
- 제목은 명령형 문장 한 줄로 쓴다. 대문자로 시작하고 끝에 마침표를 찍지 않는다.
  - 좋음: `Add Prometheus query tool with time range validation`
  - 나쁨: `added prometheus`, `fix bug`, `WIP`
- 제목에는 무엇을 했는지보다 **동작이 어떻게 바뀌는지**를 쓴다.
- 이유나 맥락이 필요하면 빈 줄 하나를 두고 본문에 적는다.

## 지금은 하지 않음
- DCO 서명 (`git commit -s`)
- 티켓ID 접두어 (`ROB-123` 형식)
- Conventional Commits 접두어 (`feat:`, `fix:`)
