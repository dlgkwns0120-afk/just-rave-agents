"""runs/ 결과를 읽어 dashboard/index.html 한 장을 만든다.
사용: python3 scripts/compare_runs.py runs/v1 (v2, v3 각각) 후 python3 scripts/build_dashboard.py
"""
import json, os, glob, html, collections
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = lambda *p: os.path.join(ROOT, *p)
vers = []
for d in sorted(glob.glob(R('runs', 'v*'))):
    c = R(d, 'compare.json')
    if os.path.exists(c):
        j = json.load(open(c)); vers.append((os.path.basename(d), j))
critics = []
for f in sorted(glob.glob(R('runs', 'critic', 'critic_on_*.json'))):
    critics.append((os.path.basename(f)[10:-5], json.load(open(f))))
last_name, last = critics[-1]
draft = {}
src = last_name.split('_')  # v3_run1
for e in json.load(open(R('runs', src[0], src[1] + '.json'))):
    draft[(e['date'], e['venue'])] = e
esc = lambda s: html.escape(str(s))
STATUS = {'검수 큐': ('good', '✓'), '보류': ('warning', '!'), '게시 불가': ('critical', '✕')}

# tiles
cnt = collections.Counter(i['verdict'] for i in last)
tiles = [('수집 행사', len(last), '오늘 원문 25건 판정'), ('검수 큐', cnt['검수 큐'], '운영자 승인 대기'),
         ('보류', cnt['보류'], '추정·TBA 포함'), ('게시 불가', cnt['게시 불가'], '핵심 필드 불일치'),
         ('예약 버튼', sum(1 for i in last if i.get('booking')), '동의 받은 행사만'),
         ('판정 일치율', f"{vers[-1][1]['agreement']*100:.1f}%", '같은 입력 3회, 필드 단위')]
tiles_html = ''.join(f'<div class="tile"><div class="tl">{a}</div><div class="tv">{b}</div><div class="ts">{c}</div></div>' for a, b, c in tiles)

# chart 1: agreement per version
bars = ''
for v, j in vers:
    pct = j['agreement'] * 100
    diffs = ', '.join(f'{k} {n}' for k, n in sorted(j['field_diffs'].items(), key=lambda x: -x[1])) or '없음'
    bars += (f'<div class="brow" tabindex="0"><div class="bl">{v}</div><div class="btrack">'
             f'<div class="bar" style="width:{pct:.1f}%"></div></div><div class="bv">{pct:.1f}%</div>'
             f'<div class="tip"><b>{v}</b> · 일치 {j["cells_same"]}/{j["cells"]}칸<br>흔들린 필드: {esc(diffs)}</div></div>')

# chart 2: critic verdicts per round
order = ['검수 큐', '보류', '게시 불가']
vrows = ''
for name, data in critics:
    c = collections.Counter(i['verdict'] for i in data); tot = len(data)
    segs = ''.join(f'<div class="seg s-{STATUS[k][0]}" style="width:{c[k]/tot*100:.2f}%" tabindex="0"><div class="tip"><b>{k}</b> {c[k]}건</div></div>' for k in order if c[k])
    lab = ' · '.join(f'{STATUS[k][1]} {k} {c[k]}' for k in order)
    vrows += f'<div class="vrow"><div class="bl">{esc(name)}</div><div class="stack">{segs}</div><div class="vl">{lab}</div></div>'
legend = ''.join(f'<span class="lg"><i class="sw s-{STATUS[k][0]}"></i>{STATUS[k][1]} {k}</span>' for k in order)

# table
rows = ''
for i in sorted(last, key=lambda x: (order[::-1].index(x['verdict']), x['key'])):
    d, vn = i['key'].split('|')[:2]
    e = draft.get((d, vn), {})
    why = '; '.join(f"{f['field']}: {f.get('reason','')}" for f in i.get('fails', [])) or ', '.join(f'{k} {v}' for k, v in i['fields'].items() if v != 'pass') or '-'
    st, ic = STATUS[i['verdict']]
    rows += (f'<tr><td>{esc(d)}</td><td>{esc(vn)}</td><td>{esc(e.get("title") or i.get("title") or "(행사명 없음)")}</td>'
             f'<td>{esc(e.get("status",""))}</td><td>{esc(i.get("judge_confidence",""))}</td>'
             f'<td><span class="pill p-{st}">{ic} {esc(i["verdict"])}</span></td><td>{"예약 가능" if i.get("booking") else ""}</td><td class="why">{esc(why)}</td></tr>')

page = open(R('scripts', 'dashboard_template.html')).read()
for k, v in {'{{TILES}}': tiles_html, '{{BARS}}': bars, '{{VROWS}}': vrows, '{{LEGEND}}': legend, '{{ROWS}}': rows, '{{SRC}}': esc(last_name)}.items():
    page = page.replace(k, v)
os.makedirs(R('dashboard'), exist_ok=True)
open(R('dashboard', 'index.html'), 'w').write(page)
print('wrote dashboard/index.html')
