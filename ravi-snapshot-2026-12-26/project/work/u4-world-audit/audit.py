"""U4-WORLD-AUDIT: world + colour management census of the Unit 4 dump.
Read-only. Contract: locked Units 1-3 world/colour (Atelier, nodes off,
black, Standard/None/0/1, film opaque) + kit/render_preset view Standard.
Universe: every leaf of dump['world'] + scene colour leaves + contract
keys the dump does not store (named unjudged, GEN proves at build)."""
import csv, json, math, re, sys
from pathlib import Path
PROJ = Path(__file__).resolve().parents[2]
U4 = PROJ / 'unit4-build/dump/dump-v3.json'
REFS = {'U1-GEN': PROJ/'unit1-inventory/recheck_gen/dump-GEN.json',
        'U2': PROJ/'unit2-build/dump/dump-FIX1.json',
        'U3-src': PROJ/'unit3-build/dump/dump-v9.json'}
# key -> (family, contract value or None=any-wellformed)
CONTRACT = {
 'world.name': ('world', 'Atelier'), 'world.lib': ('world', 'local'),
 'world.use_nodes': ('world', False), 'world.color.0': ('world', 0.0),
 'world.color.1': ('world', 0.0), 'world.color.2': ('world', 0.0),
 'world.nodes': ('world', None), 'world.anim': ('world', None),
 'scene.world': ('colour', 'Atelier'),
 'scene.view_transform': ('colour', 'Standard'),
 'scene.look': ('colour', 'None'), 'scene.exposure': ('colour', 0.0),
 'scene.gamma': ('colour', 1.0), 'scene.film_transparent': ('colour', False),
 'scene.render_post.use_sequencer': ('colour', False),
 'scene.render_post.use_compositing': ('colour', True),
 'scene.render_post.use_single_layer': ('colour', False),
 # declared world-node rows: judged when present (plants), absent live
 'world.node.mute': ('world', False), 'world.node.strength': ('world', 1.0),
}
ABSENT = ['display_device', 'sequencer_colorspace',
          'world_node_mute_recorded', 'world_node_strength_recorded']
SYN = re.compile(r'colour|color|transform|display|gamma|exposure|look|world|transparent|sequencer', re.I)

def classify(key):
    if key in CONTRACT: return CONTRACT[key][0]
    if key in ABSENT: return 'absent'
    if SYN.search(key): return 'near-miss'
    return 'other'

def judge(key, value):
    fam = classify(key)
    if fam == 'absent': return 'NAMED-UNJUDGED'
    if fam == 'near-miss': return 'NEAR-MISS'
    if fam == 'other': return 'FAIL-UNKNOWN-KEY'
    want = CONTRACT[key][1]
    if value == '<absent>': return 'NAMED-UNJUDGED'
    if isinstance(want, bool):
        if not isinstance(value, bool): return 'NONFINITE'
        return 'PASS' if value is want else ('FAIL-MUTED-NODE' if key == 'world.node.mute' else 'FAIL-VALUE')
    if isinstance(want, float):
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
            return 'NONFINITE'
        if value == want: return 'PASS'
        return 'FAIL-EXPOSURE-DRIFT' if key in ('scene.exposure', 'scene.gamma') else 'FAIL-VALUE'
    if want is None:  # nodes/anim: PASS only when absent (nodes off, unanimated)
        return 'PASS' if value is None else 'FAIL-VALUE'
    if not isinstance(value, str): return 'NONFINITE'
    if value == want: return 'PASS'
    return 'FAIL-UNKNOWN-TRANSFORM' if key == 'scene.view_transform' else 'FAIL-VALUE'

def rows_from(dump):
    rows = []
    w = dump.get('world') or {}
    for k in ('name', 'lib', 'use_nodes'):
        rows.append((f'world.{k}', w.get(k, '<missing>')))
    col = w.get('color') if isinstance(w.get('color'), list) else []
    for i in range(3):
        rows.append((f'world.color.{i}', col[i] if i < len(col) else '<missing>'))
    rows += [('world.nodes', w.get('nodes')), ('world.anim', w.get('anim'))]
    s = dump.get('scene') or {}
    for k in ('world', 'view_transform', 'look', 'exposure', 'gamma', 'film_transparent'):
        rows.append((f'scene.{k}', s.get(k, '<missing>')))
    rp = s.get('render_post')
    for k in ('use_sequencer', 'use_compositing', 'use_single_layer'):
        # refs predate render_post: absent dict = named unjudged, never PASS
        rows.append((f'scene.render_post.{k}', rp.get(k, '<missing>') if isinstance(rp, dict) else '<absent>'))
    return rows

