"""J07 standalone probes on the saved v5 scene (used only if the in-bake probe step did not finish).
  blender -b Direction-06-Ravi-v5.blend -t 2 -P probe_u6v5.py -- PREPDIR
Grid-on / grid-off single frames; grid luminance delta, edge band (outer 3 px) max. Writes probe-u6v5-log.json.
"""
import sys, os, json, time
from pathlib import Path
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/origin-grid/prep')
import bpy
import numpy as np
import grid_prep as gp
t0 = time.time()
PREP = Path(sys.argv[sys.argv.index('--') + 1])
sc = bpy.context.scene
PROBES = [int(x) for x in os.environ.get('PROBES', '1,555,640,2290,2346').split(',')]
shots = gp.Shots(sc); G = gp.grid_objs(); probes = {}
print('GRID OBJS', len(G), flush=True)
for f in PROBES:
    gp.set_hidden(G, True); base = gp.lum(shots.img(f))
    gp.set_hidden(G, False); img = shots.img(f, PREP / ('probe-f%04d.png' % f)); full = gp.lum(img)
    d = np.clip(full - base, 0, None) * 255. if full.max() <= 1.01 else np.clip(full - base, 0, None)
    band = np.concatenate([d[:3].ravel(), d[-3:].ravel(), d[:, :3].ravel(), d[:, -3:].ravel()])
    probes[f] = dict(grid_max=float(d.max()), grid_p99=float(np.percentile(d[d > 1], 99)) if (d > 1).any() else 0.,
                     lit_px_over2=int((d > 2).sum()), edge_band_max=float(band.max()))
    print('PROBE', f, probes[f], round(time.time() - t0, 1), flush=True)
shots.close()
(PREP / 'probe-u6v5-log.json').write_text(json.dumps(dict(blend=bpy.data.filepath, probes=probes,
                                                           secs=round(time.time() - t0, 1)), indent=1))
print('PROBES DONE', round(time.time() - t0, 1), flush=True)
