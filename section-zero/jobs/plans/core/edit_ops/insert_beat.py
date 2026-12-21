#!/usr/bin/env python3
"""insert_beat: new silent hold beat after <after> (same scene; scene range end follows if <after> was the last).
Edit core = migration_acceptance.edit_insert (imported).

Refuses when the picture at that point is legacy-only (the previous beat is drawn through a source-clock timing.src
window and no layer node covers the new beat): a bare hold gives a blank picture today. --declare-visible <node ids>
lets the caller name the layer nodes that carry the picture; after the edit each one must resolve (player) over the
whole new beat, else the edit is rolled back and refused.

Usage: insert_beat.py --tree <scenes> --after B --new-id B.1 --hold-s S [--declare-visible n1,n2] [--dry-run]"""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import editlib as E


def main():
    ap = argparse.ArgumentParser()
    for k in ('--tree', '--after', '--new-id'):
        ap.add_argument(k, required=True)
    ap.add_argument('--hold-s', type=float, required=True); ap.add_argument('--declare-visible')
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()
    T = E.Tree(a.tree); path = T.find_beat(a.after); u = T.load(path)
    if a.hold_s <= 0:
        raise E.Refuse('hold_s must be > 0')
    if any(x.get('id') == a.new_id for p in T.loaded_unit_files() for x in T.load(p).get('beats', [])) or E.consumers(T, a.new_id, False):
        raise E.Refuse(f'id {a.new_id} already exists or is referenced')
    pb = u['beats'][E.by_id(u['beats'], a.after)]
    legacy = 'src' in (pb.get('timing') or {})
    declared = [x for x in (a.declare_visible or '').split(',') if x]
    if legacy and not declared:
        raise E.Refuse(f'picture at {a.after} is legacy-only (timing.src source window); a bare hold beat is blank. '
                       'Name the covering layer nodes with --declare-visible, or wait for Phase B row legacy->layers')
    txn = E.Txn([path]); log = {}
    E.MA.edit_insert(E.MA.Tree(T.scenes, T.cfg), {'after': a.after, 'new_id': a.new_id, 'hold_s': a.hold_s}, log)
    u, st = E.read(path)
    u['beats'][E.by_id(u['beats'], a.new_id)].pop('_test_fixture', None)
    notes = log.get('places', [])
    for x in (u['unit'] if isinstance(u.get('unit'), list) else [u.get('unit')]):   # player throws "outside unit" otherwise
        if x and x.get('beats') and x['beats'][-1] == a.after:
            x['beats'][-1] = a.new_id; notes.append(f'unit {x["id"]}.beats end {a.after}->{a.new_id}')
    E.write(path, u, st)
    if declared:
        R = E.player(T.scenes, os.path.join(os.environ.get('TMPDIR', T.scenes), 'insert_beat'))
        nb = next(b for b in R['beats'] if b['id'] == a.new_id)
        cover = {}
        for L in R['layers']:
            def walk(ns):
                for n in ns or []:
                    t = n.get('time')
                    if n.get('id') in declared and isinstance(t, list) and all(isinstance(x, (int, float)) for x in t[:2]):
                        s0, s1 = L['S'] + t[0], L['S'] + t[1]
                        cover[n['id']] = cover.get(n['id']) or (s0 <= nb['start'] + E.EPS and s1 >= nb['end'] - E.EPS)
                    walk(n.get('children'))
            walk(L.get('nodes'))
        miss = [d for d in declared if not cover.get(d)]
        if miss:
            txn.rollback()
            raise E.Refuse(f'declared node(s) {miss} do not cover {a.new_id} {nb["start"]:.3f}-{nb["end"]:.3f}; rolled back')
        if legacy:
            notes.append('FLAG legacy picture is still blank during the hold; only the declared layer nodes draw')
    E.finish(T, txn, notes, a.dry_run)
    return 0


if __name__ == '__main__':
    E.main_wrap(main)
