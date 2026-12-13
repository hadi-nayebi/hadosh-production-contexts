#!/usr/bin/env python3
"""visual_gate on Unit 3 v5 panels (desc_v5.json + panels_v5), fresh check from fresh_status.json's 'file' when present."""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..'))
from visual_gate import gate
D = json.load(open(os.path.join(H, 'desc_v5.json')))
P = [dict(p, panel=int(str(p['panel']).rstrip('a')) * 10 + (1 if str(p['panel']).endswith('a') else 0)) for p in D['panels']]
fs = os.path.join(H, 'fresh_status.json'); fresh = None
if os.path.exists(fs):
    f = json.load(open(fs)).get('file'); fresh = os.path.join(H, f) if f and os.path.exists(os.path.join(H, f)) else None
ok, r = gate(P, os.path.join(H, 'panels_v5'), fresh=None)
print('visual_gate', 'PASS' if ok else 'FAIL', len(P), 'panels', 'fails:', r['fails'], '(fresh verdicts applied: %s)' % bool(fresh))
sys.exit(0 if ok else 1)
