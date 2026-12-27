import json, sys, math
sys.path.insert(0, 'kit')
import sparse_keys as S
for u, frames in ((2, 2748), (3, 4084)):
    r = json.load(open(f'unit{u}-build/spec/camera.json'))['rig']
    bad = 0
    for f in range(1, frames + 1):
        d = S.eval_fcurve(r['dolly_keys'], f)
        a = S.eval_fcurve(r['aim_remap_keys'], d)
        if not (math.isfinite(d) and math.isfinite(a)):
            bad += 1
    print(f'unit{u} frames {frames} non-finite dolly/aim {bad}')
