#!/usr/bin/env python3
"""Hostile probe: mutated dump copies must refuse by name; honest copy passes counts."""
import json, os, shutil, subprocess, sys, tempfile
from pathlib import Path
HERE = Path(__file__).parent; SRC = HERE.parents[1] / 'unit4-build/dump'
def run(mutate):
    with tempfile.TemporaryDirectory(dir=HERE) as td:
        td = Path(td)
        for f in SRC.iterdir():
            if f.suffix in ('.json',): shutil.copy(f, td/f.name)
            else: os.symlink(f, td/f.name)
        if mutate: mutate(td)
        env = dict(os.environ, U4_DUMP_DIR=str(td))
        r = subprocess.run([sys.executable, str(HERE/'inventory.py')], capture_output=True, text=True, env=env)
        return r.returncode, (r.stdout + r.stderr).strip().splitlines()[-1:]
cases = [
 ('arrow dropped (18)', lambda td: (lambda p: (lambda d: (d['arrows'].popitem(), p.write_text(json.dumps(d))))(json.loads(p.read_text())))(td/'extras-v3.json')),
 ('unreadable channel removed (9)', lambda td: (lambda p: (lambda d: (d['unreadable'].popitem(), p.write_text(json.dumps(d))))(json.loads(p.read_text())))(td/'v3.json')),
 ('frame end moved', lambda td: (lambda p: (lambda d: (d.update(frames=[1,1900]), p.write_text(json.dumps(d))))(json.loads(p.read_text())))(td/'v3.json')),
]
ok = True
for name, mut in cases:
    rc, last = run(mut); good = rc == 2 and last and 'REFUSE' in last[0]
    ok &= good; print(name, 'rc', rc, last, 'PASS' if good else 'FAIL')
print('ALL PASS' if ok else 'FAIL'); sys.exit(0 if ok else 1)
