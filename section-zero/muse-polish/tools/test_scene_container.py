#!/usr/bin/env python3
"""Selftest: scene containers (video -> unit -> scene -> beat) in both resolvers.

A tiny synthetic 2-unit / 2-scene film (no film-specific names) is resolved by
  - MuseScene.resolveSequence in system/compiler/v2/player.js (node, in a vm sandbox), and
  - scene_sequence.resolve in system/capture/scene_sequence.py,
and the test asserts:
  1. both give identical scene start/end and identical layers (S, dur, anchored node times),
  2. layer z-order is unit < scene < beat,
  3. a doc without "scenes" resolves exactly as with no scene support (no scene layer, no _scene marks),
  4. each planted mistake is refused by BOTH with the same message: an anchor to a beat outside its
     scene (pair form and bare "@beat" form), a scene outside its unit, two scenes sharing a beat,
     first beat after last, an unknown unit, a contradicting beat.scene_id.
usage: test_scene_container.py [<tree>]   (tree = the muse-polish folder; default: this file's parent's parent)
exit 0 = all pass.
"""
import copy, json, os, subprocess, sys

TREE = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
PLAYER = os.path.join(TREE, 'system/compiler/v2/player.js')
sys.path.insert(0, os.path.join(TREE, 'system/capture'))
import scene_sequence as SQ  # noqa: E402

NODE = r"""
const vm = require('vm'), fs = require('fs');
const ctx = { window: {}, console }; vm.createContext(ctx);
vm.runInContext(fs.readFileSync(process.argv[1], 'utf8'), ctx);
const docs = JSON.parse(fs.readFileSync(0, 'utf8')), out = [];
for (const d of docs) {
  try { const s = ctx.window.MuseScene.resolveSequence(d); out.push({ ok: true, spec: s }); }
  catch (e) { out.push({ ok: false, err: String(e.message) }); }
}
process.stdout.write(JSON.stringify(out));
"""


def doc():
    beat = lambda i, d: {'id': f'b{i}', 'timing': {'hold_s': d}}
    return {
        'format': 'muse-scene/2', 'sequence': {'model': 'beat-compartments/1'}, 'assets': {}, 'audio': [],
        'units': [{'id': 'u1', 'beats': ['b1', 'b3'],
                   'visual': {'nodes': [{'id': 'un', 'type': 'group', 'time': [0, ['@b3', 'beat_end']]}]}},
                  {'id': 'u2', 'beats': ['b4', 'b5']}],
        'beats': [beat(1, 2.5), beat(2, 1.25), beat(3, 3.0), beat(4, 0.75), beat(5, 2.0)],
        'scenes': [
            {'id': 'sA', 'unit': 'u1', 'beats': ['b1', 'b2'], 'title': 'first stretch', 'src': 'test',
             'visual': {'nodes': [{'id': 'sa', 'type': 'group', 'time': [['@b1', 0.5], ['@b2', 'beat_end']],
                                   'tracks': {'x': [[['@b2', 0.1], 0], [['@b2', 1.0], 10]]},
                                   'children': [{'id': 'sa2', 'type': 'group', 'time': [['@b2', 0], 3.0]}]}]}},
            {'id': 'sB', 'unit': 'u1', 'beats': ['b3', 'b3'], 'visual': {'nodes': []}},
            {'id': 'sC', 'unit': 'u2', 'beats': ['b4', 'b5'],
             'visual': {'nodes': [{'id': 'sc', 'type': 'group', 'time': [0.2, ['@b5', 1.0]]}]}},
        ],
    }


def with_beat_layer(d):
    d['beats'][1]['visual'] = {'nodes': [{'id': 'bn', 'type': 'group', 'time': [0, 1.25]}]}
    return d


def planted():
    out = []
    d = doc(); d['scenes'][0]['visual']['nodes'][0]['time'] = [0, ['@b3', 0.5]]
    out.append(('anchor to a beat outside its scene (pair)', d))
    d = doc(); d['scenes'][2]['visual']['nodes'][0]['time'] = ['@b2', 1.0]
    out.append(('anchor to a beat outside its scene (bare "@beat")', d))
    d = doc(); d['scenes'][1]['beats'] = ['b3', 'b4']
    out.append(('scene outside its unit', d))
    d = doc(); d['scenes'][1]['beats'] = ['b2', 'b3']
    out.append(('two scenes share a beat', d))
    d = doc(); d['scenes'][0]['beats'] = ['b2', 'b1']
    out.append(('first beat after last', d))
    d = doc(); d['scenes'][2]['unit'] = 'u9'
    out.append(('unknown unit', d))
    d = doc(); d['beats'][3]['scene_id'] = 'sA'
    out.append(('beat.scene_id contradicts its scene', d))
    d = doc(); d['beats'][3]['scene_id'] = 'sZ'
    out.append(('beat.scene_id names no scene', d))
    return out


