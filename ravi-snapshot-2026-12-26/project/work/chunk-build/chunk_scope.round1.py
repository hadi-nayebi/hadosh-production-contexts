"""kit/chunk_scope.py: chunk-scoped builds (KIT-CHUNK-SCOPED-BUILD, Hadi Dec 25 2026 21:03).

Hadi: render a unit in pieces so something is always rendering; if the first seconds are ready they are built and
drafted even when a later part still has a problem. Until now kit/build_unit.py was all-or-nothing over the whole
unit: one unfilled row for frame 1376+ (boats_map story angles, overlap episodes) refused the build of frames 1-842.

Method (shot/sequence scoping as in a studio shot builder: a build is scoped to a frame range and only the assets
that appear in that range must be complete; the scope is written down, never implied):
  * scope_spec(SPEC_DIR, a, b, spans) writes a SCOPED COPY of the spec next to it
    (<unit>-build/spec-chunk-AAAA-BBBB/, same parent, so <unit>-build/spec-hub-fill.json is still found) and a
    SCOPE.json report. The source spec/ is never edited.
  * Rows owned by objects that are NEVER DRAWN inside [a, b] are skipped and listed in SCOPE.json with their owners'
    drawn spans. "Drawn" comes from the unit's evaluated reference dump (depsgraph presence AND world scale > 1e-3,
    drawn_spans()), never from the spec's own declarations.
  * Row classes with owners (the only rows that can be legitimately unfinished for a later chunk):
      arrows.map_arrows.items[i]   owners 'Vector|Length|Head|Shaft | <id>' (v6 rig objects the GEN arrow replaces)
      boats_map.boats              kept rows = kept map arrows; all skipped -> [] (story rows of later chunks)
      arrows.overlap_episodes      skipped when no kept map arrow carries overlap timing 'episode'
      leaders.items / more_items   owner = the leader object id
      camera.rig.reframe_for_map_true_xy   skipped when no map arrow is kept (it frames the true-XY map)
    Every other layer is kept WHOLE: its data is complete, building an out-of-range object is harmless, and per-frame
    presence (CONSTANT hide_render runs) stays exactly the full-unit build's. So frames inside [a, b] of a chunk build
    are the full build's frames for every object that is kept.
  * After scoping, ANY 'TODO' string left in a builder-read spec file refuses by name (an in-range TODO never
    builds). Keys starting with '_' are notes. POST_BUILD rows are proof outputs the roundtrip writes after the build
    (no kit code reads them; asserted by tests/grep in test_chunk_scope.py) and are listed, not refused.
  * An owner name missing from the spans refuses (unknown is never treated as off-screen). A skipped row whose owner
    IS drawn in range refuses (independent re-check of every skip).
"""
import hashlib
import json
import os
import shutil

TODO = 'TODO'
DRAWN_SCALE = 1e-3
NOT_SPEC = {'catalogue-allow.json', 'CONSUMED-PINS.json'}       # review/catalogue files, never read by the builder
POST_BUILD = {('camera', 'proof.worst_px'): 'roundtrip writes it after the build (worst projected camera error)',
              ('u3-hide-render', 'intended_diff_frames'): 'roundtrip writes it after the build (compare output)'}
MAP_OWNERS = ('Vector | %s', 'Length | %s', 'Head | %s', 'Shaft | %s')


class ScopeError(Exception):
    pass


def parse_range(s):
    try:
        a, b = [int(x) for x in str(s).split('-')]
    except ValueError:
        raise ScopeError('range %r: expected A-B (frames, inclusive)' % (s,))
    if a < 1 or b < a:
        raise ScopeError('range %r: need 1 <= A <= B' % (s,))
    return a, b


