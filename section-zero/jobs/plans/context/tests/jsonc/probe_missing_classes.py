#!/usr/bin/env python3
"""Probe red-team classes with no planted case in tools/test_compartments.py
(15, 23, 24, plus stronger 8/31 plants). Plants one mistake in a tree copy's
JSON, runs validate_compartments.check, restores the file byte-for-byte
(sha256 verified). A plant the validator does NOT error on is a validator gap,
printed as GAP, exit 1 if any gap. usage: probe_missing_classes.py <tree>
Classes 17/18/19 are player/process properties, not JSON-schema plants:
17 load list (proxy: class 12 asset-deleted), 18/32 manifest hash,
19 stale-head push (pusher parent-sha refusal) -- see README.md."""
import hashlib, json, os, sys
TREE = os.path.abspath(sys.argv[1])
sys.path.insert(0, os.path.join(TREE, 'tools'))
import validate_compartments as VC
ROOT = 'system/scenes/section-zero-b001-035.final.json'
U5 = 'system/scenes/section-zero/unit-05.json'
def beat(d, bid): return next(b for b in d['beats'] if b['id'] == bid)
def variant(end_state, hold, rejoin_state=None):
    v = {'id':'v1','fork':'B049','rejoin':'B050','default':'a',
         'options':{'a':{'end_state':end_state,
                         'beats':[{'id':'B049x','timing':{'hold_s':hold}}]}}}
    if rejoin_state is not None: v['rejoin_state'] = rejoin_state
    return lambda d: d.update(variants=[v])
PLANTS = [
 ('15 pulse word_index out of range', U5,
  lambda d: beat(d,'B049').update(pulses=[{'word_index':40,'object':'map'}])),
 ('23 line_id points at wrong/missing locked line', U5,
  lambda d: beat(d,'B049').update(line_id='B999')),
 ('24 stored runtime_s disagreeing with derived', ROOT,
  lambda d: d.update(runtime_s=999.0)),
 ('31 variant end_state != rejoin_state', ROOT,
  variant({'camera':'zoomed','layers':['map']}, 1, {'camera':'wide','layers':[]})),
 ('8 variant option beat hold_s=0 (invalid compartment inside option)', ROOT,
  variant({'camera':'wide'}, 0)),
]
gaps = 0
for name, rel, fn in PLANTS:
    p = os.path.join(TREE, rel); orig = open(p,'rb').read()
    h0 = hashlib.sha256(orig).hexdigest()
    try:
        d = json.loads(orig); fn(d)
        tmp = p + '.probe-tmp'; open(tmp,'w').write(json.dumps(d)); os.replace(tmp, p)
        errs, warns, _ = VC.check(os.path.join(TREE, ROOT))
    finally:
        tmp = p + '.probe-tmp'; open(tmp,'wb').write(orig); os.replace(tmp, p)
        assert hashlib.sha256(open(p,'rb').read()).hexdigest() == h0, f'restore failed {rel}'
    hit = [e for e in errs if any(k in e for k in
           ('pulse','word','line','runtime','end_state','rejoin','hold','variant'))]
    print(('ERRORS' if hit else 'GAP   '), name, '->', hit[:2] if hit else f'validator errors={errs[:2]} warnings={warns[:2]}')
    gaps += 0 if hit else 1
print(f'{len(PLANTS)-gaps}/{len(PLANTS)} probes error; {gaps} validator gaps')
sys.exit(1 if gaps else 0)
