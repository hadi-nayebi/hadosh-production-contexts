#!/usr/bin/env python3
"""UPDF-APPLY-U01-9 (row 7184): Google logo on the spoken word.

b8-google / b8-crt-diagram / b8-crt-step live in b001-005.json (not the
row's named b006-010.json; same correction as rows 7174/7182), under no
group clock after the 7174 fold, so their keys are root-film local time.
Root clock [[0,0],[29.4,29.4],[31.35,29.78],[33.466333,31.333]]
(screen, local) slows 29.4-33.466 screen.

Shift in SCREEN time, preserving each track's screen duration/phasing:
- b8-google opacity + revealDown: reveal completes 32.229 -> 30.945 screen
  (opacity start ~30.439, "Google" spoken 30.965-31.145).
- b8-crt-diagram opacity fade-out (+ b8-crt-step's identical final fade
  segment, the marker overlaying the diagram): ends 31.944 -> 30.400
  screen, fully off before Google starts.
Keys written back in local time via the root clock inverse.
"""
import json, pathlib, sys

root = pathlib.Path(sys.argv[1])
final = json.load(open(root / 'system/scenes/section-zero-b001-035.final.json'))
clock = final['root']['clock']
assert clock == [[0, 0], [29.4, 29.4], [31.35, 29.78], [33.466333, 31.333]], clock

def screen_of(local):
    pts = sorted(clock, key=lambda p: p[1])
    for (sa, la), (sb, lb) in zip(pts, pts[1:]):
        if la <= local <= lb:
            return sa + (local - la) * (sb - sa) / (lb - la)
    raise ValueError(local)

def local_of(screen):
    for (sa, la), (sb, lb) in zip(clock, clock[1:]):
        if sa <= screen <= sb:
            return la + (screen - sa) * (lb - la) / (sb - sa)
    raise ValueError(screen)

p = root / 'system/scenes/section-zero/b001-005.json'
d = json.load(open(p))
found = {}
def walk(o):
    if isinstance(o, dict):
        if o.get('id') in ('b8-google', 'b8-crt-diagram', 'b8-crt-step'):
            assert o['id'] not in found
            found[o['id']] = o
        for v in o.values():
            walk(v)
    elif isinstance(o, list):
        for v in o:
            walk(v)
walk(d['nodes'])
assert set(found) == {'b8-google', 'b8-crt-diagram', 'b8-crt-step'}, found.keys()

def shift_keys(keys, shift_screen):
    return [[round(local_of(screen_of(t) + shift_screen), 9), v] for t, v in keys]

g = found['b8-google']['tracks']
print('old google opacity', g['opacity'], 'screen',
      [round(screen_of(t), 4) for t, _ in g['opacity']])
print('old google revealDown', g['revealDown'], 'screen',
      [round(screen_of(t), 4) for t, _ in g['revealDown']])
assert g['opacity'][-1][1] == 1 and g['revealDown'][-1][1] == 1
gshift = 30.945 - screen_of(g['opacity'][-1][0])
g['opacity'] = shift_keys(g['opacity'], gshift)
g['revealDown'] = shift_keys(g['revealDown'], gshift)
print('google shift_screen', round(gshift, 6))
print('new google opacity', g['opacity'], 'screen',
      [round(screen_of(t), 4) for t, _ in g['opacity']])
print('new google revealDown', g['revealDown'], 'screen',
      [round(screen_of(t), 4) for t, _ in g['revealDown']])

c = found['b8-crt-diagram']['tracks']
s = found['b8-crt-step']['tracks']
print('old crt-diagram opacity', c['opacity'], 'screen',
      [round(screen_of(t), 4) for t, _ in c['opacity']])
print('old crt-step opacity tail', s['opacity'][-2:])
assert c['opacity'][-1][1] == 0 and s['opacity'][-1][1] == 0
assert [t for t, _ in c['opacity']] == [t for t, _ in s['opacity'][-2:]]
cshift = 30.400 - screen_of(c['opacity'][-1][0])
c['opacity'] = shift_keys(c['opacity'], cshift)
s['opacity'] = s['opacity'][:-2] + shift_keys(s['opacity'][-2:], cshift)
print('crt shift_screen', round(cshift, 6))
print('new crt-diagram opacity', c['opacity'], 'screen',
      [round(screen_of(t), 4) for t, _ in c['opacity']])
print('new crt-step opacity tail', s['opacity'][-2:], 'screen',
      [round(screen_of(t), 4) for t, _ in s['opacity'][-2:]])

p.write_text(json.dumps(d, indent=1, ensure_ascii=False) + '\n')
print('edited', p)
