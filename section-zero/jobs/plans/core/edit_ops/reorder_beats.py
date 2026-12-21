#!/usr/bin/env python3
"""reorder_beats: move one beat to sit after another beat (a swap of neighbours = one move) inside one scene.
Crossing a scene border is move_beat's job, so it is refused. Scene range ends follow. After the edit the player
resolves the tree and keys_check runs: any node-track key that becomes descending in film time (vs the tree before)
rolls the edit back and refuses (a reorder must not make a pulse sample the wrong key).

Usage: reorder_beats.py --tree <scenes> --beat B --after A [--dry-run]   (--after ^ = first in its scene)"""
import argparse, os, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import editlib as E
import keys_check


def main():
    ap = argparse.ArgumentParser()
    for k in ('--tree', '--beat', '--after'):
        ap.add_argument(k, required=True)
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()
    T = E.Tree(a.tree); path = T.find_beat(a.beat); u, st = E.read(path)
    b = u['beats'][E.by_id(u['beats'], a.beat)]; sc = u['scenes'][E.by_id(u['scenes'], b['scene_id'])]
    ids = [x['id'] for x in u['beats']]
    run = ids[ids.index(sc['beats'][0]):ids.index(sc['beats'][-1]) + 1]
    if a.after != '^' and a.after not in run:
        raise E.Refuse(f'{a.after} is not in scene {sc["id"]} ({run[0]}-{run[-1]}); crossing scenes = move_beat')
    if a.after == a.beat:
        raise E.Refuse('beat cannot follow itself')
    new = [x for x in run if x != a.beat]
    new.insert(0 if a.after == '^' else new.index(a.after) + 1, a.beat)
    if new == run:
        raise E.Refuse('order unchanged')
    beats = {x['id']: x for x in u['beats']}
    s0 = ids.index(run[0])
    u['beats'][s0:s0 + len(run)] = [beats[x] for x in new]
    sc['beats'][0], sc['beats'][-1] = new[0], new[-1]
    for x in (u['unit'] if isinstance(u.get('unit'), list) else [u.get('unit')]):
        if x and x.get('beats'):
            if x['beats'][0] == run[0]: x['beats'][0] = new[0]
            if x['beats'][-1] == run[-1]: x['beats'][-1] = new[-1]
    work = os.path.join(os.environ.get('TMPDIR', T.scenes), 'reorder_base')
    base = E.MA.copy_tree(T.scenes, work)            # tree before, for the no-new-findings check
    txn = E.Txn([path]); E.write(path, u, st)
    f = keys_check.check(T.scenes, os.path.join(work, '..', 'reorder_kc'), base)
    shutil.rmtree(work, ignore_errors=True)
    if f:
        txn.rollback()
        raise E.Refuse(f'{len(f)} node-track key(s) become non-ascending: ' +
                       '; '.join(f'{x[0]} {x[1]}[{x[2]}] {x[3]}->{x[4]}' for x in f[:6]) + '; rolled back')
    return E.finish(T, txn, [f'scene {sc["id"]} order {run} -> {new}', 'keys_check: 0 new findings'], a.dry_run)


if __name__ == '__main__':
    E.main_wrap(main)
