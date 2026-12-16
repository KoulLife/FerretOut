# 0001. 주 언어로 Python을 쓴다

- 상태: 확정 (이유 작성 필요)
- 날짜: 2026-12-15

## 맥락
AI 에이전트 기반 모니터링 서비스를 혼자 만든다. 개발자는 Java/Spring 2년차이고 Python은 읽을 수 있는 정도다.

## 기준
<!-- TODO(본인 작성) -->

## 검토한 선택지
- **Python:** AI SDK·MCP·관측 도구 라이브러리가 가장 먼저 나오고 성숙하다. 참고 사례 HolmesGPT도 Python. 단점은 타입 안정성, 큰 코드의 구조화, 패키징.
- **Java + Spring:** 타입 안정성, 동시성, 구조화, 빌드·배포가 강하다. Spring AI·LangChain4j가 있지만 최신 AI 기능이 늦게 들어오고, 유동적인 LLM JSON을 다루는 코드가 길어진다.
- **Go:** K8s·Prometheus 생태계 언어, 단일 바이너리 배포. LLM 라이브러리가 빈약하다.
- **TypeScript:** 웹 UI까지 한 언어로 가능하다.

## 결정과 이유 (본인 말로)
<!-- TODO(본인 작성) -->

## 재검토 조건
<!-- TODO(본인 작성) -->

## 근거
- HolmesGPT 언어 구성: [docs/references/holmesgpt.md](../references/holmesgpt.md)
