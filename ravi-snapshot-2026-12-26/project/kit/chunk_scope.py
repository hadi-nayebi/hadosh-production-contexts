"""kit/chunk_scope.py: chunk-scoped builds (KIT-CHUNK-SCOPED-BUILD, Hadi Dec 25 2026 21:03; round 2
KIT-CHUNK-SCOPED-BUILD-2 after REV-KIT-CHUNK-SCOPED-BUILD: scope BY OWNER, not by a list of row classes).

Hadi: render a unit in pieces so something is always rendering; if the first seconds are ready they are built and
drafted even when a later part still has a problem. A build is scoped to a frame range and only what appears in that
range must be complete; the scope is written down (SCOPE.json), never implied. The source spec/ is never written.

Method
  1. "Drawn" comes from the unit's evaluated REFERENCE dump (depsgraph presence AND largest world column > 1e-3,
     non-finite matrices refused; objects the dump lists as not_evaluated are UNKNOWN and dropped from the spans, so
     any decision about one refuses), never from the spec's own declarations. The dump label is derived from the unit
     (INDEX.reference.sha256, else the depsgraph dump INDEX.inputs names), never hard-coded.
  2. Decisions (the only rows that may legitimately be unfinished for a later chunk):
       arrows.map_arrows.items[i]   skipped when none of its v6 rig objects is drawn in range
       leaders.items / more_items   skipped when the leader object is not drawn in range
       boats_map.boats, arrows.overlap_episodes, camera.rig.reframe_for_map_true_xy follow the kept map arrows
  3. UNBUILT closure: every object the chunk will not build because of (2) = the kit's own names for the skipped rigs
     (arrow_layer.arrow_names incl. 'Arrowhead | <id>', leader_rig.leader_object_names incl. Tether.A/B) + the v6 rig
     names they replace + every descendant of those through layout.json parents.
  4. Owner scoping over EVERY builder-read file: any dict key naming an unbuilt object, any list string naming one,
     and any list record whose owner/control/obj/object/id names one is dropped and declared (file, path, object).
     A list record left with an empty member list because all its members were unbuilt is dropped and declared.
  5. Mechanical proof, run on every scope: walk every scoped file; any string still naming an unbuilt object refuses
     by path (e.g. a kept leader anchored to a skipped arrow's head). The closure-to-spec intersection is empty or
     the build does not start.
  6. Any 'TODO' string left in a builder-read file refuses by name (keys starting '_' are notes). POST_BUILD rows are
     proof outputs the roundtrip writes after the build (read by no kit module; tested) and are listed, not refused.
  7. An owner missing from the dump refuses (unknown is never off-screen); a skipped object the dump says IS drawn
     in range refuses (independent re-check). Objects the kit creates under new names (Arrowhead | <id>, Tether.*)
     are not in the reference dump; their rig's decision covers them.
A kept row naming an object that is neither in a linked library nor built by the chunk refuses by name in the
builder's own lookup (kit/build_unit.py in Blender, kit/dryrun_build.py in plain Python against the libraries'
census): the census-backed builder is the single source of what exists; this module does not keep a second list.
"""
import copy
import glob
import hashlib
import json
import math
import os
import re
import shutil

TODO = 'TODO'
DRAWN_SCALE = 1e-3
NOT_SPEC = {'catalogue-allow.json', 'CONSUMED-PINS.json',
            'DECISIONS-APPLIED.json'}       # review/catalogue/decision-record files, never read by the builder (U4-SPEC-MERGE)
POST_BUILD = {('camera', 'proof.worst_px'): 'roundtrip writes it after the build (worst projected camera error)',
              ('u3-hide-render', 'intended_diff_frames'): 'roundtrip writes it after the build (compare output)',
              # U4-SPEC-MERGE (Dec 26 2026): same rows for every unit's hide file, and the photo re-exposure inputs,
              # which kit/build_unit.py never reads: kit/photo_apply.py applies them AFTER the build of the chunk
              # holding the photo moment (Unit 3 U3-PHOTO-APPLY pattern; Unit 4 B040 is in C2)
              ('photo', 'capture_frame'): 'kit/photo_apply.py reads it after the photo chunk is built (C2 photo job)',
              ('photo', 'capture_source'): 'kit/photo_apply.py provenance text, after the photo chunk is built'}
for _u in range(1, 15):
    POST_BUILD[('u%d-hide-render' % _u, 'intended_diff_frames')] = 'roundtrip writes it after the build (compare output)'
