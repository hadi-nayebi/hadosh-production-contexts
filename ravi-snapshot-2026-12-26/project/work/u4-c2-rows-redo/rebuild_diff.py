"""Diff the builder reproduction (rebuild-fill.json, written by build_c2.py with U4_C2_FILL_OUT) vs the stored fill and the backup.
cwd PROJ: python3 work/u4-c2-rows-redo/rebuild_diff.py"""
import json, os
P = os.path.expanduser('~/workspace/projects/section-zero-blender')
a = json.load(open(os.path.join(P, 'work/u4-c2-rows-redo/rebuild-fill.json'))); b = json.load(open(os.path.join(P, 'unit4-build/spec-c2-fill.json')))
o = json.load(open(os.path.join(P, 'work/u4-c2-rows-redo/backup/spec-c2-fill.json')))
D = lambda x: json.dumps(x, sort_keys=True)
print('entries rebuild', len(a['entries']), 'redone', len(b['entries']), 'pre-redo', len(o['entries']))
print('entries differing rebuild vs redone fill:', sum(D(x) != D(y) for x, y in zip(a['entries'], b['entries'])))
print('non-splice entries differing rebuild vs pre-redo fill:', sum(x['op'] != 'splice_keys' and D(x) != D(y) for x, y in zip(a['entries'], o['entries'])))
print('derived equal:', a['derived'] == b['derived'])
