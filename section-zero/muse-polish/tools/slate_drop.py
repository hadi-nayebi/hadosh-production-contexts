#!/usr/bin/env python3
"""Remove the rough slates (P110) for one stretch once its real build lands.
usage: python3 tools/slate_drop.py <stretch>   e.g. b036-040
Removes slate groups whose "stretch" matches, their card assets/PNGs, and slate voice clips for those beats
(the stretch build places its own voice), then re-applies tools/slate_xfade.py (P136). Run from the worktree root; then run the validator."""
import json, pathlib, sys
st = sys.argv[1]; F = pathlib.Path('system/scenes/section-zero/slates.json'); A = pathlib.Path('system/scenes')
raw = F.read_text(); d = json.loads(raw)
g = d['nodes']['slates'][0]; drop = [k for k in g['children'] if k.get('stretch') == st]
beats = {k['id'][len('slate-'):] for k in drop}
g['children'] = [k for k in g['children'] if k.get('stretch') != st]
for b in beats:
    aid = f'slate-card-{b.lower()}'
    a = d['assets'].pop(aid, None)
    if a and (A / a['src']).exists(): (A / a['src']).unlink()
    d['assets'].pop(f'slate-ravi-{b.lower()}', None)
d['audio_runs']['slate-voice'] = [c for c in d['audio_runs']['slate-voice'] if c['id'][len('slate-voice-'):].upper() not in {x.upper() for x in beats}]
F.write_text(json.dumps(d, ensure_ascii=False, indent=1) + '\n')
# P136: re-derive the slate fades for the new neighbours (touching slates cross-fade; the slate now followed by the built
# stretch holds its plate until that stretch's bg is opaque, then dissolves out). Idempotent.
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import slate_xfade
slate_xfade.apply_wt('.')
print(json.dumps({'stretch': st, 'dropped_beats': sorted(beats), 'slates_left': len(g['children'])}))
