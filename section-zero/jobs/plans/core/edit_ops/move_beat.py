#!/usr/bin/env python3
"""move_beat: move an edge beat of one scene into the adjacent scene of the same unit (scene ranges + scene_id).
Contiguity is kept: only the first beat of a scene can move to the previous scene, only the last beat to the next one,
and a scene is never emptied. Refuses when the source scene's own nodes point at the moving beat (they would leave
their owner), except a ["@<beat>","beat_end"] end pointer at the old scene end, which is re-pointed to the new end.

Usage: move_beat.py --tree <scenes> --beat B --to-scene S [--dry-run]"""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import editlib as E


def repoint_end(u, scene_id, old, new, notes):
    """in one scene's nodes: ["@old","beat_end"] -> ["@new","beat_end"]; returns remaining refs to old."""
    s = u['scenes'][E.by_id(u['scenes'], scene_id)]
    n = [0]
    def fn(v):
        if v == ['@' + old, 'beat_end']:
            n[0] += 1; return ['@' + new, 'beat_end']
        return v
    if 'visual' in s:
        s['visual'] = E.MA.walk_anchor(s['visual'], fn)
    if n[0]:
        notes.append(f'scene {scene_id}: {n[0]} end pointer(s) @{old} beat_end -> @{new} beat_end')
    return E.scene_refs_to(u, scene_id, [old])


def main():
    ap = argparse.ArgumentParser()
    for k in ('--tree', '--beat', '--to-scene'):
        ap.add_argument(k, required=True)
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()
    T = E.Tree(a.tree); path = T.find_beat(a.beat); u, st = E.read(path)
    if T.find_scene(a.to_scene) != path:
        raise E.Refuse(f'scene {a.to_scene} is not in the beat\'s unit file (cross-unit moves are not this op)')
    ids = [b['id'] for b in u['beats']]; b = u['beats'][E.by_id(u['beats'], a.beat)]
    src = u['scenes'][E.by_id(u['scenes'], b['scene_id'])]; dst = u['scenes'][E.by_id(u['scenes'], a.to_scene)]
    if src is dst:
        raise E.Refuse('beat is already in that scene')
    if src['beats'][0] == src['beats'][-1]:
        raise E.Refuse(f'scene {src["id"]} holds only {a.beat}; moving it would empty the scene')
    i = ids.index(a.beat); notes = []
    if src['beats'][-1] == a.beat and i + 1 < len(ids) and ids[i + 1] == dst['beats'][0]:
        new_src_end = ids[i - 1]
        left = repoint_end(u, src['id'], a.beat, new_src_end, notes)
        src['beats'][-1] = new_src_end; dst['beats'][0] = a.beat
    elif src['beats'][0] == a.beat and i > 0 and ids[i - 1] == dst['beats'][-1]:
        left = E.scene_refs_to(u, src['id'], [a.beat])
        src['beats'][0] = ids[i + 1]; dst['beats'][-1] = a.beat
        left2 = repoint_end(u, dst['id'], ids[i - 1], a.beat, notes)   # dst grows: its end pointer follows
        del left2
    else:
        raise E.Refuse(f'non-contiguous: {a.beat} is not at the edge of {src["id"]} next to {dst["id"]}')
    if left:
        raise E.Refuse(f'scene {src["id"]} nodes still point at {a.beat}: ' + '; '.join(j for j, _ in left[:8]))
    b['scene_id'] = dst['id']
    bad = E.contiguous_scenes(u)
    if bad:
        raise E.Refuse('contiguity: ' + '; '.join(bad[:5]))
    txn = E.Txn([path]); E.write(path, u, st)
    notes.append(f'{a.beat}: scene_id {src["id"]} -> {dst["id"]}; {src["id"]}.beats={src["beats"]}, {dst["id"]}.beats={dst["beats"]}')
    return E.finish(T, txn, notes, a.dry_run)


if __name__ == '__main__':
    E.main_wrap(main)
