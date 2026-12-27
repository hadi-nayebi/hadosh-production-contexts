"""U3-C5-PHOTO-PREP probe: re-derive capture frame + drawn spans from v6 dump."""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'unit3-build'))
import check_photo_reexpose as cpr

frame, table = cpr.derive_capture_frame(os.path.join(ROOT, 'unit3-build/dump-gen/v6'))
print('derived capture frame', frame)
print('blade coverage', table)

h, mw, pres, idx = cpr.load_dump(os.path.join(ROOT, 'unit3-build/dump-gen/v6'))
for name in ('B033', 'Flash', 'B033 | Photograph', 'Photo | Full frame',
             'Photo | paper', 'Photo | rim'):
    print(name, 'drawn', cpr.drawn_span(h, mw, pres, idx, name) if name in idx else 'ABSENT')
pins = sorted(k for k in idx if k.startswith('Map pin | '))
print('map pins', len(pins), pins)
for p in pins:
    print(p, 'drawn', cpr.drawn_span(h, mw, pres, idx, p))
kids = [k for k in idx if k.startswith(('B033', 'Flash', 'Photo'))]
print('rig-ish keys', sorted(kids))