def drawn_spans(dump_dir, label='v6'):
    """{object: [[f0, f1], ...]} drawn runs (1-based, inclusive) from an evaluated dump (<label>.json + .pres.u8 +
    .mw.f32): present in the depsgraph AND largest world column length > DRAWN_SCALE (hidden-by-scale props are not
    drawn). Refuses a dump that is not a depsgraph dump or has unevaluated/unreadable entries."""
    import numpy as np
    m = json.load(open(os.path.join(dump_dir, label + '.json')))
    if m.get('eval_mode') != 'depsgraph' or m.get('not_evaluated') or m.get('unreadable'):
        raise ScopeError('%s: not a clean depsgraph dump (eval_mode=%r not_evaluated=%r unreadable=%r)'
                         % (label, m.get('eval_mode'), m.get('not_evaluated'), m.get('unreadable')))
    keys, n = m['keys'], m['n_frames']
    K = len(keys)
    shp = m['shapes']
    if shp['pres.u8'] != [n, K] or shp['mw.f32'][:2] != [n, K] or shp['mw.f32'][2] != 12:
        raise ScopeError('%s: unexpected dump shapes %r' % (label, shp))
    pres = np.fromfile(os.path.join(dump_dir, label + '.pres.u8'), dtype=np.uint8).reshape(n, K)
    mw = np.fromfile(os.path.join(dump_dir, label + '.mw.f32'), dtype=np.float32).reshape(n, K, 3, 4)
    scale = np.linalg.norm(mw[:, :, :3, :3], axis=2).max(axis=2)
    drawn = (pres > 0) & (scale > DRAWN_SCALE)
    out = {}
    for j, k in enumerate(keys):
        f = np.nonzero(drawn[:, j])[0]
        runs = []
        if len(f):
            s = p = int(f[0])
            for x in f[1:]:
                x = int(x)
                if x != p + 1:
                    runs.append([s + 1, p + 1]); s = x
                p = x
            runs.append([s + 1, p + 1])
        out[k] = runs
    return dict(source=m.get('source'), sha256=m.get('sha256_before'), n_frames=n, rule=
                'present & max world column length > %g' % DRAWN_SCALE, spans=out)


def _drawn_in(spans, owner, a, b):
    if owner not in spans:
        raise ScopeError('owner %r not in the drawn-spans dump: unknown is never treated as off-screen' % owner)
    return any(r0 <= b and r1 >= a for r0, r1 in spans[owner])


def _todos(x, path=''):
    if isinstance(x, dict):
        for k, v in x.items():
            if str(k).startswith('_'):
                continue
            yield from _todos(v, (path + '.' if path else '') + str(k))
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from _todos(v, '%s[%d]' % (path, i))
    elif isinstance(x, str) and TODO in x:
        yield path, x


