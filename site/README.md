# site · JUST RAVE 프로토타입 사이트

이용자가 보는 화면: 한·영 행사 목록, 지도(베뉴 위치), 행사 상세, 예약 버튼 자리.
- 바로 보기: https://dlgkwns0120-afk.github.io/just-rave-agents/ (`gh-pages` 브랜치에서 배포)
- 로컬에서 보기: 이 폴더에서 `python3 -m http.server 8000` 후 http://localhost:8000 (index.html이 data/*.json을 fetch하므로 파일을 바로 열면 안 뜸)

## 파일
- `index.html` : 사이트 한 장 (지도는 그림 지도. 카카오맵은 JS 키·등록 도메인이 있어야 해서 아직 안 붙임)
- `data/events.json`, `data/venues.json` : 사이트가 읽는 데이터
- `data/consent.json` : 예약대행 동의 행사. 여기 있는 행사만 예약 버튼. 실제 동의 주최자는 아직 없고, 지금은 가상 데모 행사 1건뿐
- `data/demo.json` : 예약 흐름 시연용 가상 베뉴·행사 ([가상] 표시)
- `seoul_club_events.xlsx` : 2026-12-07 수집한 베뉴 20곳, 행사 26건
- `build_data.py` : 엑셀 → data/*.json

## 에이전트와 어떻게 이어지나
```
인스타 원문 (매일 09:24 수집, 도구)
  → 행사등록팀: event-judge → publish-critic   (runs/<날짜>-N/event_draft.json, 검토.json)
  → 대표가 검수 큐 승인                         (handoff/행사등록팀.md)
  → 승인된 행사를 seoul_club_events.xlsx에 반영 → python3 build_data.py → data/events.json
  → 사이트에 표시. consent.json에 있는 행사만 예약 버튼
```
지금은 "승인 → 엑셀 반영"을 사람이 한다. 다음 단계는 검토.json의 승인 행사를 events.json으로 바로 바꾸는 스크립트(도구)다. 판단이 필요 없는 일이라 에이전트가 아니라 코드로 둔다.

## 공개
저장소는 공개. GitHub Pages는 `gh-pages` 브랜치 루트에서 배포한다. site/를 고친 뒤에는 site/ 내용을 gh-pages 브랜치에 복사해 올려야 사이트에 반영된다.
(GitHub Actions 배포는 deploy 단계가 "artifact metadata" 오류로 계속 실패해서 브랜치 배포로 바꿨다.)