del _u
MAP_OWNERS = ('Vector | %s', 'Length | %s', 'Head | %s', 'Shaft | %s')      # v6 rig objects a GEN map arrow replaces
OWNER_FIELDS = ('owner', 'control', 'obj', 'object', 'id')                   # a list record owned by one object
MEMBER_FIELDS = ('members', 'member_names', 'objects', 'animated')           # a list record's member lists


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


def dump_label(spec_dir, dump_dir):
    """The reference dump of THIS unit (never hard-coded): the depsgraph dump whose sha256_before equals
    INDEX.reference.sha256; else the one depsgraph dump INDEX.inputs names. Exactly one, or ScopeError by name."""
    idx_p = os.path.join(spec_dir, 'INDEX.json')
    idx = json.load(open(idx_p)) if os.path.exists(idx_p) else {}
    cands = {}
    for p in sorted(glob.glob(os.path.join(dump_dir, '*.json'))):
        try:
            m = json.load(open(p))
        except Exception:
            continue
        if isinstance(m, dict) and m.get('eval_mode') == 'depsgraph' and 'keys' in m:
            cands[os.path.basename(p)[:-5]] = m
    if not cands:
        raise ScopeError('no depsgraph reference dump in %s' % dump_dir)
    ref = (idx.get('reference') or {}).get('sha256') if isinstance(idx.get('reference'), dict) else None
    if ref:
        hit = [k for k, m in cands.items() if m.get('sha256_before') == ref]
        why = 'sha256_before == INDEX.reference.sha256 %s' % ref[:16]
    else:
        names = {os.path.basename(p) for p in (idx.get('inputs') or {})}
        hit = [k for k in cands if k + '.json' in names]
        why = 'named in INDEX.inputs'
    if len(hit) != 1:
        raise ScopeError('reference dump for %s: %d candidates by %s (%s); need exactly one'
                         % (spec_dir, len(hit), why, sorted(hit) or sorted(cands)))
    return hit[0]


UNREADABLE_RE = re.compile(r'^KeyError@f(\d+): ')


def unreadable_first_frame(m, label):
    """First frame of the dump header's 'unreadable' reads (dumper text 'KeyError@f<N>: ...'), None when clean.
    Any entry not in that exact form refuses by name: an unparseable reason is never assumed out of range."""
    first = None
    for k, v in sorted((m.get('unreadable') or {}).items()):
        mm = UNREADABLE_RE.match(v) if isinstance(v, str) else None
        if not mm:
            raise ScopeError('%s: unreadable entry %r = %r has no frame (need KeyError@f<N>): range unknown' % (label, k, v))
        first = int(mm.group(1)) if first is None else min(first, int(mm.group(1)))
    return first


def drawn_spans(dump_dir, label, upto=None):
    """{object: [[f0, f1], ...]} drawn runs (1-based, inclusive) from an evaluated dump (<label>.json + .pres.u8 +
    .mw.f32): present in the depsgraph AND largest world column length > DRAWN_SCALE. Refuses a dump that is not a
    clean depsgraph dump, has unexpected shapes, or carries any non-finite matrix value (never read as 'not drawn').
    upto (U4-SPEC-MERGE, Dec 26 2026): the last frame the caller decides on (scope range end). Unreadable reads
    whose first frame is AFTER upto (Unit 4 v3: 10 channels from f1865, C3 only) do not refuse a range that ends
    before them; any unreadable frame <= upto, an unparseable entry, or a presence value other than 0/1 at a frame
    <= upto still refuses by name. upto=None keeps the old rule (any unreadable refuses)."""
    import numpy as np
    m = json.load(open(os.path.join(dump_dir, label + '.json')))
    uf = unreadable_first_frame(m, label) if m.get('unreadable') else None
    if m.get('eval_mode') != 'depsgraph' or (uf is not None and (upto is None or uf <= upto)):
        raise ScopeError('%s: not a clean depsgraph dump (eval_mode=%r unreadable=%r)'
                         % (label, m.get('eval_mode'), m.get('unreadable')))
    keys, n = m['keys'], m['n_frames']
    K = len(keys)
    shp = m['shapes']
    if shp['pres.u8'] != [n, K] or shp['mw.f32'][:2] != [n, K] or shp['mw.f32'][2] != 12:
        raise ScopeError('%s: unexpected dump shapes %r' % (label, shp))
    pres = np.fromfile(os.path.join(dump_dir, label + '.pres.u8'), dtype=np.uint8).reshape(n, K)
    if uf is not None:
        f0 = int((m.get('frames') or [1])[0])
        lim = min(n, upto - f0 + 1)
        badp = np.argwhere(pres[:lim] > 1)
        if len(badp):
            fi, j = [int(x) for x in badp[0]]
            raise ScopeError('%s: presence %d (unreadable) for %r at frame %d <= range end %d'
                             % (label, int(pres[fi, j]), keys[j], fi + f0, upto))
    mw = np.fromfile(os.path.join(dump_dir, label + '.mw.f32'), dtype=np.float32).reshape(n, K, 3, 4)
    out = spans_from_arrays(keys, pres, mw, label, m, late_unknown_from=(None if uf is None else max(uf, upto + 1)))
    ne = set(m.get('not_evaluated') or ())
    for k in ne:                # not evaluated = UNKNOWN, never 'not drawn': any decision on it refuses (_drawn_in)
        out['spans'].pop(k, None)
    out['not_evaluated'] = sorted(ne)
    return out


