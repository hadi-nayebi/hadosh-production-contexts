#!/usr/bin/env python3
"""P066: integration.playUntil check in tools/validate_scene.py (idempotent text patch). Usage: apply_validator.py <validate_scene.py>"""
import sys
p = sys.argv[1]; s = open(p).read()
if 'playUntil' in s: print('already patched'); sys.exit(0)
anchor = "    root_ids = {p.get('id') for p in s['root'].get('children', [])}\n"
assert s.count(anchor) == 1, 'anchor not found once'
add = ("    pu = (s.get('integration') or {}).get('playUntil')   # live plays only the verified prefix (beat id or seconds)\n"
       "    if pu is not None:\n"
       "        if isinstance(pu, str):\n"
       "            if pu not in bid: E(f'integration.playUntil: beat {pu} does not exist')\n"
       "        elif isinstance(pu, (int, float)) and not isinstance(pu, bool):\n"
       "            if not (0 < pu <= s.get('duration', 0) + 1e-6): E(f'integration.playUntil {pu} is outside 0..duration')\n"
       "            elif not any(abs(b['end'] - pu) < 1e-3 for b in beats): Wn(f'integration.playUntil {pu} is not a beat end')\n"
       "        else: E('integration.playUntil: must be a beat id or a number of seconds')\n"
       "    if beats and s.get('duration') is not None and beats[-1]['end'] > s['duration'] + 1e-3:\n"
       "        E(f'beats end at {beats[-1][\"end\"]}, after the film duration {s[\"duration\"]}')\n")
s = s.replace(anchor, add + anchor)
open(p, 'w').write(s); print('patched', p)
