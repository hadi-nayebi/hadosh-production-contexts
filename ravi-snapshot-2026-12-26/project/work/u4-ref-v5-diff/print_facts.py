"""Print every derived number REF-V5-DIFF.md quotes, read from the stored data files (prose binding log)."""
import json, math
P='/home/hatch/workspace/projects/section-zero-blender/'
r=json.load(open(P+'unit4-build/ref-v5-diff.json')); pg=json.load(open(P+'work/u4-ref-v5-diff/probe-groups.json'))
b=json.load(open(P+'work/u4-ref-v5-diff/boats-v3-v5.json'))
h5=json.load(open(P+'unit4-build/dump-v5/v5.json'))
print('dump v5 frames', h5['n_frames'], 'keys', len(h5['keys']), 'channels', len(h5['channels']), 'seconds', h5['seconds'])
c=r['counts']; print('counts', c)
for s in ('canoe','kayak','speedboat','houseboat','hovercraft','cutter'):
    print('rotation %s %+.2f deg' % (s, b['v5'][s]['angle_deg']-b['v3'][s]['angle_deg']))
ph=pg['photo']; print('photo v5 t', ph['v5']['719']['t'], 'scale', ph['v5']['719']['scale'][0], 'cam_dist', ph['v5']['719']['cam_dist'], '| v3 cam_dist', ph['v3']['719']['cam_dist'])
g=pg['grid_glow_ch1']; print('glow v5 hold', g['v5']['1000'], 'v3 f540', g['v3']['540'])
gr=pg['grid']['B037 | Parallel to size']; print('grid v5 alpha f520', gr['v5']['520']['col'][3], 'f548', gr['v5']['548']['col'][3])
print('no-grid span f548-1801 frames', 1801-548, 'seconds %.0f' % ((1801-548)/30))
for k in r['groups']:
    for f,m in k['measured_families'].items():
        if f in ('Map pin | *','Word | *'): print('family', f, 'max_t', m['max_t'])
print('FACTS OK')
same=[s for s in b['v5'] if abs(b['v5'][s]['angle_deg']-b['v3'][s]['angle_deg'])<1e-6 and abs(b['v5'][s]['length']-b['v3'][s]['length'])<1e-6]
print('boats unmoved v3==v5', len(same), sorted(same))
print('FACTS2 OK')
