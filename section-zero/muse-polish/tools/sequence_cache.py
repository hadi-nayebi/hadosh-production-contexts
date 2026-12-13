#!/usr/bin/env python3
"""Refresh the ONE derived cache allowed at the root: duration (= end of the last beat).
Everything else is derived at load and never stored. Validator ERRORs if this cache disagrees.
usage: sequence_cache.py ROOT [--check]"""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'system', 'capture'))


def derived(root_p):
    import scene_include
    return scene_include.load(root_p)['duration']


def write(root_p):
    txt = open(root_p).read(); root = json.loads(txt)
    ind = (len(txt.split('\n')[1]) - len(txt.split('\n')[1].lstrip())) if '\n' in txt else 1
    d = derived(root_p)
    if root.get('duration') != d:
        root['duration'] = d
        open(root_p, 'w').write(json.dumps(root, indent=ind or 1, ensure_ascii=False) + ('\n' if txt.endswith('\n') else ''))
        print('duration cache ->', d)
    return d


if __name__ == '__main__':
    if '--check' in sys.argv:
        root = json.load(open(sys.argv[1])); d = derived(sys.argv[1])
        print('duration cache', root.get('duration'), 'derived', d)
        sys.exit(0 if abs((root.get('duration') or 0) - d) <= 0.001 else 1)
    write(sys.argv[1])
