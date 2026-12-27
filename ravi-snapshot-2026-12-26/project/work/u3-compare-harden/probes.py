"""U3-COMPARE-HARDEN known-bad / hostile probes on synthetic dumps, live compare code.

Monkeypatches compare_gen_u3.SPEC to a copied spec dir (real arrows/boats_map/sets/leaders,
per-case intended-differences.json + look.json) so probes never touch live spec/pins.
Run from PROJ: python3 work/u3-compare-harden/probes.py
Prints one line per case: name rc verdict fail-kinds. Exit 0 always (evidence, not a gate);
the README records expected before/after.
"""
import importlib.util, json, os, shutil, sys, tempfile
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
spec_mod = importlib.util.spec_from_file_location(
    'compare_gen_u3', sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'unit3-build', 'compare_gen_u3.py'))
C = importlib.util.module_from_spec(spec_mod); spec_mod.loader.exec_module(C)

NF = 10
def dump(dirpath, label, keys, types, mw, col, pres, channels, ch):
    os.makedirs(dirpath, exist_ok=True)
    h = {'n_frames': NF, 'frames': [1, NF], 'keys': keys, 'types': types,
         'camera_key': 'Camera', 'camera_key_exact': 'Camera', 'res': [1280, 720],
         'channels': channels, 'sha256_before': 'x' * 64, 'unreadable': {}}
    json.dump(h, open(os.path.join(dirpath, label + '.json'), 'w'))
    np.asarray(mw, '<f4').tofile(os.path.join(dirpath, label + '.mw.f32'))
    np.asarray(col, '<f4').tofile(os.path.join(dirpath, label + '.col.f32'))
    np.asarray(pres, 'u1').tofile(os.path.join(dirpath, label + '.pres.u8'))
    np.asarray(ch, '<f4').tofile(os.path.join(dirpath, label + '.ch.f32'))

def scene(box_x=None, box_pres=None, extra=False, extra_pres=1, extra_y=0.0, lens=35.0, bevel=0.5, look_val=0.25,
          bevel_chan=True, look_chan=None, nan_bevel=False):
    keys = ['Camera', 'Box'] + (['Extra'] if extra else [])
    types = {'Camera': 'CAMERA', 'Box': 'MESH', 'Extra': 'MESH'}
    mw = np.tile(np.eye(3, 4), (NF, len(keys), 1, 1)).astype(float)
    for f in range(NF):
        mw[f, 1, 0, 3] = (box_x(f + 1) if box_x else 0.0); mw[f, 1, 2, 3] = -5.0
        if extra: mw[f, 2, 1, 3] = extra_y; mw[f, 2, 2, 3] = -6.0
    col = np.ones((NF, len(keys), 4))
    pres = np.ones((NF, len(keys)), 'u1')
    if box_pres:
        for f in range(NF): pres[f, 1] = box_pres(f + 1)
    if extra: pres[:, 2] = extra_pres
    channels = ['camera|lens', 'camera|sensor_width', 'camera|shift_x', 'camera|shift_y']
    ch = [[lens, 36.0, 0.0, 0.0]] * NF
    if bevel_chan:
        channels.append('Box|bevel_end')
        ch = [row + [float('nan') if nan_bevel else bevel] for row in ch]
    if look_chan:
        channels.append(look_chan)
        ch = [row + [look_val] for row in ch]
    return keys, types, mw, col, pres, channels, np.array(ch, float)

LOOK_PARAM = [{'owner': 'Mat', 'owner_kind': 'MATERIAL',
               'path': 'nodes["Body"].inputs[0].default_value', 'index': 0}]
GEN_LOOK = 'look|Mat|Body|0|0'
REF_LOOK = 'look|mat|Mat|nodes["Body"].inputs[0].default_value|0'

def run_case(name, decl, gen_kw=None, ref_kw=None, look_params=None):
    tmp = tempfile.mkdtemp(prefix='cmp-harden-')
    try:
        specdir = os.path.join(tmp, 'spec'); os.makedirs(specdir)
        for fn in ('arrows.json', 'boats_map.json', 'sets.json', 'leaders.json'):
            shutil.copy(os.path.join(ROOT, 'unit3-build', 'spec', fn), specdir)
        json.dump(decl, open(os.path.join(specdir, 'intended-differences.json'), 'w'))
        json.dump({'params': look_params or []}, open(os.path.join(specdir, 'look.json'), 'w'))
        dump(tmp, 'gen', *scene(**(gen_kw or {})))
        dump(tmp, 'v6', *scene(**(ref_kw or {})))
        C.SPEC = specdir
        out = os.path.join(tmp, 'proof.json')
        sys.argv = ['compare_gen_u3.py', tmp, '--gen', 'gen', '--ref', 'v6', '--out', out]
        import io, contextlib
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = C.main()
        proof = json.load(open(out))
        kinds = sorted({f[2] for f in proof['fails']})
        print('%-28s rc=%d %s fails=%s declared_unjudged=%s' % (
            name, rc, proof['verdict'], kinds, proof.get('declared_unjudged')))
        return rc, proof
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

