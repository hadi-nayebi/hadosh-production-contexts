#!/usr/bin/env python3
"""UPDF-APPLY-U01-8 (row 7182): B007 NUMBERS one pulse per mention.
b8-numbers (b001-005.json): scale base keys [[26.090,1],[26.257,1.18],
[26.447,1.18],[26.767,1]] -> base 1 (signal pulse-numbers-b007 add kept,
peak 1.14 at 26.185); brightness keys [[26.090,1],[26.217,1.55],
[26.457,1.55],[26.717,1]] -> constant 1.
numeral-reflection scale plateau 1.1 at 26.257-26.447 peaks >0.05 s from
26.185, so per job it does not stay: -> {base:1, add:[pulse-numbers-b007
gain 0.10/0.14]} peak 1.1 at 26.185; pose sweep untouched."""
import json, pathlib, sys

root = pathlib.Path(sys.argv[1])
p = root / 'system/scenes/section-zero/b001-005.json'
d = json.load(open(p))
found = {}
def walk(o):
    if isinstance(o, dict):
        if o.get('id') in ('b8-numbers', 'numeral-reflection'):
            found[o['id']] = o
        for v in o.values():
            walk(v)
    elif isinstance(o, list):
        for v in o:
            walk(v)
walk(d['nodes'])
assert set(found) == {'b8-numbers', 'numeral-reflection'}, found.keys()

n = found['b8-numbers']['tracks']
print('old scale', n['scale'])
print('old brightness', n['brightness'])
assert isinstance(n['scale'], dict) and isinstance(n['scale']['base'], list)
assert n['scale']['base'][1][1] == 1.18 and n['brightness'][1][1] == 1.55
assert n['scale']['add'] == [{'signal': 'pulse-numbers-b007', 'out': 'scale', 'gain': 1}]
n['scale'] = {'base': 1, 'add': n['scale']['add']}
n['brightness'] = 1

r = found['numeral-reflection']['tracks']
print('old reflection scale', r['scale'])
assert isinstance(r['scale'], list) and r['scale'][1][1] == 1.1
r['scale'] = {'base': 1, 'add': [{'signal': 'pulse-numbers-b007', 'out': 'scale',
                                  'gain': round(0.10 / 0.14, 7)}]}
p.write_text(json.dumps(d, indent=1, ensure_ascii=False) + '\n')
print('edited', root)
