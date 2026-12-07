# 실행 기록 (2026-12-07)

입력은 모두 같다: `inputs/raw_2026-12-07.md` (8개 베뉴 인스타 원문 메모), `inputs/existing_db.json` (기존 DB 5건, 그중 Faust 12/12 가격을 일부러 다르게 넣어 "변경" 판정을 시험).
각 실행은 서로의 결과를 보지 못하게 따로 돌렸다. 모델: Claude Sonnet.

## 1. 행사 판정 v1 × 3

정의: `docs/agent-versions/event-judge.v1.md` (규칙 3줄짜리 첫 버전)

- 행사 수 25건, 행사 목록, 신규/변경/중복 판정: 3회 모두 같음
- 필드 일치율 83.6%. 흔들린 필드: lineup 11, title 10, confidence 7, tickets 4, price 3, start/end_time 각 1
- 예시
  - 행사명이 없는 Teller 캘린더: "Teller 12/11"로 지어 붙이거나 빈칸
  - 라인업 구분자: "/" 와 ";" 가 섞임, "2ndfloor"(DJ 이름)를 공간 이름으로 오해
  - 같은 캘린더 행사에 confidence high / medium 이 갈림
  - "Door only"를 tickets에 넣거나 price에 "(현장)"으로 붙임
  - end_time에 "sunrise"
  - 베뉴명 "UNDERCITY" / "Undercity"

## 2. 고친 것 → v2

`docs/agent-versions/event-judge.v2.md`
- 표준 베뉴명 목록
- 필드별 규칙 표: 시간은 HH:MM만, 행사명은 원문 그대로·없으면 빈칸, 라인업은 배열, 가격·티켓 표기 사전
- confidence 기준을 조건으로 명시 (high/medium/low)
- 넣을 것/뺄 것 (전시·오픈덱·private 날짜는 제외), 중복 키 규칙

결과: 97.8%. 남은 흔들림 5칸 (PARISH 행사명 앞 주최명, Kiki(?) 물음표, B2B 표기 등)

## 3. 검토 담당 연결 1차 (v2 run1 → publish-critic v1)

검수 큐 13 · 보류 10 · 게시 불가 2.
- 게시 불가 2건과 보류 4건은 초안이 틀린 게 아니라 **두 담당의 기준이 달라서** 생김
  - 판정 담당은 "Tanz bar 라인업은 notes로" 배웠는데 검토 담당은 라인업 누락으로 봄
  - "FLINTA only" 같은 입장 조건을 담을 칸이 없어 notes에 들어감 → 검토 담당은 입장 조건 누락으로 게시 불가
  - "Forest Creek"(장소 이름)을 라인업 누락으로 오판
- 배운 것: 만드는 쪽과 검토하는 쪽은 **같은 필드 정의**를 읽어야 한다.

## 4. 고친 것 → 판정 v3, 검토 v2

- 두 담당에 같은 필드 추가: lineup_sub(보조 공간), host(주최 크루), entry(입장 조건)
- 검토 담당: "원문 값이 다른 필드나 notes에 제대로 들어가 있으면 누락이 아니다"

판정 v3 × 3: 96.3% (칸이 늘어 v2와 단순 비교는 어려움)
- 새로 생긴 흔들림: Soap 12/11 중복/변경이 실행마다 갈림. "+1 drink"가 price에서 entry로 옮겨지면서 기존 DB의 가격 문자열과 달라졌기 때문
- → 중복·변경 판정은 LLM이 아니라 코드로 해야 한다 (다음 할 일 1번)

## 5. 검토 2차 (v3 run1 → publish-critic v2)

검수 큐 19 · 보류 6 · 게시 불가 0. 예약 버튼 2건 (동의 목록의 Soap 12/11, UNDERCITY 12/26).
보류 6건은 모두 원문 자체가 불확실한 것: MODECi 포스터 판독 3건, Kockiri 포스터, Teller "Kiki(?)", UNDERCITY NYE "(TBA)".
