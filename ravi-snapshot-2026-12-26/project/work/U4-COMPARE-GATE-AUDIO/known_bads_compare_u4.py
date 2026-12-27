#!/usr/bin/env python3
"""U4-COMPARE-GATE-AUDIO selftest + known-bads for unit4-build/compare_gen_u4.py.

From PROJ: python3 work/U4-COMPARE-GATE-AUDIO/known_bads_compare_u4.py
Throwaway copies only under work/U4-COMPARE-GATE-AUDIO/kb/; the live v3 dump is read, never written.

gen dumps are frame slices of the accepted v3 dump (exactly what a GEN chunk dump looks like to the
compare: header frames [lo, hi], n_frames, same keys/channels). Spec = a FIXTURE spec dir
(fixture-spec/) with no declared differences and no kit-built arrows, because a v3-vs-v3 compare has
nothing rebuilt: it proves the core judges (presence, matrix, colour, channels, look mapping, camera
lens + px, finite guard, undeclared drop/add by name, declaration-shape refusals) PASS on identical
data and FAIL by name on each plant. The spec-driven geometry branches (boat arrows, heads, leaders,
bead, sign) are proven by the Unit 3 equivalence run (same code, U3 spec, U3 C1 GEN dump: verdict
and every judged count identical to compare_gen_u3.py), see equivalence section.
"""
import json, os, shutil, subprocess, sys
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.join(ROOT, 'unit4-build', 'dump', 'v3')
CMP = os.path.join(ROOT, 'unit4-build', 'compare_gen_u4.py')
KB = os.path.join(HERE, 'kb')
FIX = os.path.join(HERE, 'fixture-spec')
NAN = np.float32('nan')
SUF = (('mw', '.mw.f32', '<f4', 12), ('col', '.col.f32', '<f4', 4), ('pres', '.pres.u8', 'u1', 1))


def fixture_spec(dst, decl=None, drop=None):
    os.makedirs(dst, exist_ok=True)
    files = {
        'intended-differences.json': decl if decl is not None else
            {'built_names': {}, 'replaced_by': {}, 'differences': []},
        'leaders.json': {'items': [], 'more_items': []},
        'arrows.json': {'history_axis': [], 'history_axis_placement': {}, 'map_arrows': {'items': []}},
        'boats_map.json': {'boats': []},
        'sets.json': {'grid': {'instance': {'origin': [0.0, 0.0, 0.0]}}},
        'look.json': {'params': []},
    }
    for fn, v in files.items():
        p = os.path.join(dst, fn)
        if os.path.exists(p):
            os.remove(p)
        if fn != drop:
            json.dump(v, open(p, 'w'))
    return dst


def load_ref():
    h = json.load(open(REF + '.json'))
    NF, NO, NC = h['n_frames'], len(h['keys']), len(h['channels'])
    d = {'mw': np.fromfile(REF + '.mw.f32', '<f4').reshape(NF, NO, 12),
         'col': np.fromfile(REF + '.col.f32', '<f4').reshape(NF, NO, 4),
         'pres': np.fromfile(REF + '.pres.u8', 'u1').reshape(NF, NO),
         'ch': np.fromfile(REF + '.ch.f32', '<f4').reshape(NF, NC)}
    return h, d


def write_gen(dst, h, d, lo, hi, keys=None):
    os.makedirs(dst, exist_ok=True)
    gh = dict(h); gh['frames'] = [lo, hi]; gh['n_frames'] = hi - lo + 1
    if keys is not None:
        gh['keys'] = keys
        gh['types'] = {k: h['types'][o] for k, o in zip(keys, h['keys'])}
    json.dump(gh, open(os.path.join(dst, 'gen.json'), 'w'))
    sl = slice(lo - h['frames'][0], hi - h['frames'][0] + 1)
    for key, suf in (('mw', '.mw.f32'), ('col', '.col.f32'), ('pres', '.pres.u8'), ('ch', '.ch.f32')):
        np.ascontiguousarray(d[key][sl]).tofile(os.path.join(dst, 'gen' + suf))
    # sdna for the reference lives beside the reference prefix; gen needs none
    return gh


