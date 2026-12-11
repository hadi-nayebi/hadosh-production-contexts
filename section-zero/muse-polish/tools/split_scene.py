#!/usr/bin/env python3
"""Split a muse-scene/2 film into a ROOT file + one FRAGMENT file per STRETCH of beats.
A stretch is a run of consecutive beats around one talking point; its size varies (Hadi 2026-12-10: 4-6 beats is the
starting distribution, not a fixed five). Stretches are listed in CONFIG "stretches" as {id, from, to, talking_point}:
membership is by position in the beats order, so a beat inserted between `from` and `to` (e.g. B042a) joins that
stretch automatically and the stretch id / fragment file name never changes. Legacy CONFIG "stretch_size": N still works.
MONOLITH may itself be a split root: it is joined first (generic $include), so re-splitting an already split film works.
The joined result (generic $include, see system/capture/scene_include.py and MuseScene.resolveIncludes)
is the same film: same nodes in the same order, same clips in the same order, same beats.

usage: split_scene.py MONOLITH.json CONFIG.json OUT_ROOT.json
  writes OUT_ROOT.json (may be the same path as MONOLITH) and <dir>/<stretch>.json next to it.
Video-specific choices (which subtree each stretch owns) live in CONFIG.json, not here.
"""
import json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'system/capture'))
import scene_include

src, cfgp, outp = map(pathlib.Path, sys.argv[1:4])
spec = scene_include.load(src); cfg = json.loads(cfgp.read_text())
D = cfg['dir']
beats = spec['beats']
order = [bt['id'] for bt in beats]
if len(set(order)) != len(order): sys.exit('beat ids are not unique')
stretches, beat_st = [], {}
if 'stretches' in cfg:
    lo_n, hi_n = cfg.get('size_range', [4, 6]); nxt = 0
    for st in cfg['stretches']:
        sid = st['id']
        if not re.fullmatch(r'[a-z0-9][a-z0-9-]*', sid): sys.exit(f'bad stretch id {sid}')
        if st['from'] not in order or st['to'] not in order: sys.exit(f'{sid}: unknown beat {st["from"]}/{st["to"]}')
        i0, i1 = order.index(st['from']), order.index(st['to'])
        if i0 != nxt: sys.exit(f'{sid}: starts at {st["from"]} but the previous stretch ended before {order[nxt] if nxt < len(order) else "the end"} (gap or overlap)')
        if i1 < i0: sys.exit(f'{sid}: to before from')
        n = i1 - i0 + 1
        if not lo_n <= n <= hi_n and not st.get('size_reason'):
            sys.exit(f'{sid}: {n} beats is outside {lo_n}-{hi_n}; give a size_reason in the config')
        stretches.append(sid); beat_st.update({order[i]: sid for i in range(i0, i1 + 1)}); nxt = i1 + 1
    if nxt != len(order): sys.exit(f'beats from {order[nxt]} on belong to no stretch')
