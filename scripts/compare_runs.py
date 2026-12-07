"""같은 입력으로 돌린 여러 실행 결과(runs/<ver>/run*.json)를 비교해 흔들리는 곳을 찾는다.
사용: python3 scripts/compare_runs.py runs/v1
매칭 키: date|venue (같은 날 같은 베뉴 행사가 둘 이상이면 title 앞 12자까지 붙임)
"""
import json, sys, glob, os, collections
FIELDS = ['start_time','end_time','title','lineup','lineup_sub','host','entry','price','tickets','link','status','confidence']
def norm(v):
    if v is None: return ''
    if isinstance(v, list): v = ', '.join(map(str, v))
    return str(v).strip()
def load(d):
    runs = {}
    for f in sorted(glob.glob(os.path.join(d, 'run*.json'))):
        runs[os.path.basename(f)[:-5]] = json.load(open(f))
    return runs
def keyed(items):
    out = {}; cnt = collections.Counter((norm(i.get('date')), norm(i.get('venue')).lower()) for i in items)
    for i in items:
        k = (norm(i.get('date')), norm(i.get('venue')).lower())
        key = '|'.join(k) if cnt[k] == 1 else '|'.join(k) + '|' + norm(i.get('title'))[:12].lower()
        out[key] = i
    return out
def compare(d):
    runs = load(d); names = list(runs)
    K = {n: keyed(runs[n]) for n in names}
    allkeys = sorted(set().union(*[set(k) for k in K.values()]))
    rep = {'dir': d, 'runs': {n: len(runs[n]) for n in names}, 'keys': len(allkeys),
           'in_all': 0, 'missing': [], 'field_diffs': collections.Counter(), 'examples': [], 'cells': 0, 'cells_same': 0}
    for k in allkeys:
        present = [n for n in names if k in K[n]]
        if len(present) < len(names):
            rep['missing'].append({'key': k, 'in': present}); continue
        rep['in_all'] += 1
        present_fields = [f for f in FIELDS if any(f in K[n][k] for n in names)]  # 그 버전에 있는 필드만
        for f in present_fields:
            vals = [norm(K[n][k].get(f)) for n in names]
            rep['cells'] += 1
            if len(set(vals)) == 1: rep['cells_same'] += 1
            else:
                rep['field_diffs'][f] += 1
                if len(rep['examples']) < 40: rep['examples'].append({'key': k, 'field': f, 'values': vals})
    rep['agreement'] = round(rep['cells_same'] / max(rep['cells'], 1), 3)
    rep['field_diffs'] = dict(rep['field_diffs'])
    return rep
if __name__ == '__main__':
    r = compare(sys.argv[1])
    json.dump(r, open(os.path.join(sys.argv[1], 'compare.json'), 'w'), ensure_ascii=False, indent=1)
    print(json.dumps({k: r[k] for k in ['runs','keys','in_all','agreement','field_diffs']}, ensure_ascii=False))
    for m in r['missing']: print('MISSING', m)
    for e in r['examples']: print('DIFF', e['key'], e['field'], e['values'])