def spans_from_arrays(keys, pres, mw, label='dump', meta=None, late_unknown_from=None):
    """late_unknown_from (U4-SPEC-MERGE): frame from which the header's unreadable reads start AND that lies after
    the caller's range end (drawn_spans upto). Non-finite cells at frames >= it are UNKNOWN late data: not drawn there,
    recorded in 'late_unknown'; they can only touch spans after the range, never a decision inside it. Any non-finite
    cell before it still refuses by name."""
    import numpy as np
    bad = ~np.isfinite(mw).all(axis=(2, 3))
    late = {}
    if late_unknown_from is not None and bad.any():
        f0 = int(((meta or {}).get('frames') or [1])[0])
        cut = max(0, late_unknown_from - f0)
        lb = bad.copy(); lb[:cut] = False
        for j in np.nonzero(lb.any(axis=0))[0]:
            late[keys[int(j)]] = int(np.nonzero(lb[:, j])[0][0]) + f0
        mw = np.where(lb[:, :, None, None], 0.0, mw).astype(np.float32)
        bad[cut:] = False
    if bad.any():
        f, j = [int(x) for x in np.argwhere(bad)[0]]
        raise ScopeError('%s: non-finite world matrix for %r at frame %d (%d entries): never read as not drawn'
                         % (label, keys[j], f + 1, int(bad.sum())))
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
    meta = meta or {}
    return dict(source=meta.get('source'), sha256=meta.get('sha256_before'), n_frames=int(pres.shape[0]),
                rule='present & finite & max world column length > %g' % DRAWN_SCALE, spans=out,
                late_unknown=late)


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


def _kit_names():
    import arrow_layer
    import leader_rig
    return (lambda aid: set(arrow_layer.arrow_names(aid, 'map').values())), \
        (lambda lid: set(leader_rig.leader_object_names(lid).values()))


def unbuilt_closure(skipped_arrows, skipped_leaders, layout_objects):
    """{object: reason} every object the chunk does not build: kit names of each skipped rig, the v6 rig names they
    replace, and every descendant of any of them through layout parents (transitively)."""
    arrow_names, leader_names = _kit_names()
    out = {}
    for aid in skipped_arrows:
        for n in sorted(arrow_names(aid) | {t % aid for t in MAP_OWNERS}):
            out[n] = 'map arrow %s skipped' % aid
    for lid in skipped_leaders:
        for n in sorted(leader_names(lid)):
            out[n] = 'leader %s skipped' % lid
    children = {}
    for name, o in (layout_objects or {}).items():
        par = o.get('parent') if isinstance(o, dict) else None
        if isinstance(par, str):
            children.setdefault(par, []).append(name)
    todo = list(out)
    while todo:
        p = todo.pop()
        for c in children.get(p, ()):
            if c not in out:
                out[c] = 'descendant of %s (%s)' % (p, out[p])
                todo.append(c)
    return out


def _mat_names(m):
    """Material names an arrow/leader entry declares (arrow {shaft: name|[bands], head: name}; leader: name)."""
    if isinstance(m, str):
        return {m}
    out = set()
    if isinstance(m, dict):
        for v in m.values():
            out |= _mat_names(v)
    elif isinstance(m, list):
        for v in m:
            out |= _mat_names(v)
    return out


