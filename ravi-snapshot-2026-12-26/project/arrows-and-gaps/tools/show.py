import json, sys, re, collections
d = json.load(open(sys.argv[1]))
grp = len(sys.argv) > 2
print(d['scene'], d['unit'], d['range'], 'n', d['n'])
rows = sorted(d['objs'].items(), key=lambda x: x[1]['spans'][0][0])
if grp:
    g = collections.defaultdict(list)
    for k, r in rows:
        g[(re.sub(r'\d+', '#', k.split(' | ')[0]) + (' | ' + k.split(' | ')[1].split(' ')[0] if ' | ' in k else ''), r['role'])].append((k, r))
    for (base, role), lst in g.items():
        Ls = [r['best'][1]['len'] for k, r in lst]; Ws = [r['best'][1]['wid'] for k, r in lst]
        sp = min(r['spans'][0][0] for k, r in lst), max(r['spans'][-1][1] for k, r in lst)
        print(f"{base[:40]:40} {role:5} n={len(lst):3} span={sp} L={min(Ls)}-{max(Ls)} W={min(Ws)}-{max(Ws)} nv={lst[0][1]['nverts']} mat={lst[0][1]['mat']}")
else:
    for k, r in rows:
        b = r['best']
        print(f"{k[:38]:38} {r['role']:5} {r['type'][:4]} nv={r['nverts']:4} par={r['parent'][:2]} mat={(r['mat'] or '')[:28]} spans={r['spans'][:3]}{'...' if len(r['spans'])>3 else ''} best={b[0]} L={b[1]['len']} W={b[1]['wid']} c=({b[1]['cx']},{b[1]['cy']})")