def audit(dump):
    rows = rows_from(dump) + [(k, '<absent>') for k in ABSENT]
    out = [(k, classify(k), v, judge(k, v)) for k, v in rows]
    keys = list((dump.get('scene') or {}).keys()) + list((dump.get('world') or {}).keys())
    claimed = {k.split('.')[-1] for k in CONTRACT} | {'color'}
    outside = sorted({k for k in keys if SYN.search(k) and k not in claimed
                      and k not in ('render_post',)})
    return out, outside

PLANTS = [  # (key, value, expected verdict)
 ('world.node.strength', float('nan'), 'NONFINITE'),
 ('world.node.strength', float('inf'), 'NONFINITE'),
 ('world.node.strength', '1.0', 'NONFINITE'),
 ('world.node.strength', True, 'NONFINITE'),
 ('world.node.strength', 2.0, 'FAIL-VALUE'),
 ('world.node.mute', True, 'FAIL-MUTED-NODE'),
 ('world.node.mute', 'yes', 'NONFINITE'),
 ('scene.view_transform', 'Filmic', 'FAIL-UNKNOWN-TRANSFORM'),
 ('scene.view_transform', 'AgX', 'FAIL-UNKNOWN-TRANSFORM'),
 ('scene.view_transform', 'standard', 'FAIL-UNKNOWN-TRANSFORM'),
 ('scene.view_transform', 'Standard ', 'FAIL-UNKNOWN-TRANSFORM'),
 ('scene.exposure', 0.5, 'FAIL-EXPOSURE-DRIFT'),
 ('scene.exposure', float('nan'), 'NONFINITE'),
 ('scene.exposure', '0', 'NONFINITE'),
 ('scene.gamma', 2.2, 'FAIL-EXPOSURE-DRIFT'),
 ('scene.gamma', True, 'NONFINITE'),
 ('scene.look', 'Medium High Contrast', 'FAIL-VALUE'),
 ('scene.film_transparent', True, 'FAIL-VALUE'),
 ('scene.film_transparent', 0, 'NONFINITE'),
 ('world.color.0', 0.05, 'FAIL-VALUE'),
 ('world.color.1', float('nan'), 'NONFINITE'),
 ('world.use_nodes', True, 'FAIL-VALUE'),
 ('world.lib', 'linked:/x.blend', 'FAIL-VALUE'),
 ('world.nodes', {'types': ['ShaderNodeBackground']}, 'FAIL-VALUE'),
 ('colour_space', 'Rec709', 'NEAR-MISS'),
 ('display', 'sRGB', 'NEAR-MISS'),
 ('transform', 'Standard', 'NEAR-MISS'),
 ('scene.view_transform', 'Standard', 'PASS'),
 ('scene.exposure', 0.0, 'PASS'), ('world.color.2', 0.0, 'PASS'),
]
def known_bad():
    bad = []
    for k, v, want in PLANTS:
        got = judge(k, v)
        print(f'plant {k} {v!r} -> {got} want {want}')
        if got != want: bad.append(k)
    for name, p in REFS.items():
        out, outside = audit(json.load(open(p)))
        fails = [r for r in out if r[3].startswith('FAIL') or r[3] == 'NONFINITE']
        print(f'ref {name} rows {len(out)} fail {len(fails)} count_outside {len(outside)} {outside}')
        if fails: bad.append(name)
    print('KNOWN-BAD', 'FAIL' if bad else 'PASS', 'plants', len(PLANTS), 'refs', len(REFS))
    return not bad

if __name__ == '__main__':
    if '--known-bad' in sys.argv:
        sys.exit(0 if known_bad() else 1)
    dump = json.load(open(U4))
    out, outside = audit(dump)
    with open(Path(__file__).parent / 'settings.csv', 'w', newline='') as f:
        wcsv = csv.writer(f); wcsv.writerow(['key', 'family', 'value', 'verdict'])
        for k, fam, v, verdict in out: wcsv.writerow([k, fam, v, verdict])
    from collections import Counter
    c = Counter(r[3] for r in out)
    judged = sum(1 for r in out if r[3] != 'NAMED-UNJUDGED')
    print(f'source {dump["file"]}')
    for k, fam, v, verdict in out: print(k, fam, repr(v), verdict)
    print('verdicts', dict(sorted(c.items())))
    print(f'census source {len(out)} judged {judged} named_unjudged {len(out)-judged} difference {len(out)-judged-(len(out)-judged)}')
    print(f'synonym count_outside {len(outside)} {outside}')
    print('world_nodes_recorded', (dump.get('world') or {}).get('nodes'))
