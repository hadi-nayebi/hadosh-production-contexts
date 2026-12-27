#!/usr/bin/env python3
"""U6-land: window render + splice + verify for Unit 6 v5b (B15 House mean landing fix).
  python3 u6land_splice.py window FIRST LAST     -> prints K1 K2 (frames K1..K2-1 to render)
  python3 u6land_splice.py splice CLIP K1 K2     -> deliver/Unit-06-Ravi-v5b.mp4 + verify (full decode)
Original deliver/Unit-06-Ravi-v5.mp4 is never written."""
import sys, json, tempfile
from pathlib import Path
R = Path.home() / 'workspace/projects/section-zero-blender'
sys.path.insert(0, str(R / 'tools'))
import fastedit as fe
ORIG = R / 'unit6-ravi-v2/deliver/Unit-06-Ravi-v5.mp4'
DEST = R / 'unit6-ravi-v2/deliver/Unit-06-Ravi-v5b.mp4'
cmd = sys.argv[1]
if cmd == 'window':
    k1, k2, n = fe.window(ORIG, int(sys.argv[2]), int(sys.argv[3])); print(k1, k2, n)
elif cmd == 'splice':
    clip, k1, k2 = Path(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
    assert not DEST.exists(), ('refusing overwrite', DEST)
    n = fe.nframes(ORIG); assert n == 2346
    assert fe.nframes(clip) == k2 - k1, (fe.nframes(clip), k2 - k1)
    with tempfile.TemporaryDirectory(dir='/tmp') as tmp:
        fe.splice(ORIG, clip, k1, k2, n, DEST, tmp)
    rep = fe.verify(ORIG, DEST, k1, k2, full=True)
    rep.update(window=[k1, k2 - 1], dest=str(DEST))
    (R / 'unit6-ravi-v2/v5-prep/atomic/reports/U6land-splice.json').write_text(json.dumps(rep, indent=1))
    print('SPLICE VERIFY', json.dumps(rep)); sys.exit(0 if rep['ok'] else 1)
