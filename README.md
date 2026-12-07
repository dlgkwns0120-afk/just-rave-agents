# JUST RAVE 에이전트 (5회차 과제)

서울 소규모 파티 행사를 인스타 원문에서 읽어 사이트 게시 초안으로 만드는 개인 업무 에이전트.
AX 설계 노트 v0.9와 발표자료 6장의 "에이전트 3개" 표를 Claude Code 서브에이전트로 옮겼다.

## 발표자료 표 → 폴더

| 발표자료 6장 | 파일 | 입력 | 출력 | 상태 |
|---|---|---|---|---|
| 행사 판정 | `.claude/agents/event-judge.md` | 인스타 원문 메모, 기존 DB | event_draft JSON | v3, 3회 실행 검증 |
| 게시 적합성 검토 | `.claude/agents/publish-critic.md` | 원문, event_draft, 동의 목록 | 필드별 pass/fail, 검수 큐/보류/게시 불가 | v2, 판정 담당과 연결해 실행 |
| 소개 문안 | `.claude/agents/copy-writer.md` | 검수 큐 행사 | 한·영 소개문, DM 초안 | 정의만 (다음 단계) |

- 만드는 쪽(판정)과 검토하는 쪽(검토)을 나눴다. 검토 담당은 초안을 고치지 않고 원문과 대조만 한다.
- 매니저 에이전트 없음. 순서: 스케줄러(매일 09:30) → 판정 → 검토 → 운영자 검수 → 문안.
- 최종 게시와 DM 발송은 운영자(사람)가 한다.
- 같은 설계를 Codex로 옮길 때는 `.codex/agents/`에 같은 내용을 두면 된다.

## 폴더

```
.claude/agents/        담당 3명 정의
inputs/                2026-12-07 인스타 원문 메모, 기존 DB(5건), 예약대행 동의 목록
runs/v1~v3/            행사 판정 담당을 같은 입력으로 3번씩 돌린 결과 + compare.json
runs/critic/           검토 담당 결과 (1차: v2 결과에, 2차: v3 결과에)
docs/agent-versions/   고치기 전 담당 정의 (v1, v2)
docs/run-log.md        무엇이 흔들렸고 어떻게 고쳤는지
scripts/compare_runs.py   여러 실행 결과의 필드 일치율 계산
scripts/build_dashboard.py  runs/ → dashboard/index.html
dashboard/index.html   대시보드 한 장
```

## 실행

Claude Code에서 이 폴더를 열고:

```
> event-judge 에이전트로 inputs/raw_2026-12-07.md 를 판정해서 runs/v3/run4.json 에 저장해줘
> publish-critic 에이전트로 runs/v3/run4.json 을 검토해서 runs/critic/critic_on_v3_run4.json 에 저장해줘
```

그다음:

```
python3 scripts/compare_runs.py runs/v3
python3 scripts/build_dashboard.py   # dashboard/index.html 을 브라우저로 열기
```

## 결과 요약 (2026-12-07 원문, 행사 25건)

| 단계 | 결과 |
|---|---|
| 판정 v1, 3회 | 필드 일치율 83.6%. 행사 목록과 신규/변경/중복 판정은 3회 모두 같음. 흔들린 곳: 행사명 지어 붙이기, 라인업 구분자, 신뢰도 |
| 판정 v2, 3회 | 97.8% |
| 검토 1차 (v2 결과) | 검수 큐 13 · 보류 10 · 게시 불가 2. 게시 불가 2건은 두 담당의 필드 기준이 달라서 생김 |
| 판정 v3, 3회 | 96.3% (필드 3개 추가). Soap 행사 중복/변경이 실행마다 갈림 |
| 검토 2차 (v3 결과) | 검수 큐 19 · 보류 6 · 게시 불가 0. 보류 6건은 모두 포스터 판독·추정·TBA |

자세한 내용은 `docs/run-log.md`.

## 수업 후 담당을 늘리는 순서

1. 중복·변경 판정을 코드로 옮기기 (LLM이 할 일이 아님. 날짜+베뉴+시작시간 키, 정규화한 값 비교)
2. 소개 문안 담당 실행 → 3회 흔들림 확인 → 검토 담당에 "소개문이 초안 사실과 맞는지" 항목 추가
3. 수집 담당 추가 (지금은 운영자 PC Chrome에서 사람이 시킴): 크루·DJ 계정, Resident Advisor 보조 소스
4. 운영자 검수 화면을 사이트 프로토타입에 붙이기
