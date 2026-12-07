"""runs/ 와 handoff/ 를 읽어 대시보드.html 한 장을 만든다.
사용: python3 scripts/build_dashboard.py
"""
import json, os, glob, collections
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = lambda *p: os.path.join(ROOT, *p)

def num(d): return int(d.rsplit('-', 1)[1])
run_dirs = sorted([d for d in glob.glob(R('runs', '2*')) if os.path.isdir(d)], key=num)
vers = [(os.path.basename(f).split('-')[0], json.load(open(f))) for f in sorted(glob.glob(R('runs', '비교', '*-compare.json')))]
loops = []
for d in run_dirs:
    f = os.path.join(d, '검토.json')
    if os.path.exists(f):
        data = json.load(open(f)); c = collections.Counter(i['verdict'] for i in data)
        loops.append({'run': os.path.basename(d), 'queue': c['검수 큐'], 'hold': c['보류'], 'block': c['게시 불가'], 'total': len(data)})
last_dir = [d for d in run_dirs if os.path.exists(os.path.join(d, '검토.json'))][-1]
review = json.load(open(os.path.join(last_dir, '검토.json')))
draft = {(e['date'], e['venue']): e for e in json.load(open(os.path.join(last_dir, 'event_draft.json')))}
order = {'게시 불가': 0, '보류': 1, '검수 큐': 2}
queue = []
for i in sorted(review, key=lambda x: (order[x['verdict']], x['key'])):
    d, v = i['key'].split('|')[:2]; e = draft.get((d, v), {})
    why = '; '.join(f"{f['field']}: {f.get('reason','')}" for f in i.get('fails', [])) or ', '.join(f'{k} {s}' for k, s in i['fields'].items() if s != 'pass')
    queue.append({'date': d, 'venue': v, 'title': e.get('title') or '', 'status': e.get('status', ''), 'conf': i.get('judge_confidence', ''),
                  'verdict': i['verdict'], 'booking': bool(i.get('booking')), 'why': why})
collected = collections.Counter(q['verdict'] for q in queue)
# 전날까지 게시 비율: 검수 큐에 오른 행사 중 행사일 전날 이전에 준비된 비율 (수집일 2026-12-07 기준)
ready = sum(1 for q in queue if q['verdict'] == '검수 큐' and q['date'] > '2026-12-08')
data = {
 'collected': '2026-12-07', 'lastRun': os.path.basename(last_dir), 'runs': len(run_dirs),
 'kpi': [
   {'label': '게시 후보 행사 수', 'value': str(collected['검수 큐']), 'unit': '건', 'note': f"오늘 수집 {len(queue)}건 중 검수 큐. 대표 승인 전이라 실제 게시는 0건"},
   {'label': '전날까지 게시 비율', 'value': f"{ready / len(queue) * 100:.0f}", 'unit': '%', 'note': '승인하면 이 비율로 게시됨. 실제 게시 기준은 미측정'},
   {'label': '예약 전환율', 'value': '미측정', 'unit': '', 'note': '사이트 공개 전. 실제 동의 주최자 0곳, 예약 버튼은 가상 데모 행사 1건'},
 ],
 'teams': [
   {'id': 'hq', 'name': '★총괄', 'state': '운영', 'out': '일 배분, handoff 모음', 'agents': ['메인 세션'], 'samples': '-', 'verdict': '-', 'rejects': '-',
    'decide': '매일 검수 큐 승인'},
   {'id': 'event', 'name': '행사등록팀', 'today': True, 'state': '운영', 'out': '검수 큐에 올릴 행사 초안', 'agents': ['event-judge', 'publish-critic'],
    'samples': f"원문 1건(행사 {len(queue)}건) · {len(run_dirs)}회차",
    'verdict': f"검수 큐 {collected['검수 큐']} · 보류 {collected['보류']} · 게시 불가 {collected['게시 불가']}",
    'rejects': str(sum(l['block'] for l in loops)), 'decide': f"보류 {collected['보류']}건 포스터 직접 확인할지, Soap 12/11 중복·변경"},
   {'id': 'content', 'name': '콘텐츠팀', 'state': '대기', 'out': '한·영 소개문', 'agents': ['copy-writer'], 'samples': '미측정', 'verdict': '미측정', 'rejects': '미측정',
    'decide': '행사등록 안정 후 가동할지'},
   {'id': 'partner', 'name': '파트너팀', 'state': '미구축', 'out': '주최자 예약대행 DM 초안', 'agents': [], 'samples': '미측정', 'verdict': '미측정', 'rejects': '미측정',
    'decide': '어느 주최자에게 먼저 연락할지'},
 ],
 'tools': ['매일 09:24 인스타 수집 (예약 작업)', '사이트 데이터 빌드 build_data.py', '중복·변경 판정 (코드로 옮길 예정)', 'compare_runs.py · build_dashboard.py'],
 'vers': [{'v': v, 'agree': j['agreement'], 'same': j['cells_same'], 'cells': j['cells'], 'runs': list(j['runs']),
           'diffs': sorted(j['field_diffs'].items(), key=lambda x: -x[1])} for v, j in vers],
 'loops': loops, 'queue': queue,
}
for t in data['teams']:
    hf = R('handoff', t['name'].lstrip('★') + '.md')
    t['handoff'] = open(hf).read() if os.path.exists(hf) else ''
page = open(R('scripts', 'dashboard_template.html')).read().replace('/*DATA*/null', json.dumps(data, ensure_ascii=False))
open(R('대시보드.html'), 'w').write(page)
print('wrote 대시보드.html')