def run_js(docs):
    r = subprocess.run(['node', '-e', NODE, PLAYER], input=json.dumps(docs), capture_output=True, text=True)
    if r.returncode:
        raise SystemExit('node failed: ' + r.stderr)
    return json.loads(r.stdout)


def run_py(d):
    try:
        return {'ok': True, 'spec': SQ.resolve(copy.deepcopy(d))}
    except SQ.SequenceError as e:
        return {'ok': False, 'err': str(e)}


def r6(x):
    return round(float(x), 6)


def num(v):
    # JSON from JS writes 3.0 as 3: compare numbers as rounded floats
    if isinstance(v, bool) or v is None or isinstance(v, str):
        return v
    if isinstance(v, (int, float)):
        return r6(v)
    if isinstance(v, list):
        return [num(x) for x in v]
    return {k: num(x) for k, x in v.items()}


def layer_sig(spec):
    return [{'kind': next(k for k in ('unit', 'scene', 'beat') if k in L), 'id': L.get('unit') or L.get('scene') or L.get('beat'),
             'S': r6(L['S']), 'dur': r6(L['dur']), 'nodes': json.dumps(num(L['nodes']), sort_keys=True)} for L in spec['_layers']]


def main():
    res = []
    def check(ok, name, detail=''):
        res.append(ok); print(f'{"PASS" if ok else "FAIL"} {name}{(" -- " + detail) if detail and not ok else ""}', flush=True)

    good = with_beat_layer(doc())
    noscn = with_beat_layer(doc()); del noscn['scenes']
    cases = [good, noscn] + [d for _, d in planted()]
    js = run_js(cases)
    py = [run_py(d) for d in cases]

    # 1. good doc: identical scene numbers + layers
    g_js, g_py = js[0], py[0]
    check(g_js['ok'] and g_py['ok'], 'good doc resolves in JS and Python', f'{g_js.get("err")} / {g_py.get("err")}')
    if g_js['ok'] and g_py['ok']:
        sj = [(s['id'], r6(s['start']), r6(s['end'])) for s in g_js['spec']['scenes']]
        sp = [(s['id'], r6(s['start']), r6(s['end'])) for s in g_py['spec']['scenes']]
        check(sj == sp, 'scene start/end identical JS vs Python', f'{sj} vs {sp}')
        check(sp == [('sA', 0.0, 3.75), ('sB', 3.75, 6.75), ('sC', 6.75, 9.5)], 'scene start/end are the expected numbers', str(sp))
        print('     scenes:', sp)
        lj, lp = layer_sig(g_js['spec']), layer_sig(g_py['spec'])
        check(lj == lp, 'layers identical JS vs Python (S, dur, anchored nodes)', f'\n{lj}\n{lp}')
        check([L['kind'] for L in lp] == ['unit', 'scene', 'scene', 'beat'] and [L['id'] for L in lp] == ['u1', 'sA', 'sC', 'b2'],
              'z-order unit < scene < beat; empty scene draws nothing', str([(L['kind'], L['id']) for L in lp]))
        sa = next(L for L in g_py['spec']['_layers'] if L.get('scene') == 'sA')['nodes'][0]
        check(sa['time'] == [0.5, 3.75] and sa['tracks']['x'] == [[2.6, 0], [3.5, 10]] and sa['children'][0]['time'] == [2.5, 3.0],
              'scene anchors resolve to scene-local seconds', json.dumps(sa))
        bm = [(b['id'], b.get('_scene')) for b in g_py['spec']['beats']]
        bj = [(b['id'], b.get('_scene')) for b in g_js['spec']['beats']]
        check(bm == bj == [('b1', 'sA'), ('b2', 'sA'), ('b3', 'sB'), ('b4', 'sC'), ('b5', 'sC')], 'beat -> scene membership identical', f'{bm} / {bj}')
    # 3. no scenes: no scene layers, nothing marked, same layers both sides
    n_js, n_py = js[1], py[1]
    check(n_js['ok'] and n_py['ok'] and layer_sig(n_js['spec']) == layer_sig(n_py['spec'])
          and [L['kind'] for L in layer_sig(n_py['spec'])] == ['unit', 'beat']
          and not any('_scene' in b for b in n_py['spec']['beats'] + n_js['spec']['beats']),
          'doc without scenes: no scene layer, no beat marks, JS == Python')
    # 4. planted mistakes refused by both, same message
    for i, (name, _) in enumerate(planted()):
        a, b = js[2 + i], py[2 + i]
        check(not a['ok'] and not b['ok'] and a['err'] == b['err'], f'refused by both: {name}', f'JS={a.get("err")} PY={b.get("err")}')
        if not a['ok']:
            print('     ->', a['err'])
    print(f'SCENE-CONTAINER selftest: {sum(res)}/{len(res)} pass')
    return 0 if all(res) else 1


if __name__ == '__main__':
    sys.exit(main())
