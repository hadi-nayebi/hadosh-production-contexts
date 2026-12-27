"""U4-C2-ROWS shared readers + the merge semantics of spec-c2-fill.json entries (used by build and check).
Reads only: unit4-build/dump (v3, Blender-evaluated), unit4-build/dump-v5 (v5, Blender-evaluated), unit4-build/spec
(read only), take WAV word frames via work/u4-c1-rows-a/rows_a_lib.word_frames. Never writes spec/."""
import copy, json, os, sys
import numpy as np

PROJ = os.path.expanduser('~/workspace/projects/section-zero-blender')
U4 = os.path.join(PROJ, 'unit4-build')
SPEC = os.path.join(U4, 'spec')
FILL = os.path.join(U4, 'spec-c2-fill.json')
C2 = (681, 1298)
sys.path.insert(0, os.path.join(PROJ, 'kit'))
sys.path.insert(0, os.path.join(PROJ, 'work/u4-c1-rows-a'))
import sparse_keys as S          # kit F-curve evaluator (Blender fcurve.cc mirror) + exact sparse fitter
import rows_a_lib as RA          # take-onset word frames (U4-C1-ROWS-A, reviewed method)


class Refused(Exception):
    pass


def J(p):
    if not os.path.exists(p):
        raise Refused('missing input: %s' % p)
    with open(p) as fh:
        try:
            return json.load(fh)
        except ValueError as e:
            raise Refused('malformed JSON %s: %s' % (p, e))


def dump(label='v3'):
    d = os.path.join(U4, 'dump' if label == 'v3' else 'dump-v5')
    m = J(os.path.join(d, label + '.json'))
    nf, nk = m['shapes']['pres.u8']
    mw = np.memmap(os.path.join(d, label + '.mw.f32'), dtype='<f4', mode='r').reshape(nf, nk, 3, 4)
    pres = np.memmap(os.path.join(d, label + '.pres.u8'), dtype='u1', mode='r').reshape(nf, nk)
    ch = np.memmap(os.path.join(d, label + '.ch.f32'), dtype='<f4', mode='r').reshape(tuple(m['shapes']['ch.f32']))
    return m, mw, pres, ch


def oi(m, n):
    if n not in m['keys']:
        raise Refused('object not in dump: %r' % n)
    return m['keys'].index(n)


def M4(a):
    a = np.asarray(a, float); o = np.eye(4); o[:3, :] = a; return o


def chan(m, ch, name):
    if name not in m['channels']:
        raise Refused('channel not in dump: %r' % name)
    return np.asarray(ch[:, m['channels'].index(name)], float)


_CAMC = {}
def project(m, mw, ch, f, pts):
    key = (id(mw), f)
    if key not in _CAMC:
        cam = M4(mw[f - 1, oi(m, m['camera_key_exact'])])
        _CAMC[key] = (np.linalg.inv(cam), float(ch[f - 1, m['channels'].index('camera|lens')]),
                      float(ch[f - 1, m['channels'].index('camera|sensor_width')]))
    inv, lens, sens = _CAMC[key]
    rel = np.asarray(pts, float) @ inv[:3, :3].T + inv[:3, 3]
    d = -rel[:, 2]; fx = lens / sens * 1280.0
    return np.stack([640 + fx * rel[:, 0] / d, 360 - fx * rel[:, 1] / d], -1)


def spec(name):
    return J(os.path.join(SPEC, name))


def word_frames():
    return RA.word_frames(('B040', 'B041', 'B042', 'B043', 'B044'))


def word(wf, beat, w, nth=1):
    return RA.word(wf, beat, w, nth)


def evalc(keys, f):
    return S.eval_fcurve(keys, f, 'CONSTANT')


# ------------------------------------------------------------- merge semantics (reference implementation)
OPS = {
    'replace_channel': 'anim.json channels: the entry with owner/path/index == select is replaced by value (full channel); appended if absent (U4-C1-ROWS-B semantics)',
    'add_static': 'anim.json static: append value (full static channel); refuse if owner/path/index already in static or channels',
    'replace_runs': 'u4-hide-render.json objects[select.object].runs = value (U4-C1-ROWS-A semantics)',
    'set': 'target JSON: walk select.path (list of keys/indices) and set the last one to value',
    'splice_keys': 'look.json params entry owner/path/index == select: drop its keys with window[0] <= co.x <= window[1], insert value keys, sort by frame (keys outside C2 untouched, so C1/C3 fills stay valid)',
    'add_difference': 'intended-differences.json differences: append value; refuse a duplicate id',
    'assert': 'no write: target value at select.path must equal value (checked by check_c2.py and by the merge)',
    'requirement': 'no spec write: names the owner job and the requirement it must carry (rule 13)',
}


def _walk(d, path):
    for p in path[:-1]:
        d = d[p]
    return d, path[-1]


def apply(entries, specs):
    """specs: {file: json} -> new dict of deep copies with entries applied. Refuses by name."""
    out = {k: copy.deepcopy(v) for k, v in specs.items()}
    for e in entries:
        op, t = e['op'], e.get('target')
        if op not in OPS:
            raise Refused('unknown op %r (%s)' % (op, e.get('row')))
        if op in ('requirement',):
            continue
        if t not in out:
            raise Refused('entry %s targets %r not loaded' % (e['row'], t))
        d = out[t]; s = e.get('select') or {}
        if op == 'replace_channel':
            d['channels'] = [c for c in d['channels'] if not (c['owner'] == s['owner'] and c['path'] == s['path'] and c['index'] == s['index'])]
            d['channels'].append(copy.deepcopy(e['value']))
        elif op == 'add_static':
            for lst in ('static', 'channels'):
                if any(c['owner'] == s['owner'] and c['path'] == s['path'] and c['index'] == s['index'] for c in d[lst]):
                    raise Refused('add_static %s %s %d exists in %s' % (s['owner'], s['path'], s['index'], lst))
            d['static'].append(copy.deepcopy(e['value']))
        elif op == 'replace_runs':
            if s['object'] not in d['objects']:
                raise Refused('replace_runs: %r not in hide layer' % s['object'])
            d['objects'][s['object']]['runs'] = copy.deepcopy(e['value'])
        elif op == 'set':
            p, k = _walk(d, s['path']); p[k] = copy.deepcopy(e['value'])
        elif op == 'assert':
            p, k = _walk(d, s['path'])
            if p[k] != e['value']:
                raise Refused('assert %s: %s = %r, want %r' % (e['row'], s['path'], p[k], e['value']))
        elif op == 'splice_keys':
            hit = [c for c in d['params'] if c['owner'] == s['owner'] and c['path'] == s['path'] and c['index'] == s['index']]
            if len(hit) != 1:
                raise Refused('splice_keys: %d look params for %s %s %d' % (len(hit), s['owner'], s['path'], s['index']))
            lo, hi = e['window']
            ks = [k for k in hit[0]['keys'] if not (lo <= k['co'][0] <= hi)] + copy.deepcopy(e['value'])
            hit[0]['keys'] = sorted(ks, key=lambda k: k['co'][0])
        elif op == 'add_difference':
            if any(x['id'] == e['value']['id'] for x in d['differences']):
                raise Refused('add_difference duplicate id %r' % e['value']['id'])
            d['differences'].append(copy.deepcopy(e['value']))
    return out


TARGETS = ('anim.json', 'layout.json', 'u4-hide-render.json', 'photo.json', 'intended-differences.json',
           'look.json', 'sound.json', 'leaders.json')


def load_specs():
    return {t: spec(t) for t in TARGETS}
