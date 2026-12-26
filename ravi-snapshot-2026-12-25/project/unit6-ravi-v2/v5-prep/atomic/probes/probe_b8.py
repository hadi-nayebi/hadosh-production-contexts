import sys, os, re, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import b_u6_bpy as g, b_u6_core as K
fr = g.frames(); C, Q, F = g.cam(fr)
pat = re.compile(r'^(houseboat|cutter|carrack|kayak|liner) \| (\w+)$')
out = {}
for o in g.bpy.data.objects:
    if not pat.match(o.name): continue
    o2, t = g.track(o.name, fr)
    vis = np.asarray(t['vis'], bool); a = t['color'][:, 3]
    d = K.depth(C, Q, np.asarray(t['location'], float))
    bad = vis & (np.abs(d - 1.4) > 1e-3)
    idx = np.flatnonzero(bad)
    out[o.name] = dict(parent=o.parent.name if o.parent else None, constraints=[c.type for c in o.constraints],
        drivers=bool(o.animation_data and o.animation_data.drivers), vis_frames=int(vis.sum()),
        vis_spans=K.spans(vis), bad_frames=int(bad.sum()),
        bad_examples=[(int(fr[i]), round(float(d[i]), 4), round(float(a[i]), 5)) for i in idx[:6]],
        bad_alpha_max=float(a[bad].max()) if bad.any() else None,
        depth_vis_range=[float(d[vis].min()), float(d[vis].max())] if vis.any() else None)
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'probe_b8.json'), 'w'), indent=1, default=str)
for k, v in sorted(out.items()):
    if v['bad_frames']: print('BAD', k, json.dumps(v, default=str))
print('PROBE DONE', len(out), 'objects', sum(1 for v in out.values() if v['bad_frames']), 'with bad frames')
