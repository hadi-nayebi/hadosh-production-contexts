import sys; sys.path[:0]=['../../kit','../../unit3-build']
import arrow_layer as AL, check_screen_floors as C
ap=AL.plan_layer('../../unit3-build/spec-chunk-0001-0842')
for p in ap['arrows']:
    n=p['names']
    print(n['head'],C.classify(n['head']), n['shaft'],C.classify(n['shaft']))
    h=C.head_from_verts(AL.head_mesh(p)[0],n['head']); print(' head tip',[round(x,4) for x in h['tip']],'base pts',len(h['base_points']))
    l=C.line_from_mesh(AL.shaft_mesh(p)[0],n['shaft']); print(' line path',l['path'],'sec',len(l['section']))
