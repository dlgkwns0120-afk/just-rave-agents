---
name: work
description: JUST RAVE 행사 등록 한 바퀴를 돌린다. "/work <원문 파일>" 또는 "오늘 수집분 처리해"라고 할 때 사용.
---

메인 세션이 총괄한다. 서브에이전트를 부를 때는 읽을 파일 경로를 모두 알려준다.

1. 새 회차 폴더 `runs/<오늘 날짜>-<다음 번호>/`를 만들고 입력.md에 원문 경로와 담당 버전을 적는다.
2. event-judge 호출: 원문 + `inputs/existing_db.json` → `event_draft.json`
3. publish-critic 호출: 원문 + event_draft + `inputs/consent.json` → `검토.json`
4. 게시 불가가 있으면 사유를 보고, 초안 문제면 2번으로 한 번만 되돌린다 (반송 한도 1회). 기준 충돌이면 되돌리지 말고 대표에게 보고.
5. `handoff/행사등록팀.md`에 결과 / 판정 / 사람이 정할 것을 적는다.
6. `python3 scripts/build_dashboard.py` 로 대시보드를 다시 만든다.

직접 쓰거나 판정을 바꾸지 않는다. 게시는 하지 않는다.
