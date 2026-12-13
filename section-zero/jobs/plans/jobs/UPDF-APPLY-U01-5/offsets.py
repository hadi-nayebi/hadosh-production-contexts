#!/usr/bin/env python3
"""Row 7176 CHECK: for every B008 handoff/tray node in CLOCK_TABLE.md,
screen - JSON = root film-clock mapping only (no extra +0.77).
extra = table_screen - screen_of(json_key), screen_of = inverse root clock.
Root clock [[0,0],[29.4,29.4],[31.35,29.78],[33.466333,31.333]] (screen,local)."""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from fold_clocks import inv
ROOT_CLOCK = [[0, 0], [29.4, 29.4], [31.35, 29.78], [33.466333, 31.333]]
# node -> CLOCK_TABLE screen start (s)
# node -> (CLOCK_TABLE screen start, which sorted track key the table range starts at;
# writing-set/bench-mask ranges start at their 2nd key, the rest at the 1st)
TABLE = {'handoff-writing-set': (33.82, 1), 'handoff-words': (34.23, 0), 'handoff-numbers': (34.23, 0),
         'handoff-google': (35.12, 0), 'handoff-rear-bench-mask': (35.12, 1), 'handoff-title-contact': (35.12, 0),
         'handoff-screen-wakes': (35.57, 0), 'handoff-book-shadow': (36.34, 0), 'handoff-rest-shadow': (36.34, 0),
         'tray-landing': (37.53, 0), 'tray-contact-shadow': (37.53, 0)}
root = pathlib.Path(sys.argv[1])
found = {}
for rel in ['system/scenes/section-zero/b001-005.json', 'system/scenes/section-zero/b006-010.json']:
    d = json.loads((root / rel).read_text())
    def walk(o, clocks=()):
        if isinstance(o, dict):
            if 'clock' in o: clocks = clocks + (o.get('id'),)
            if o.get('id') in TABLE and o['id'] not in found:
                keys = [k[0] for tr in (o.get('tracks') or {}).values()
                        if isinstance(tr, list) and tr and isinstance(tr[0], list) for k in tr]
                found[o['id']] = (sorted(set(keys)), o.get('time'), clocks)
            for v in o.values(): walk(v, clocks)
        elif isinstance(o, list):
            for v in o: walk(v, clocks)
    walk(d)
ok = True
for nid, (scr, ki) in TABLE.items():
    keys, span, clocks = found[nid]
    key = keys[ki]
    # table key = first animation key; for tray-contact-shadow span start = key start
    extra = scr - inv(ROOT_CLOCK, key)
    good = abs(extra) <= 0.02 and not clocks
    ok &= good
    print(f"{nid}: json-key {key:.4f} span {span} root-screen {inv(ROOT_CLOCK, key):.4f} "
          f"table-screen {scr} extra {extra:+.4f} ancestor-clocks {clocks or 'none'} {'OK' if good else 'FAIL'}")
print('nodes', len(found), 'of', len(TABLE), '| RESULT', 'PASS' if ok and len(found) == len(TABLE) else 'FAIL')
sys.exit(0 if ok and len(found) == len(TABLE) else 1)
