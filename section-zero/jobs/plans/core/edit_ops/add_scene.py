#!/usr/bin/env python3
"""add_scene: split a scene: the edge run <first>..<last> of one existing scene becomes a new scene (inserted next to
it in scenes[]), scene_id re-pointed on those beats, the old scene's range shrinks. Contiguity is kept (the run must
be the head or the tail of one scene, never all of it). The old scene's own nodes may not point at the moving beats
(they would leave their owner) except its ["@<old last>","beat_end"] end pointers, which follow the new scene end.
The new scene starts with no nodes (picture comes from beat/unit layers or is added by its own row).

Usage: add_scene.py --tree <scenes> --id S --first B --last B [--title T] [--dry-run]"""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import editlib as E
from move_beat import repoint_end


def main():
    ap = argparse.ArgumentParser()
    for k in ('--tree', '--id', '--first', '--last'):
        ap.add_argument(k, required=True)
    ap.add_argument('--title', default=''); ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()
    T = E.Tree(a.tree); path = T.find_beat(a.first)
    if T.find_beat(a.last) != path:
        raise E.Refuse('first and last are in different unit files')
    if any(s.get('id') == a.id for p in T.loaded_unit_files() for s in T.load(p).get('scenes', [])) or E.consumers(T, a.id, False):
        raise E.Refuse(f'scene id {a.id} already exists or is referenced')
    u, st = E.read(path); ids = [b['id'] for b in u['beats']]
    i0, i1 = ids.index(a.first), ids.index(a.last)
    if i0 > i1:
        raise E.Refuse('first is after last')
    run = ids[i0:i1 + 1]
    owners = {u['beats'][k]['scene_id'] for k in range(i0, i1 + 1)}
    if len(owners) != 1:
        raise E.Refuse(f'run {a.first}-{a.last} spans scenes {sorted(owners)}')
    old = u['scenes'][E.by_id(u['scenes'], owners.pop())]; srun = ids[ids.index(old['beats'][0]):ids.index(old['beats'][-1]) + 1]
    if run == srun:
        raise E.Refuse(f'run is all of {old["id"]}; nothing to split')
    notes = []
    if run[-1] == srun[-1]:                 # tail -> new scene after old
        new_end = ids[i0 - 1]
        left = repoint_end(u, old['id'], srun[-1], new_end, notes)
        left = [x for b in run for x in E.scene_refs_to(u, old['id'], [b])]
        old['beats'][-1] = new_end; pos = E.by_id(u['scenes'], old['id']) + 1
    elif run[0] == srun[0]:                 # head -> new scene before old
        left = [x for b in run for x in E.scene_refs_to(u, old['id'], [b])]
        old['beats'][0] = ids[i1 + 1]; pos = E.by_id(u['scenes'], old['id'])
    else:
        raise E.Refuse(f'run {a.first}-{a.last} is not the head or tail of {old["id"]} ({srun[0]}-{srun[-1]})')
    if left:
        raise E.Refuse(f'scene {old["id"]} nodes still point at the moving beats: ' + '; '.join(j for j, _ in left[:8]))
    ns = {'id': a.id, 'unit': old.get('unit'), 'beats': [a.first, a.last], 'title': a.title}
    u['scenes'].insert(pos, ns)
    for k in range(i0, i1 + 1):
        u['beats'][k]['scene_id'] = a.id
    bad = E.contiguous_scenes(u)
    if bad:
        raise E.Refuse('contiguity: ' + '; '.join(bad[:5]))
    txn = E.Txn([path]); E.write(path, u, st)
    notes.append(f'scene {a.id} [{a.first},{a.last}] added; {old["id"]}.beats={old["beats"]}; scene_id re-pointed on {len(run)} beat(s)')
    return E.finish(T, txn, notes, a.dry_run)


if __name__ == '__main__':
    E.main_wrap(main)