def run(dst, tag, spec=FIX, ref=REF):
    out = os.path.join(dst, 'proof-%s.json' % tag)
    r = subprocess.run([sys.executable, CMP, dst, '--gen', 'gen', '--ref', ref, '--out', out,
                        '--spec', spec], capture_output=True, text=True)
    p = json.load(open(out))
    shutil.rmtree(dst, ignore_errors=True)   # keep the work dir small (each gen slice is tens of MB)
    print(tag, 'rc', r.returncode, p['verdict'], 'fails', p['n_fails'],
          (p['fails'][0] if p['fails'] else ''), flush=True)
    return r.returncode, p


def drawn(d):
    m = d['mw'].reshape(d['mw'].shape[0], -1, 3, 4).astype(float)
    sc = np.linalg.norm(m[:, :, :3, :3], axis=2).max(2)
    return (d['pres'] == 1) & (sc > 1e-3)


def expect_fail(rc, p, kind, name=None, frame=None, tag=''):
    assert rc == 1 and p['verdict'] == 'FAIL', (tag, 'expected FAIL', p['fails'][:3])
    hit = [f for f in p['fails'] if f[2] == kind and (name is None or f[1] == name)
           and (frame is None or f[0] == frame)]
    assert hit, (tag, 'expected', kind, name, frame, 'got', p['fails'][:5])
    print('   caught by name:', hit[0], flush=True)


