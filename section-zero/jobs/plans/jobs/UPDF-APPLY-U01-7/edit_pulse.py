#!/usr/bin/env python3
"""UPDF-APPLY-U01-7 (row 7180): B007 WORDS pulse peak 25.77 -> 25.565.
b006-010.json: add signal pulse-words-b007 {pulse, at cue say-words-b007=25.485,
amount 0.125, attack 0.08, release 0.35} (peak = at+attack = 25.565).
b001-005.json: b8-words scale base keys [[25.59,1],[25.7667,1.125],[26.0167,1]]
-> {base:1, add:[pulse-words-b007]}; b8-words-shadow scale 0.98 ->
{base:0.98, add:[pulse-words-b007]} (mirrors b8-numbers/-shadow)."""
import json, pathlib, sys

root = pathlib.Path(sys.argv[1])

p = root / 'system/scenes/section-zero/b006-010.json'
d = json.load(open(p))
assert 'pulse-words-b007' not in d['signals'] and 'say-words-b007' not in d['cues']
# insert before pulse-numbers-b007, cue before say-numbers-b007 (dict order)
sig = {}
for k, v in d['signals'].items():
    if k == 'pulse-numbers-b007':
        sig['pulse-words-b007'] = {
            'type': 'pulse', 'at': 'say-words-b007', 'amount': 0.125,
            'attack': 0.08, 'release': 0.35,
            'mention': 'B007: "words" — peak = at+attack 0.08 = 25.565 = WORDS onset 25.585 − 20 ms (captions.json ASR; UPDF-APPLY-U01-7 row 7180, replaces b8-words base pulse peaking 25.767)'}
    sig[k] = v
d['signals'] = sig
cues = {}
for k, v in d['cues'].items():
    if k == 'say-numbers-b007':
        cues['say-words-b007'] = 25.485
    cues[k] = v
d['cues'] = cues
p.write_text(json.dumps(d, indent=1, ensure_ascii=False) + '\n')

p = root / 'system/scenes/section-zero/b001-005.json'
d = json.load(open(p))
found = {}

def walk(o):
    if isinstance(o, dict):
        if o.get('id') in ('b8-words', 'b8-words-shadow'):
            found[o['id']] = o
        for v in o.values():
            walk(v)
    elif isinstance(o, list):
        for v in o:
            walk(v)

walk(d['nodes'])
assert set(found) == {'b8-words', 'b8-words-shadow'}, found.keys()
old = found['b8-words']['tracks']['scale']
print('b8-words old scale', old)
assert isinstance(old, list) and abs(old[1][0] - 25.7667) < 0.001 and old[1][1] == 1.125
found['b8-words']['tracks']['scale'] = {
    'base': 1, 'add': [{'signal': 'pulse-words-b007', 'out': 'scale', 'gain': 1}]}
assert found['b8-words-shadow']['tracks']['scale'] == 0.98
found['b8-words-shadow']['tracks']['scale'] = {
    'base': 0.98, 'add': [{'signal': 'pulse-words-b007', 'out': 'scale', 'gain': 1}]}
p.write_text(json.dumps(d, indent=1, ensure_ascii=False) + '\n')
print('edited', root)