def unbuilt_materials(skipped_entries, kept_entries, layout_objects, U):
    """{material: reason} materials ONLY the unbuilt rigs use: declared by a skipped arrow/leader entry and used by no
    kept arrow/leader entry and by no layout object the chunk still has (layout.objects[*].materials). Their look/anim
    MATERIAL rows have no user in the chunk (the arrow layer links an arrow material only for an arrow it builds)."""
    used = set()
    for e in kept_entries:
        used |= _mat_names(e.get('material'))
    for n, o in (layout_objects or {}).items():
        if n not in U and isinstance(o, dict):
            used |= _mat_names(o.get('materials'))
    out = {}
    for e in skipped_entries:
        for m in sorted(_mat_names(e.get('material')) - used):
            out.setdefault(m, 'material only of unbuilt %s' % e.get('id'))
    return out

def unused_materials(spec, kept_entries, layout_objects, U):
    """{material: reason} MATERIAL owners in anim/look with no user the chunk builds: no kept layout object
    declares it in materials, no kept arrow/leader entry declares it (U4-SPEC-MERGE Dec 26 2026: 'Map | houseboat |
    line | glow C6' is a C6-era name keyed in anim/look, used by nothing drawn in 1-680; the dryrun refused it as a
    material owner with no declared source library). Their rows change nothing on screen; dropping them from the
    scoped spec is the chunk rule, never deleting them from the unit spec."""
    used = set()
    for e in kept_entries:
        used |= _mat_names(e.get('material'))
    for n, o in (layout_objects or {}).items():
        # any layout user, built in this chunk or not: a linked library object brings its material with the
        # collection, so its look rows still bind (cs-own-look-material). Only a material NO object uses drops.
        if isinstance(o, dict):
            used |= _mat_names(o.get('materials'))
    owners = set()
    anim = spec.get('anim') or {}
    for c in (anim.get('channels') or []) + (anim.get('static') or []):
        if isinstance(c, dict) and c.get('owner_kind') == 'MATERIAL' and isinstance(c.get('owner'), str):
            owners.add(c['owner'])
    for p in (spec.get('look') or {}).get('params') or []:
        if isinstance(p, dict) and isinstance(p.get('owner'), str):
            owners.add(p['owner'])
    return {m: 'material owner with no user in the chunk (no layout/arrow/leader user)' for m in sorted(owners - used)}


def _owner_of(rec, U, M):
    """(field, name) pairs of a list record's owner that the chunk does not build: an OBJECT (or kind-less) owner in
    U, a MATERIAL owner in M. Other owner kinds (DATA, WORLD, ...) are never matched by name."""
    if not isinstance(rec, dict):
        return []
    kind = rec.get('owner_kind')
    pool = U if kind in (None, 'OBJECT') else M if kind == 'MATERIAL' else {}
    out = []
    for f in OWNER_FIELDS:
        v = rec.get(f)
        if isinstance(v, str) and v in pool:
            out.append((f, v))
    return out


def _drop_owned(x, U, path, dropped, M=None):
    """Recursively drop every key / list string naming an object in U or a material in M, and every list record
    owned by one (_owner_of). Returns the new value."""
    M = M or {}
    D = U if not M else dict(M, **U)
    if isinstance(x, dict):
        out = {}
        for k, v in x.items():
            p = (path + '.' if path else '') + str(k)
            if str(k).startswith('_'):
                out[k] = v
            elif k in D:
                dropped.append(dict(path=p, object=k, why=D[k]))
            else:
                out[k] = _drop_owned(v, U, p, dropped, M)
        return out
    if isinstance(x, list):
        out = []
        for i, v in enumerate(x):
            p = '%s[%d]' % (path, i)
            if isinstance(v, str) and v in D:
                dropped.append(dict(path=p, object=v, why=D[v])); continue
            hit = _owner_of(v, U, M)
            if hit:
                f, o = hit[0]
                dropped.append(dict(path=p, object=o, why='record %s=%r: %s' % (f, o, D[o]))); continue
            nv = _drop_owned(v, U, p, dropped, M)
            if isinstance(v, dict) and any(isinstance(v.get(m), list) and v[m] and isinstance(nv.get(m), list)
                                           and not nv[m] for m in MEMBER_FIELDS):
                emptied = [m for m in MEMBER_FIELDS if isinstance(v.get(m), list) and v[m] and not nv.get(m)]
                dropped.append(dict(path=p, object=None, why='every member of %s unbuilt' % emptied)); continue
            out.append(nv)
        return out
    return x