def main():
    shutil.rmtree(KB, ignore_errors=True)
    fixture_spec(FIX)
    h, d = load_ref()
    K = {k: i for i, k in enumerate(h['keys'])}
    C = {c: i for i, c in enumerate(h['channels'])}
    dr = drawn(d)
    results = []

    # honest: C1, C1+C2 slices PASS 0 fails
    for tag, lo, hi in (('honest-c01', 1, 680), ('honest-c01c02', 1, 1298), ('honest-c02', 681, 1298)):
        dst = os.path.join(KB, tag); write_gen(dst, h, d, lo, hi)
        rc, p = run(dst, tag)
        assert rc == 0 and p['verdict'] == 'PASS' and p['n_fails'] == 0, p['fails'][:3]
        assert p['judged']['matrix'] > 0 and p['judged']['finite'] > 0 and p['judged']['camera_px'] > 0
        print('   judged', p['judged'], flush=True)
        results.append((tag, 'PASS'))

    # whole unit v3-vs-v3: FAILs closed exactly on the reference's own unreadable f1865+ data
    dst = os.path.join(KB, 'full-1962'); write_gen(dst, h, d, 1, 1962)
    rc, p = run(dst, 'full-1962')
    kinds = sorted({(f[2], f[1]) for f in p['fails']})
    print('   full-range fail names:', kinds, flush=True)
    unread = set(h['unreadable'])
    owners = {c.rsplit('|', 1)[0] for c in unread}
    assert rc == 1 and all(f[0] >= 1865 for f in p['fails']), p['fails'][:5]
    assert all((k in ('non-finite', 'presence-unreadable') and n in owners) or (k == 'channel' and n in unread)
               for k, n in kinds), kinds
    results.append(('full-1962', 'FAIL closed on unreadable f1865+ only (%d fails)' % p['n_fails']))

    lo, hi = 1, 680
    def first(name, want=True):
        col = dr[lo - 1:hi, K[name]]
        idx = np.nonzero(col == want)[0]
        assert idx.size, name
        return int(idx[0]) + lo
    # pick a drawn rendered object in C1 that is not an EMPTY
    rendered = [k for k in h['keys'] if h['types'][k] in ('MESH', 'FONT', 'CURVE') and dr[lo - 1:hi, K[k]].sum() > 50]
    tgt = rendered[len(rendered) // 2]
    f = first(tgt) + 10
    print('plant target', repr(tgt), 'frame', f, flush=True)

    def plant(tag, fn, kind, name, frame, spec=FIX, ref=REF):
        dst = os.path.join(KB, tag)
        dd = {k: v.copy() for k, v in d.items()}
        ref_out = fn(dd)
        if ref_out == 'ref':   # plant on a reference COPY
            rdir = os.path.join(dst, 'ref'); os.makedirs(rdir, exist_ok=True)
            for suf in ('.json',):
                shutil.copyfile(REF + suf, os.path.join(rdir, 'v3' + suf))
            shutil.copyfile(os.path.join(os.path.dirname(REF), 'sdna-v3.json'), os.path.join(rdir, 'sdna-v3.json'))
            for key, suf in (('mw', '.mw.f32'), ('col', '.col.f32'), ('pres', '.pres.u8'), ('ch', '.ch.f32')):
                dd[key].tofile(os.path.join(rdir, 'v3' + suf))
            write_gen(dst, h, d, lo, hi)
            ref = os.path.join(rdir, 'v3')
        else:
            write_gen(dst, h, dd, lo, hi, keys=ref_out if isinstance(ref_out, list) else None)
        rc, p = run(dst, tag, spec=spec, ref=ref)
        expect_fail(rc, p, kind, name, frame, tag)
        results.append((tag, 'FAIL by name: %s %s' % (kind, name)))

    def nan_mw(dd): dd['mw'][f - 1, K[tgt], 7] = NAN
    def nan_col(dd): dd['col'][f - 1, K[tgt], 0] = NAN
    def inf_mw(dd): dd['mw'][f - 1, K[tgt], 3] = np.float32('inf')
    def shift(dd): dd['mw'][f - 1, K[tgt], 3] += np.float32(1e-3)
    def shift_tol(dd): dd['mw'][f - 1, K[tgt], 3] += np.float32(5e-5)
    def colour(dd): dd['col'][f - 1, K[tgt], 1] += np.float32(0.01)
    def drop_frame(dd): dd['pres'][f - 1, K[tgt]] = 0
    def scale_hide(dd): dd['mw'][f - 1, K[tgt], :] = 0; dd['mw'][f - 1, K[tgt], [0, 5, 10]] = 1e-5
    def rename(dd):
        ks = list(h['keys']); ks[K[tgt]] = tgt + ' EXTRA'; return ks
    plant('nan-matrix', nan_mw, 'non-finite', tgt, f)
    plant('nan-colour', nan_col, 'non-finite', tgt, f)
    plant('inf-matrix', inf_mw, 'non-finite', tgt, f)
    plant('matrix-1e-3', shift, 'matrix', tgt, f)
    plant('matrix-5e-5-over-tol', shift_tol, 'matrix', tgt, f)
    plant('colour-0.01', colour, 'colour', tgt, f)
    plant('dropped-frame', drop_frame, 'presence', tgt, f)
    plant('scale-hidden-frame', scale_hide, 'presence', tgt, f)
    def pres255(dd): dd['pres'][f - 1, K[tgt]] = 255
    plant('presence-255-unreadable', pres255, 'presence-unreadable', tgt, f)
    plant('undeclared-drop', rename, 'missing-in-gen', tgt, None)
    plant('undeclared-add', rename, 'undeclared-in-gen', tgt + ' EXTRA', None)
    # channels / camera
    shared = [c for c in h['channels'] if not c.startswith('look|') and not c.startswith('camera|')
              and np.isfinite(d['ch'][lo - 1:hi, C[c]]).all()]
    ch = shared[0]
    def chan(dd): dd['ch'][f - 1, C[ch]] += np.float32(0.5)
    def chan_nan(dd): dd['ch'][f - 1, C[ch]] = NAN
    def lens(dd): dd['ch'][f - 1, C['camera|lens']] += np.float32(1.0)
    cam = h['camera_key_exact']
    def cam_move(dd): dd['mw'][f - 1, K[cam], 3] += np.float32(0.05)
    plant('channel-changed', chan, 'channel', ch, f)
    plant('channel-nan', chan_nan, 'channel', ch, f)
    plant('camera-lens', lens, 'camera-lens', 'camera|lens', f)
    plant('camera-moved', cam_move, 'camera-px', None, None)
    # reference side NaN (a copy of the reference)
    def ref_nan(dd): dd['col'][f - 1, K[tgt], 0] = NAN; return 'ref'
    plant('ref-nan-colour', ref_nan, 'non-finite', tgt, f)
    # declaration shapes
    for tag, decl, kind, name in (
            ('decl-replaced-empty', {'built_names': {}, 'replaced_by': {tgt: []}, 'differences': []},
             'replaced-by-empty', tgt),
            ('decl-objects-string', {'built_names': {}, 'replaced_by': {}, 'differences': [
                {'id': 'x', 'objects': tgt, 'span': '1-680', 'presence_difference': True}]},
             'declaration-shape', 'x'),
            ('decl-unknown-judge', {'built_names': {}, 'replaced_by': {}, 'differences': [
                {'id': 'y', 'objects': [tgt], 'span': '1-680', 'judge': {'kind': 'scale-warp'}}]},
             'declaration-shape', 'y'),
            ('decl-missing-differences', {'built_names': {}, 'replaced_by': {}},
             'declaration-shape', 'differences')):
        sp = fixture_spec(os.path.join(KB, tag, 'spec'), decl=decl)
        dst = os.path.join(KB, tag); write_gen(dst, h, d, lo, hi)
        rc, p = run(dst, tag, spec=sp)
        expect_fail(rc, p, kind, name, None, tag)
        results.append((tag, 'FAIL by name: %s %s' % (kind, name)))
    # a presence-only entry without presence_difference must not exempt a dropped frame
    sp = fixture_spec(os.path.join(KB, 'decl-silent-exempt', 'spec'), decl={
        'built_names': {}, 'replaced_by': {}, 'differences': [{'id': 'z', 'objects': [tgt], 'span': '1-680'}]})
    dst = os.path.join(KB, 'decl-silent-exempt'); dd = {k: v.copy() for k, v in d.items()}; drop_frame(dd)
    write_gen(dst, h, dd, lo, hi)
    rc, p = run(dst, 'decl-silent-exempt', spec=sp)
    expect_fail(rc, p, 'presence', tgt, f, 'decl-silent-exempt'); results.append(('decl-silent-exempt', 'FAIL by name: presence'))
    # missing spec file / missing sdna refuse by name
    for drop in ('leaders.json', 'arrows.json', 'intended-differences.json'):
        sp = fixture_spec(os.path.join(KB, 'missing-' + drop, 'spec'), drop=drop)
        dst = os.path.join(KB, 'missing-' + drop); write_gen(dst, h, d, lo, hi)
        rc, p = run(dst, 'missing-' + drop, spec=sp)
        expect_fail(rc, p, 'input-malformed', 'input', None, drop)
        assert drop in p['fails'][0][3], p['fails'][0]
        results.append(('missing-' + drop, 'FAIL by name: input-malformed ' + drop))
    # boat map: a spec boat with no derivable arrowhead mapping refuses by name
    sp = fixture_spec(os.path.join(KB, 'boat-nomap', 'spec'))
    json.dump({'history_axis': [], 'history_axis_placement': {}, 'map_arrows': {'items': [{'id': 'nosuchboat'}]}},
              open(os.path.join(sp, 'arrows.json'), 'w'))
    dst = os.path.join(KB, 'boat-nomap'); write_gen(dst, h, d, lo, hi)
    rc, p = run(dst, 'boat-nomap', spec=sp)
    expect_fail(rc, p, 'boat-no-built-name', 'nosuchboat', None, 'boat-nomap')
    results.append(('boat-nomap', 'FAIL by name: boat-no-built-name nosuchboat'))
    print('SUMMARY', len(results), 'probes all as expected')
    for r in results:
        print(' ', r[0], '->', r[1])
    shutil.rmtree(KB, ignore_errors=True)


if __name__ == '__main__':
    main()
