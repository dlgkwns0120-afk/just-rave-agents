# JUST RAVE 에이전트

서울 소규모 파티 행사를 인스타 원문에서 읽어 사이트 게시 초안으로 만드는 AX 회사 과제.
**`입구.md`부터 읽는다.** 대시보드는 `대시보드.html`을 브라우저로 연다.

## 화면 두 개
- 운영자 화면 `대시보드.html`: 팀 상태, KPI 3개, 검수 큐
- 이용자 화면 `site/`: 승인된 행사가 나가는 사이트. 미리보기 https://claude.ai/artifact/BawZPafA3HGCeD612kuaoW (비공개)

흐름: 인스타 원문 → 행사등록팀(판정 → 검토) → 대표 승인 → `site/data/events.json` → 사이트. 자세한 건 `site/README.md`.

```
입구.md            무슨 회사인지, 읽는 순서
조직도.md          팀 4개, 오늘 만든 팀 표시
CLAUDE.md          공통 규칙, 총괄 규칙
decisions.md       왜 이렇게 나눴나, 고친 것, 남은 것, 내가 정할 것
대시보드.html       왼쪽 팀 목록 + 큰 숫자 3개 + 검수 큐 (운영자 화면)
site/              이용자가 보는 사이트 프로토타입 (한·영 목록, 지도, 예약 버튼 자리)
.claude/agents/    event-judge, publish-critic, copy-writer
.claude/skills/work/  /work 한 바퀴 절차
팀/행사등록팀/       기준.md, 양식.md
handoff/           팀별 결과 · 판정 · 사람이 정할 것
runs/              2026-12-07-1(첫 회차) ~ -11(마지막 회차), 비교/
inputs/            원문 메모, 기존 DB, 예약대행 동의 목록
docs/              실행기록.md, 고치기 전 지시문(agent-versions/)
scripts/           compare_runs.py, build_dashboard.py
```

다시 만들기:
```
python3 scripts/compare_runs.py runs/비교/v3-compare.json runs/2026-12-07-7 runs/2026-12-07-8 runs/2026-12-07-9
python3 scripts/build_dashboard.py
```
