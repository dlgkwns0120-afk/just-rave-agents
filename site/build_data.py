"""엑셀(seoul_club_events.xlsx) -> 사이트 데이터(data/*.json) 변환.
사용: python3 build_data.py   (엑셀을 고친 뒤 실행하고 사이트를 다시 게시)
- 베뉴 좌표/한영 이름은 아래 VENUE_META에서 관리 (좌표는 대략값)
- 예약대행 동의 행사는 data/consent.json 에 "날짜|베뉴|행사명" 형식으로 추가
"""
import json, os, re, openpyxl, datetime
HERE = os.path.dirname(os.path.abspath(__file__))
XLSX = os.path.join(HERE, 'seoul_club_events.xlsx')

# key: 이벤트 시트의 베뉴 표기 / en, ko, 대략 좌표(lat, lng)
VENUE_META = {
 'Cakeshop':   ('Cakeshop', '케이크샵', 37.5345, 126.9946),
 'Faust':      ('Faust', '파우스트', 37.5339, 126.9938),
 'Soap':       ('Soap', '소프', 37.5353, 126.9967),
 'Teller':     ('Teller', '텔러', 37.5351, 126.9928),
 'Volnost':    ('Volnost', '볼노스트', 37.5343, 126.9905),
 'Kockiri':    ('Kockiri', '코끼리', 37.5326, 126.9975),
 'MODECi':     ('MODECi', '모데시', 37.5509, 126.9216),
 'UNDERCITY':  ('UNDERCITY', '언더시티', 37.5447, 127.0561),
 'vurt.':      ('vurt.', '벌트', 37.5492, 126.9139),
 'Pistil':     ('Pistil', '피스틸', 37.5329, 126.9921),
 'Nyapi':      ('Nyapi', '냐피', 37.5346, 126.9893),
 'Hertz':      ('Hertz', '헤르츠', 37.5357, 126.9952),
 'Paper & Shelter': ('Paper & Shelter', '페이퍼 앤 셸터', 37.5336, 126.9957),
 'BBCB':       ('BBCB', '베통브뤼+콘크리트바', 37.5334, 126.9910),
 'The Henz Club': ('The Henz Club', '헨즈클럽', 37.5497, 126.9203),
 'Club Horn':  ('Club Horn', '클럽 혼', 37.5516, 126.9232),
 'Macaroni Funky Club': ('Macaroni Funky Club', '마카로니 펑키 클럽', 37.5524, 126.9208),
 'Channel 1969': ('Channel 1969', '채널 1969', 37.5622, 126.9252),
 'The Edge Seoul': ('The Edge Seoul', '디엣지', 37.5662, 126.9915),
 'Frame Seoul': ('Frame Seoul', '프레임', 37.5243, 127.0472),
}

def clean(v):
    if v is None: return ''
    s = str(v).strip()
    return '' if s in ('None',) else s

def key_for(name):
    for k in sorted(VENUE_META, key=len, reverse=True):
        if name.startswith(k): return k
    return name.split(' ')[0]

wb = openpyxl.load_workbook(XLSX, data_only=True)
venues = []
for r in list(wb['Venues'].iter_rows(values_only=True))[1:]:
    if not r[0]: continue
    k = key_for(clean(r[0]))
    en, ko, lat, lng = VENUE_META.get(k, (k, '', None, None))
    area = clean(r[1]).split(' ')
    ig = clean(r[3])
    venues.append({'id': k, 'en': en, 'ko': ko, 'full': clean(r[0]),
        'areaKo': area[0], 'areaEn': ' '.join(area[1:]) or area[0],
        'genre': clean(r[2]), 'ig': '' if ig.startswith('(') else ig,
        'igStatus': clean(r[4]), 'addr': clean(r[5]), 'lat': lat, 'lng': lng})

events = []
for r in list(wb['Events'].iter_rows(values_only=True))[1:]:
    if not r[0]: continue
    d = clean(r[0])
    if isinstance(r[0], (datetime.date, datetime.datetime)): d = r[0].strftime('%Y-%m-%d')
    m = re.match(r'(\d{4})-(\d{2})-(\d{2})~(\d{2})-(\d{2})', d)
    start, end = (d, d)
    if m: start, end = f'{m[1]}-{m[2]}-{m[3]}', f'{m[1]}-{m[4]}-{m[5]}'
    events.append({'start': start, 'end': end, 'time': clean(r[2]).replace('(포스터)', ''),
        'venue': key_for(clean(r[3])), 'title': clean(r[4]), 'lineup': clean(r[5]),
        'price': clean(r[6]), 'tickets': clean(r[7]), 'link': clean(r[8]),
        'note': clean(r[9]), 'collected': clean(r[10])})

json.dump(venues, open(os.path.join(HERE, 'data', 'venues.json'), 'w'), ensure_ascii=False, indent=0)
json.dump(events, open(os.path.join(HERE, 'data', 'events.json'), 'w'), ensure_ascii=False, indent=0)
cp = os.path.join(HERE, 'data', 'consent.json')
if not os.path.exists(cp):
    json.dump({'_설명': '예약대행에 동의한 행사. "날짜|베뉴|행사명". demo=true면 화면에 예시로 표시',
               'events': [{'key': '2026-12-11|Soap|MOODYMANN at Soap', 'demo': True, 'deposit': 40000},
                          {'key': '2026-12-26|UNDERCITY|ANNĒ B2B SERA J', 'demo': True, 'deposit': 23000}]},
              open(cp, 'w'), ensure_ascii=False, indent=1)
print(len(venues), 'venues,', len(events), 'events')
