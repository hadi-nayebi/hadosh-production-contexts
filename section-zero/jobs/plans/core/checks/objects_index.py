#!/usr/bin/env python3
"""Generate <scenes>/objects/_index.json from the folder (Ravi ruling 2026-12-21 00:31: one file per object, no shared
hot spot). The index is generated, never hand-edited: sorted, one include per line, canonical form; a new object = a
new objects/<id>.json + this script. Root: "objects": {"$include": "objects/_index.json"} (player object-$include merges
keys; a key defined twice is an error = one owner).  Usage: objects_index.py <scenes_dir> [--check]"""
import sys, os, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import canon
def build(sd, od='objects'):
    files = sorted(os.path.basename(p) for p in glob.glob(os.path.join(sd, od, '*.json')) if not p.endswith('/_index.json'))
    # no _readme key here: object-$include merges keys into root objects, and the root keeps its own _readme
    return (canon.dumps({'$include': [f'{od}/{f}' for f in files]}) + '\n').encode()
if __name__ == '__main__':
    sd = sys.argv[1]; p = os.path.join(sd, 'objects', '_index.json'); b = build(sd)
    if '--check' in sys.argv:
        ok = os.path.isfile(p) and open(p, 'rb').read() == b; print('index', 'OK' if ok else 'STALE'); sys.exit(0 if ok else 1)
    os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'wb').write(b); print('wrote', p)