else:   # legacy: fixed size, ids from the first/last beat number
    N = cfg['stretch_size']
    for i in range(0, len(beats), N):
        a, b = beats[i]['id'][1:], beats[min(i + N, len(beats)) - 1]['id'][1:]
        stretches.append(f'b{a}-{b}')
    beat_st = {bt['id']: stretches[i // N] for i, bt in enumerate(beats)}
spans = [(bt['start'], bt['end'], beat_st[bt['id']]) for bt in beats if 'start' in bt]
frag = {s: {'_readme': [f'Fragment of {outp.name}: beats {s.upper()} and the render subtrees / clips / signals / cues this stretch owns.',
                        'Paths (asset srcs, includes) are relative to the ROOT scene file. Joined by the generic $include (player.js).'],
            'beats': [], 'nodes': {}, 'audio': [], 'signals': {}, 'cues': {}, 'tracks': {}, 'assets': {}} for s in stretches}
ref = lambda s, ptr: {'$include': f'{D}/{s}.json#/{ptr}'}

def st_of_time(t):
    for a, b, s in spans:
        if a <= t < b: return s
    return stretches[-1] if t >= spans[-1][0] else stretches[0]

# beats
for s in stretches: frag[s]['beats'] = [bt for bt in beats if beat_st[bt['id']] == s]
spec['beats'] = [ref(s, 'beats') for s in stretches]

# render tree
used = set()
def split_children(node):
    kids, out, run, run_st, k = node.get('children') or [], [], [], None, 0
    def flush():
        nonlocal run, run_st, k
        if run:
            k += 1; key = f"in-{node['id']}-{k}"
            frag[run_st]['nodes'][key] = run; out.append(ref(run_st, 'nodes/' + key)); run = []
        run_st = None
    for c in kids:
        cid = c.get('id'); st = cfg['nodes'].get(cid)
        if st:
            used.add(cid)
            if st != run_st: flush(); run_st = st
            run.append(c)
        else:
            flush()
            if cid in cfg['shells']: split_children(c)
            out.append(c)
    flush()
    node['children'] = out
split_children(spec['root'])
miss = set(cfg['nodes']) - used
if miss: sys.exit(f'config names nodes not found where expected: {sorted(miss)}')

# audio: voice clips by start time; listed assets (spanning score) stay in the root
out, run, run_st, k = [], [], None, 0
def aflush():
    global run, run_st, k
    if run:
        k += 1; key = f'audio-{k}'
        frag[run_st].setdefault('audio_runs', {})[key] = run; out.append(ref(run_st, 'audio_runs/' + key)); run = []
    run_st = None
for c in spec.get('audio') or []:
    if c['asset'] in cfg['root_audio_assets']: aflush(); out.append(c); continue
    st = st_of_time(c['time'][0])
    if st != run_st: aflush(); run_st = st
    run.append(c)
aflush()
spec['audio'] = out
for s in stretches: frag[s].pop('audio')

# keyed dicts: entries whose name ends in a beat id (b012, b012-13, b032b) move to that beat's stretch
for sec in cfg['keyed_by_beat_suffix']:
    d = spec.get(sec) or {}
    for name in list(d):
        m = re.search(r'-b(\d{3})([a-z]?)', name)   # beat ids may carry a letter (B027a); "-b032b" falls back to B032 if no B032b
        st = cfg.get(sec + '_extra', {}).get(name) or (
            (beat_st.get('B' + m.group(1) + m.group(2)) or beat_st.get('B' + m.group(1))) if m else None)
        if st: frag[st][sec][name] = d.pop(name)
for sec in ('signals', 'cues', 'tracks', 'assets'):
    d = spec.setdefault(sec, {}); d['$include'] = [f'{D}/{s}.json#/{sec}' for s in stretches]

spec['_readme'] = [l for l in (spec.get('_readme') or []) if not str(l).startswith('SPLIT (')] + [
    f'SPLIT (2026-12-10): this ROOT file holds the film-wide parts (objective, story, units, set, grade, warps, cameras, master, score, '
    f'shared assets/cues/tracks, the shared room/table and the shell groups). Each stretch (a run of beats around one talking point, '
    f'usually 4-6 beats; list and talking points in the split config) lives in {D}/<stretch>.json '
    '(its beats, the render subtrees it owns, its voice clips, its signals/cues, and NEW assets/cues/tracks it adds). The generic '
    '$include (player.js MuseScene.resolveIncludes; system/capture/scene_include.py) joins them into one film. Ownership: tools/split_config.section-zero.json.']
od = outp.parent / D; od.mkdir(parents=True, exist_ok=True)
for s in stretches:
    (od / f'{s}.json').write_text(json.dumps(frag[s], ensure_ascii=False, indent=1) + '\n')
outp.write_text(json.dumps(spec, ensure_ascii=False, indent=1) + '\n')
print('root', outp, outp.stat().st_size, 'bytes;', len(stretches), 'fragments in', od)
for s in stretches:
    f = frag[s]; print(f'  {s}: {len(f["beats"])} beats, {sum(len(v) for v in f["nodes"].values())} subtrees, '
                       f'{sum(len(v) for v in f.get("audio_runs", {}).values())} clips, {len(f["signals"])} signals, {len(f["cues"])} cues, '
                       f'{(od / (s + ".json")).stat().st_size} bytes')
