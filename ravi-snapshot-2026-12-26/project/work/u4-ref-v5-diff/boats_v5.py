"""Measure boats_map rows on the v5 dump with the accepted U4-RIG-FILLS method (boats_map_u4.measure), unchanged code;
DUMP points at symlinks v5 -> v3 names (geometry from geom-v3: same meshes)."""
import sys, json
P='/home/hatch/workspace/projects/section-zero-blender/'
sys.path.insert(0, P+'unit4-build')
import boats_map_u4 as m
spec = {b['boat']: b for b in json.load(open(P+'unit4-build/spec/boats_map.json'))['boats']}
res = {}
for lab, d in (('v3', P+'unit4-build/dump'), ('v5', P+'work/u4-ref-v5-diff/v5-as-v3')):
    m.DUMP = d
    hub, rows = m.measure()
    res[lab] = rows
for b in sorted(res['v5']):
    a, c, s = res['v3'][b], res['v5'][b], spec.get(b, {})
    print('%-10s v3 %9.4f %.5f | v5 %9.4f %.5f spread %.2e plateau %d | spec %9.4f %.5f | v5-spec %+.4f deg %+.5f u' % (
        b, a['angle_deg'], a['length'], c['angle_deg'], c['length'], c['az_spread'], c['length_plateau_frames'],
        s.get('angle_deg', float('nan')), s.get('length', float('nan')),
        c['angle_deg'] - s.get('angle_deg', float('nan')), c['length'] - s.get('length', float('nan'))))
json.dump(res, open(P+'work/u4-ref-v5-diff/boats-v3-v5.json','w'), indent=1)
print('BOATS OK')
