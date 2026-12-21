#!/usr/bin/env python3
"""add_object: declare ONE new object as its own file <objects_dir>/<id>.json = {"<id>": {...}} and regenerate
<objects_dir>/_index.json with checks/objects_index.py (Ravi ruling 2026-12-21 00:31: one file per object, the
root "objects" never gets another inline entry).

  python3 edit_ops/add_object.py --tree <scenes_dir> --id <object id> --kind 2D|3D|video|audio
        --state <name>=<asset id> [--state ...] --default <state> --level film|unit|scene|beat [--unit U04]
        --why "<what this object is>" [--blend <rel .blend> --render <rel render settings> --output <rel> ...]
        [--adopt] [--wire-root] [--dry-run]

Object form: {"kind", "level", "unit"?, "asset" (= default state's asset; the player and the continuity gate read
it), "default_state", "states" {name: asset id}, "source" {"blend", "render", "outputs"} for kind 3D, "why"}.
--adopt: every node that draws one of the state assets directly ("asset": A) becomes {"object_id", "object_state"}
  (same key position); without it such nodes are listed and the op refuses (object_continuity O2 would fail).
--wire-root: if the root "objects" does not yet include <objects_dir>/_index.json, add that ONE "$include" key
  (without it the player never sees the new object file, so the op refuses rather than write a dead object).
Refusals (exit 2): id exists (root inline or file); unknown state asset; a state asset owned by another object;
kind 3D without --blend/--render/--output; a state asset referenced by something that is not a node "asset" key.
"""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _content_helpers as H

KINDS = ('2D', '3D', 'video', 'audio')


def index_ref(T):
    return os.path.join(T.objects_dir(), '_index.json')


def root_wired(T):
    inc = T.root_objects().get(H.INC)
    refs = inc if isinstance(inc, list) else [inc]
    return index_ref(T) in [str(r).partition('#')[0] for r in refs if r]


def adopt_plan(T, asset_to_state, oid):
    """-> ({file: [(node dict, state)]}, [non-node refs])"""
    plan, bad = {}, []
    for aid, st in asset_to_state.items():
        for f, path in T.consumers(aid):
            if f.startswith(T.objects_dir() + os.sep) or (f == T.root and path[:1] == ['objects']):
                bad.append((f, path, 'already named by an object'))
                continue
            if path[-1] != 'asset':
                bad.append((f, path, 'not a node "asset" key'))
                continue
            v = T.doc(f)
            for k in path[:-1]:
                v = v[k]
            plan.setdefault(f, []).append((v, st, path))
    return plan, bad


def convert(node, oid, st, default):
    items = []
    for k, x in node.items():
        if k == 'asset':
            items.append(('object_id', oid))
            if st != default:
                items.append(('object_state', st))
        else:
            items.append((k, x))
    node.clear(); node.update(items)


def main(argv=None):
    ap = H.common_args(argparse.ArgumentParser(description=__doc__.split('\n')[0]))
    ap.add_argument('--id', required=True); ap.add_argument('--kind', required=True, choices=KINDS)
    ap.add_argument('--state', action='append', default=[]); ap.add_argument('--default', required=True)
    ap.add_argument('--level', required=True, choices=('film', 'unit', 'scene', 'beat')); ap.add_argument('--unit')
    ap.add_argument('--why', required=True)
    ap.add_argument('--blend'); ap.add_argument('--render'); ap.add_argument('--output', action='append', default=[])
    ap.add_argument('--adopt', action='store_true'); ap.add_argument('--wire-root', action='store_true')
    a = ap.parse_args(argv)
    T = H.Tree(a.tree, H.load_cfg(a.config))
    oid = a.id
    if not oid or '/' in oid or oid.startswith(('_', '$')):
        raise H.Refuse(f'bad object id {oid!r}')
    if oid in T.all_objects() or os.path.exists(T.p(T.object_file(oid))):
        raise H.Refuse(f'object {oid} already exists')
    states = {}
    for s in a.state:
        if '=' not in s:
            raise H.Refuse(f'--state {s!r}: expected <name>=<asset id>')
        n, aid = s.split('=', 1)
        states[n] = aid
    if a.default not in states:
        raise H.Refuse(f'--default {a.default} is not one of the states {sorted(states)}')
    assets = T.all_assets()
    owned = {}
    for o_id, o in T.all_objects().items():
        for x in [o.get('asset')] + list((o.get('states') or {}).values()) + list(o.get('superseded') or []):
            if isinstance(x, str):
                owned.setdefault(x, set()).add(o_id)
    for n, aid in states.items():
        if aid not in assets:
            raise H.Refuse(f'state {n}: asset {aid} is not registered (add_asset.py first)')
        if aid in owned:
            raise H.Refuse(f'state {n}: asset {aid} already belongs to object(s) {sorted(owned[aid])} (one identity)')
    if a.level == 'unit' and not a.unit:
        raise H.Refuse('--level unit needs --unit')
    obj = {'kind': a.kind, 'level': a.level}
    if a.unit:
        obj['unit'] = a.unit
    obj.update({'asset': states[a.default], 'default_state': a.default, 'states': states})
    if a.kind == '3D':
        if not (a.blend and a.render and a.output):
            raise H.Refuse('kind 3D (Blender) needs --blend, --render and at least one --output (ruling 2026-12-21 00:31)')
        obj['source'] = {'blend': a.blend, 'render': a.render, 'outputs': a.output}
    obj['why'] = a.why
    edits = {}
    if not root_wired(T):
        if not a.wire_root:
            raise H.Refuse(f'root "objects" does not include {index_ref(T)}: the player would never see this object. '
                           f'Re-run with --wire-root to add that one "$include" key (registry form, PHASE-B).')
        T.root_objects()[H.INC] = index_ref(T)
        edits[T.root] = [('insert', ['objects'], H.INC, index_ref(T))]
    a2s = {aid: n for n, aid in states.items()}
    plan, bad = adopt_plan(T, a2s, oid)
    if bad:
        raise H.Refuse('state asset referenced where object_id cannot go: ' +
                       '; '.join(f'{f}::{"/".join(map(str, p))} ({w})' for f, p, w in bad))
    nn = sum(len(v) for v in plan.values())
    if nn and not a.adopt:
        raise H.Refuse(f'{nn} node(s) draw the state assets directly (object_continuity O2 would fail): ' +
                       '; '.join(f'{f}::{"/".join(map(str, p))}' for f, l in plan.items() for _, _, p in l) +
                       ' -- re-run with --adopt to make them object_id nodes')
    for f, lst in plan.items():
        for node, st, path in lst:
            convert(node, oid, st, a.default)
            print(f'  adopt {f}::{"/".join(map(str, path[:-1]))} ({node.get("id")}) -> object_id {oid}'
                  + (f' state {st}' if st != a.default else ''))
        edits.setdefault(f, None)
    rel = T.object_file(oid)
    T.new_file(rel, {oid: obj})
    edits[rel] = None
    T.commit(edits, dry=a.dry_run)
    T.regen_index(dry=a.dry_run)
    print(f'{"DRY " if a.dry_run else ""}add_object {oid}: {rel} states {states}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
