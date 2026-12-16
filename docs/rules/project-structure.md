# 프로젝트 구조

> 이유: [ADR 0005](../adr/0005-split-agent-and-dashboard-services.md)

```
ferretout/
├─ agent/                  # AI 서비스 (Python)
│  └─ src/ferretout_agent/
│     ├─ engine/           #   에이전트 엔진: 루프, LLM 어댑터, 도구 실행
│     ├─ toolsets/         #   도구 (Prometheus, K8s, 대시보드 MCP ...)
│     ├─ investigations/   #   조사 요청·결과 API
│     └─ alerts/           #   알림 수신 → 조사 시작
├─ dashboard/              # 대시보드 서비스 (언어 미정)
│  ├─ backend/
│  └─ frontend/
├─ docs/
└─ spikes/
```

## 규칙
- `agent/`와 `dashboard/`는 서로의 코드를 import하지 않는다. `common/`을 두지 않는다.
- 서비스 사이의 협업은 MCP나 API로만 한다.
- 각 서비스 안은 **기능별**로 나눈다. 기능 폴더 하나에 그 기능의 라우터·스키마·서비스·저장소가 함께 있다.
- `agent/` 안에서 `engine/`은 핵심부다. 기능 폴더는 `engine/`을 쓰지만, `engine/`은 기능 폴더를 import하지 않는다.
- 폴더 이름은 계획이다. 실제 기능이 생길 때 만든다.
