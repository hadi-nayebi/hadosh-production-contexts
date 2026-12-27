import glob, json, re
names, envs, multi = set(), set(), []
for f in sorted(glob.glob('unit*-build/spec/sets.json')):
    s = json.load(open(f))
    if 'hubs' in s: multi.append(f); names |= set(s['hubs'])
    for g in s.get('grids', []): envs.add(g.get('env'))
outside = [n for n in names if not re.fullmatch(r'Hub \| \S.*', n)] + [e for e in envs if e not in ('computer', 'workshop')]
print('multi specs', multi, 'hub names', sorted(names), 'envs', sorted(map(str, envs)))
print('count_outside', len(outside), outside)