def _naming(x, U, path=''):
    """Every (path, object) where a string still names an object in U (proof walk; '_' keys are notes)."""
    if isinstance(x, dict):
        for k, v in x.items():
            if str(k).startswith('_'):
                continue
            p = (path + '.' if path else '') + str(k)
            if k in U:
                yield p, k
            yield from _naming(v, U, p)
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from _naming(v, U, '%s[%d]' % (path, i))
    elif isinstance(x, str) and x in U:
        yield path, x


def plan_scope(spec, a, b, spans):
    """Pure: spec = {name: dict} of builder-read files. Returns (scoped spec dict, report). Raises ScopeError."""
    sp = copy.deepcopy(spec)
    skipped, kept_map, skip_arrows, skip_leaders = [], [], [], []
    skip_ent, kept_ent = [], []

    def owners_drawn(owners):
        return {o: spans[o] for o in owners if _drawn_in(spans, o, a, b)}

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
                    keep.append(it); kept_map.append(aid); kept_ent.append(it)
                else:
                    skip_arrows.append(aid); skip_ent.append(it)
                    skipped.append(dict(row='arrows.map_arrows.items[%s]' % aid, owners={o: spans[o] for o in own},
                                        why='no owner drawn in %d-%d' % (a, b)))
            ma['items'] = keep
        kids = arrows.get('arrow_children')
        if isinstance(kids, list):
            hist_ids = [e.get('id') for e in arrows.get('history_axis') or [] if isinstance(e, dict)]
            keep_kids = []
            for e in kids:
                aid = e.get('arrow') if isinstance(e, dict) else None
                if aid is None or aid in kept_map or aid in hist_ids:
                    keep_kids.append(e)   # malformed entries stay: the plan refuses them by name
                else:
                    skipped.append(dict(row='arrows.arrow_children[%s]' % e.get('object'), owners={},
                                        why='its arrow %s is out of range' % aid))
            arrows['arrow_children'] = keep_kids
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
                        keep.append(it); kept_ent.append(it)
                    else:
                        skip_leaders.append(it['id']); skip_ent.append(it)
                        skipped.append(dict(row='leaders.%s[%s]' % (lst, it['id']), owners={it['id']: spans[it['id']]},
                                            why='not drawn in %d-%d' % (a, b)))
                led[lst] = keep
    # owner closure + scoping over every builder-read file
    lay_objs = (sp.get('layout') or {}).get('objects')
    U = unbuilt_closure(skip_arrows, skip_leaders, lay_objs)
    if isinstance(arrows, dict):                  # history rods etc. are kept entries: their materials stay in use
        for k, v in arrows.items():
            if k != 'map_arrows' and not str(k).startswith('_') and isinstance(v, list):
                kept_ent += [e for e in v if isinstance(e, dict)]
    M = unbuilt_materials(skip_ent, kept_ent, lay_objs, U)
    M.update(unused_materials(sp, kept_ent, lay_objs, U))
    clash = sorted(set(M) & set(lay_objs or {}))
    if clash:
        raise ScopeError('material(s) only unbuilt rigs use share a name with a layout object: %s (name-based scoping '
                         'would be ambiguous)' % clash[:8])
    for o in U:                                   # independent re-check: nothing unbuilt may be drawn in range
        if o in spans and any(r0 <= b and r1 >= a for r0, r1 in spans[o]):
            raise ScopeError('unbuilt object %r (%s) is drawn in %d-%d: the skip is wrong' % (o, U[o], a, b))
    owned = []
    for name in sorted(sp):
        d = []
        sp[name] = _drop_owned(sp[name], U, '', d, M)
        for r in d:
            r['file'] = name
        owned += d
    left = ['%s.%s -> %r' % (name, p, o) for name in sorted(sp) for p, o in _naming(sp[name], dict(M, **U))]
    if left:
        raise ScopeError('kept rows still name objects the chunk does not build (%d): %s'
                         % (len(left), '; '.join(left[:12])))
    post, todo = [], []
    for name in sorted(sp):
        for path, v in _todos(sp[name]):
            if (name, path) in POST_BUILD:
                post.append(dict(row='%s.%s' % (name, path), why=POST_BUILD[(name, path)]))
            else:
                todo.append('%s.%s = %s' % (name, path, v[:70]))
    if todo:
        raise ScopeError('in-range TODO (range %d-%d) refuses the build: %s' % (a, b, '; '.join(todo)))
    by_file = {}
    for r in owned:
        by_file[r['file']] = by_file.get(r['file'], 0) + 1
    rep = dict(range=[a, b], kept_map_arrows=kept_map, skipped=skipped, unbuilt=dict(sorted(U.items())), unbuilt_materials=dict(sorted(M.items())),
               owned_rows_dropped=owned, owned_rows_by_file=by_file, post_build_rows=post,
               proof='walk of every scoped file: 0 strings name an unbuilt object')
    return sp, rep


