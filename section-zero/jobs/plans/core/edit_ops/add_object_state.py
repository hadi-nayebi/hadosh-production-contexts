#!/usr/bin/env python3
"""add_object_state: add ONE state to an object declared in its own file <objects_dir>/<id>.json, and/or switch one
node to a state. A state change on a node is ONLY "object_state" (the node keeps object_id; it never gets "asset").

  python3 edit_ops/add_object_state.py --tree <scenes_dir> --object <id> --state <name> [--asset <asset id>]
        [--node <node id> --in <beat id|scene id|unit id>] [--dry-run]

  --asset given: the state is added to the object file (refused if the state exists, the asset is unregistered, the
             asset belongs to another object, or a node still draws that asset directly -> O2; convert it first).
  --node given: that node (found once inside the named beat/scene/unit container of its unit file) gets
             "object_state": <name>; refused if it is not an object_id node of this object or has "asset".
Objects still inline in the root "objects" (pre-registry form) are refused: move them to <objects_dir>/ first
(PHASE-B registry rows); the op never edits root inline objects.
"""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _content_helpers as H


def container(T, cid):
    """(unit file, json path to the container dict) for a beat, scene or unit id."""
    for uid, f in T.unit_files().items():
        d = T.doc(f)
        if uid == cid:
            return f, ['unit', 0]
        for key in ('beats', 'scenes'):
            for i, x in enumerate(d.get(key, [])):
                if x.get('id') == cid:
                    return f, [key, i]
    raise H.Refuse(f'{cid}: no beat, scene or unit with that id in any unit file')


def main(argv=None):
    ap = H.common_args(argparse.ArgumentParser(description=__doc__.split('\n')[0]))
    ap.add_argument('--object', required=True); ap.add_argument('--state', required=True)
    ap.add_argument('--asset'); ap.add_argument('--node'); ap.add_argument('--in', dest='within')
    a = ap.parse_args(argv)
    if not a.asset and not a.node:
        raise H.Refuse('give --asset (new state) and/or --node + --in (switch a node)')
    T = H.Tree(a.tree, H.load_cfg(a.config))
    oid = a.object
    rel = T.object_file(oid)
    if not os.path.isfile(T.p(rel)):
        if oid in T.root_objects():
            raise H.Refuse(f'object {oid} is still inline in the root "objects": move it to {rel} first '
                           '(registry rows); this op edits only per-object files')
        raise H.Refuse(f'object {oid} does not exist')
    doc = T.doc(rel)
    if list(doc) != [oid]:
        raise H.Refuse(f'{rel} must hold exactly {{"{oid}": ...}}, has keys {list(doc)}')
    o = doc[oid]; states = o.setdefault('states', {})
    edits = {}
    if a.asset:
        if a.state in states:
            raise H.Refuse(f'object {oid} already has state {a.state} (= {states[a.state]})')
        if a.asset not in T.all_assets():
            raise H.Refuse(f'asset {a.asset} is not registered (add_asset.py first)')
        for x_id, x in T.all_objects().items():
            if x_id != oid and a.asset in [x.get('asset')] + list((x.get('states') or {}).values()) + list(x.get('superseded') or []):
                raise H.Refuse(f'asset {a.asset} belongs to object {x_id} (one identity)')
        direct = [(f, p) for f, p in T.consumers(a.asset) if p[-1] == 'asset' and f != rel]
        if direct:
            raise H.Refuse(f'{len(direct)} node(s) draw {a.asset} directly (O2 would fail): ' +
                           '; '.join(f'{f}::{"/".join(map(str, p))}' for f, p in direct))
        states[a.state] = a.asset
        edits[rel] = None
        print(f'  state {oid}.{a.state} = {a.asset}')
    elif a.state not in states:
        raise H.Refuse(f'object {oid} has no state {a.state} (states: {sorted(states)})')
    if a.node:
        if not a.within:
            raise H.Refuse('--node needs --in <beat|scene|unit id> (node ids are only unique per container)')
        f, path = container(T, a.within)
        c = T.doc(f)
        for k in path:
            c = c[k]
        hits = []
        def walk(v):
            if isinstance(v, dict):
                if v.get('id') == a.node:
                    hits.append(v)
                for x in v.values(): walk(x)
            elif isinstance(v, list):
                for x in v: walk(x)
        walk((c.get('visual') or {}).get('nodes', []))
        if len(hits) != 1:
            raise H.Refuse(f'node {a.node} found {len(hits)}x in {a.within} visual.nodes')
        n = hits[0]
        if 'asset' in n:
            raise H.Refuse(f'node {a.node} draws "asset" {n["asset"]}: make it an object node first (add_object --adopt)')
        if n.get('object_id') != oid:
            raise H.Refuse(f'node {a.node} is not an object_id node of {oid} (object_id={n.get("object_id")})')
        if n.get('object_state') == a.state:
            raise H.Refuse(f'node {a.node} is already in state {a.state}')
        if a.state == o.get('default_state') and 'object_state' in n:
            n.pop('object_state')
        else:
            items = list(n.items()); i = [k for k, _ in items].index('object_id')
            if 'object_state' in n:
                n['object_state'] = a.state
            else:
                items.insert(i + 1, ('object_state', a.state)); n.clear(); n.update(items)
        edits[f] = None
        print(f'  node {a.within}/{a.node} -> object_state {a.state}')
    T.commit(edits, dry=a.dry_run)
    return 0


if __name__ == '__main__':
    sys.exit(main())
