#!/usr/bin/env python3
"""Print projected positions of key points at given scene times (J0177 pose planning)."""
import sys, json, importlib.util, pathlib
HERE = pathlib.Path(__file__).resolve().parent

import audit_lib as A
names = ['o', 'os', 'E-boat', 'E-house', 'E-x0', 'E-x1', 'E-x2', 'barco', 'casa', 'S-x0', 'S-x1', 'S-x2', 'sentE', 'sentS', 'tagC', 'tok-water', 'tok-sail', 'tok-ness', 'boatness', 'q-start', 'e0', 'e1', 'e2', 'e3', 's0', 's1', 's2', 's3']
for t in map(float, sys.argv[1:]):
    row = []
    for n in names:
        (x, y, d), _ = A.proj(A.P(n, t), t); row.append(f'{n}:{x:.0f},{y:.0f}')
    print(f'{t:.2f}', ' '.join(row))