def scope_spec(spec_dir, a, b, dump_dir, label=None, out_dir=None):
    """Write the scoped spec copy + SCOPE.json; return (scoped dir, report). Source spec/ is never written."""
    spec_dir = os.path.abspath(spec_dir)
    out_dir = out_dir or os.path.join(os.path.dirname(spec_dir), 'spec-chunk-%04d-%04d' % (a, b))
    if os.path.abspath(out_dir) == spec_dir:
        raise ScopeError('refusing to write the scoped spec over the source spec')
    label = label or dump_label(spec_dir, dump_dir)
    ds = drawn_spans(dump_dir, label, upto=b)
    if b > ds['n_frames']:
        raise ScopeError('range end %d past the dump (%d frames)' % (b, ds['n_frames']))
    files = sorted(f for f in os.listdir(spec_dir) if f.endswith('.json') and f not in NOT_SPEC)
    spec = {f[:-5]: json.load(open(os.path.join(spec_dir, f))) for f in files}
    sp, rep = plan_scope(spec, a, b, ds['spans'])
    if os.path.exists(out_dir):
        shutil.rmtree(out_dir)
    # check_skeleton.py judges the SOURCE spec; a copy in a scoped chunk dir is
    # stale on arrival and meaningless against scoped rows (U3-CHECK-SKELETON-LIVE)
    shutil.copytree(spec_dir, out_dir,
                    ignore=shutil.ignore_patterns('__pycache__', '*.lock', 'check_skeleton.py'))
    for n, v in sp.items():
        if v != spec[n]:
            json.dump(v, open(os.path.join(out_dir, n + '.json'), 'w'), indent=1)
    rep.update(spec_dir=spec_dir, inputs={f: _sha(os.path.join(spec_dir, f)) for f in files},
               scoped_inputs={f: _sha(os.path.join(out_dir, f)) for f in files},
               dump=dict(dir=os.path.abspath(dump_dir), label=label, source=ds['source'], sha256=ds['sha256'],
                         rule=ds['rule'], pres_sha256=_sha(os.path.join(dump_dir, label + '.pres.u8')),
                         late_unknown=ds.get('late_unknown') or {}))
    json.dump(rep, open(os.path.join(out_dir, 'SCOPE.json'), 'w'), indent=1)
    verify_scoped(out_dir)                         # proof on what was WRITTEN, not the in-memory plan
    return out_dir, rep


def verify_scoped(out_dir):
    """Re-read the scoped copy from disk and walk EVERY builder-read file: any string naming an unbuilt object or
    material (SCOPE.json) refuses by path; every scoped file's sha256 must equal SCOPE.json scoped_inputs."""
    rep = json.load(open(os.path.join(out_dir, 'SCOPE.json')))
    D = dict(rep.get('unbuilt_materials') or {}, **(rep.get('unbuilt') or {}))
    files = sorted(f for f in os.listdir(out_dir) if f.endswith('.json') and f not in NOT_SPEC and f != 'SCOPE.json')
    if sorted(rep.get('scoped_inputs') or {}) != files:
        raise ScopeError('%s: scoped files %s differ from SCOPE.json scoped_inputs %s'
                         % (out_dir, files, sorted(rep.get('scoped_inputs') or {})))
    left, moved = [], []
    for f in files:
        q = os.path.join(out_dir, f)
        if _sha(q) != rep['scoped_inputs'][f]:
            moved.append(f)
        left += ['%s:%s -> %r' % (f, p, o) for p, o in _naming(json.load(open(q)), D)]
    if moved:
        raise ScopeError('%s: scoped file(s) changed after scoping: %s' % (out_dir, moved))
    if left:
        raise ScopeError('%s: scoped files still name objects the chunk does not build (%d): %s'
                         % (out_dir, len(left), '; '.join(left[:12])))
    return len(files)


def default_dump(spec_dir):
    return os.path.join(os.path.dirname(os.path.abspath(spec_dir)), 'dump')