def _sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def plan_scope(spec, a, b, spans):
    """Pure: spec = {name: dict} of builder-read files. Returns (scoped spec dict, report). Raises ScopeError."""
    import copy
    sp = copy.deepcopy(spec)
    skipped, kept = [], []

    def owners_drawn(owners):
        return {o: spans[o] for o in owners if _drawn_in(spans, o, a, b)}

    # map arrows
    kept_map = []
    arrows = sp.get('arrows')
    if arrows is not None:
        ma = arrows.get('map_arrows')
        items = ma.get('items') if isinstance(ma, dict) else None
        if isinstance(items, list):
            keep = []
            for it in items:
                aid = it.get('id')
                own = [t % aid for t in MAP_OWNERS]
                if owners_drawn(own):
                    keep.append(it); kept_map.append(aid)
                else:
                    skipped.append(dict(row='arrows.map_arrows.items[%s]' % aid, owners={o: spans[o] for o in own},
                                        why='no owner drawn in %d-%d' % (a, b)))
            ma['items'] = keep
        eps = arrows.get('overlap_episodes')
        episodic = [it.get('id') for it in (ma.get('items') if isinstance(ma, dict) else []) or []
                    if isinstance(it.get('overlap'), dict) and it['overlap'].get('timing') == 'episode']
        if eps is not None and not episodic and (isinstance(eps, str) or eps):
            skipped.append(dict(row='arrows.overlap_episodes', owners={}, why='no kept map arrow has episode timing',
                                was=eps if isinstance(eps, str) else len(eps)))
            arrows['overlap_episodes'] = []
    bm = sp.get('boats_map')
    if bm is not None and 'boats' in bm:
        boats = bm['boats']
        if not kept_map:
            if boats not in ([], None):
                skipped.append(dict(row='boats_map.boats', owners={}, why='all map arrows out of range',
                                    was=boats if isinstance(boats, str) else len(boats)))
            bm['boats'] = []
        elif isinstance(boats, list):
            drop = [r.get('boat') for r in boats if r.get('boat') not in kept_map]
            bm['boats'] = [r for r in boats if r.get('boat') in kept_map]
            for bt in drop:
                skipped.append(dict(row='boats_map.boats[%s]' % bt, owners={}, why='its map arrow is out of range'))
        # a TODO string with kept map arrows stays and refuses below (in-range TODO)
    cam = sp.get('camera')
    if cam is not None and not kept_map and isinstance(cam.get('rig'), dict) \
            and 'reframe_for_map_true_xy' in cam['rig']:
        skipped.append(dict(row='camera.rig.reframe_for_map_true_xy', owners={}, why='no map arrow in range',
                            was=cam['rig'].pop('reframe_for_map_true_xy')))
    led = sp.get('leaders')
    if led is not None:
        for lst in ('items', 'more_items'):
            if isinstance(led.get(lst), list):
                keep = []
                for it in led[lst]:
                    if owners_drawn([it['id']]):
                        keep.append(it)
                    else:
                        skipped.append(dict(row='leaders.%s[%s]' % (lst, it['id']), owners={it['id']: spans[it['id']]},
                                            why='not drawn in %d-%d' % (a, b)))
                led[lst] = keep
    # independent re-check of every skip: no skipped owner may be drawn in range
    for s in skipped:
        for o, runs in s['owners'].items():
            if any(r0 <= b and r1 >= a for r0, r1 in runs):
                raise ScopeError('skipped row %s but owner %r is drawn in %d-%d' % (s['row'], o, a, b))
    post, todo = [], []
    for name in sorted(sp):
        for path, v in _todos(sp[name]):
            if (name, path) in POST_BUILD:
                post.append(dict(row='%s.%s' % (name, path), why=POST_BUILD[(name, path)]))
            else:
                todo.append('%s.%s = %s' % (name, path, v[:70]))
    if todo:
        raise ScopeError('in-range TODO (range %d-%d) refuses the build: %s' % (a, b, '; '.join(todo)))
    rep = dict(range=[a, b], kept_map_arrows=kept_map, skipped=skipped, post_build_rows=post,
               kept_whole='every other layer (complete data; full-unit presence kept)')
    return sp, rep


def scope_spec(spec_dir, a, b, dump_dir, label='v6', out_dir=None):
    """Write the scoped spec copy + SCOPE.json; return the scoped dir. Source spec/ is never written."""
    spec_dir = os.path.abspath(spec_dir)
    out_dir = out_dir or os.path.join(os.path.dirname(spec_dir), 'spec-chunk-%04d-%04d' % (a, b))
    if os.path.abspath(out_dir) == spec_dir:
        raise ScopeError('refusing to write the scoped spec over the source spec')
    ds = drawn_spans(dump_dir, label)
    if b > ds['n_frames']:
        raise ScopeError('range end %d past the dump (%d frames)' % (b, ds['n_frames']))
    files = sorted(f for f in os.listdir(spec_dir) if f.endswith('.json') and f not in NOT_SPEC)
    spec = {f[:-5]: json.load(open(os.path.join(spec_dir, f))) for f in files}
    sp, rep = plan_scope(spec, a, b, ds['spans'])
    if os.path.exists(out_dir):
        shutil.rmtree(out_dir)
    shutil.copytree(spec_dir, out_dir, ignore=shutil.ignore_patterns('__pycache__'))
    for n, v in sp.items():
        if v != spec[n]:
            json.dump(v, open(os.path.join(out_dir, n + '.json'), 'w'), indent=1)
    rep.update(spec_dir=spec_dir, inputs={f: _sha(os.path.join(spec_dir, f)) for f in files},
               dump=dict(dir=os.path.abspath(dump_dir), label=label, source=ds['source'], sha256=ds['sha256'],
                         rule=ds['rule'], pres_sha256=_sha(os.path.join(dump_dir, label + '.pres.u8'))))
    json.dump(rep, open(os.path.join(out_dir, 'SCOPE.json'), 'w'), indent=1)
    return out_dir, rep


def default_dump(spec_dir):
    return os.path.join(os.path.dirname(os.path.abspath(spec_dir)), 'dump')