EMPTY = {'differences': [], 'built_names': {}, 'replaced_by': {}}
def entry(**kw):
    e = {'id': 'probe-entry', 'objects': ['Box'], 'span': '1-10'}
    e.update(kw); return {'differences': [e], 'built_names': {}, 'replaced_by': {}}

run_case('honest', EMPTY)
run_case('replaced-by-empty', {'differences': [], 'built_names': {},
                               'replaced_by': {'Extra': []}}, ref_kw={'extra': True})
run_case('replaced-by-string', {'differences': [], 'built_names': {},
                                'replaced_by': {'Extra': 'Box'}}, ref_kw={'extra': True})
run_case('lens-change', EMPTY, gen_kw={'lens': 50.0})
run_case('channel-change', EMPTY, gen_kw={'bevel': 0.9})
run_case('channel-nan', EMPTY, gen_kw={'nan_bevel': True})
run_case('channel-one-sided-gen', EMPTY, ref_kw={'bevel_chan': False})
run_case('presence-exempt-plain', entry(), gen_kw={'box_pres': lambda f: 0 if f == 5 else 1})
run_case('presence-difference-decl', entry(presence_difference=True),
         gen_kw={'box_pres': lambda f: 0 if f == 5 else 1})
run_case('presence-judged-drop', entry(presence_judged=True),
         gen_kw={'box_pres': lambda f: 0 if f == 5 else 1})
run_case('judge-time-shift-ok', entry(span='3-10', judge={'kind': 'time-shift', 'shift_frames': 2}),
         gen_kw={'box_x': lambda f: (f - 2) * 0.01 if f >= 3 else f * 0.01}, ref_kw={'box_x': lambda f: f * 0.01})
run_case('judge-time-shift-wrong', entry(span='3-10', judge={'kind': 'time-shift', 'shift_frames': 2}),
         gen_kw={'box_x': lambda f: f * 0.01}, ref_kw={'box_x': lambda f: f * 0.01})
run_case('judge-unknown-kind', entry(judge={'kind': 'face-camera'}))
run_case('judge-no-objects', entry(objects=[], judge={'kind': 'time-shift', 'shift_frames': 1}))
run_case('empty-objects-entry', entry(objects=[]))
run_case('look-change', EMPTY, gen_kw={'look_chan': GEN_LOOK, 'look_val': 0.9},
         ref_kw={'look_chan': REF_LOOK, 'look_val': 0.25}, look_params=LOOK_PARAM)
run_case('look-honest', EMPTY, gen_kw={'look_chan': GEN_LOOK},
         ref_kw={'look_chan': REF_LOOK}, look_params=LOOK_PARAM)
run_case('objects-string', entry(objects='Box'),
         gen_kw={'box_pres': lambda f: 0 if f == 5 else 1})
run_case('span-garbage', entry(span='soon'),
         gen_kw={'box_pres': lambda f: 0 if f == 5 else 1})

run_case('gen-only-undeclared', EMPTY, gen_kw={'extra': True}, ref_kw={'extra': True, 'extra_pres': 0})
run_case('sign-declared-place-ok', {'differences': [{'id': 'workshop-sign-linked', 'objects': ['Extra'],
         'span': '1-10', 'presence_difference': True}], 'built_names': {}, 'replaced_by': {}},
         gen_kw={'extra': True, 'extra_y': 4.0}, ref_kw={'extra': True, 'extra_pres': 0})
run_case('sign-declared-place-bad', {'differences': [{'id': 'workshop-sign-linked', 'objects': ['Extra'],
         'span': '1-10', 'presence_difference': True}], 'built_names': {}, 'replaced_by': {}},
         gen_kw={'extra': True, 'extra_y': 0.0}, ref_kw={'extra': True, 'extra_pres': 0})
