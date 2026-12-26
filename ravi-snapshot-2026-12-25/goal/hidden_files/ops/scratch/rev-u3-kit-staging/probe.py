import sys, os
S=os.path.expanduser('~/workspace/projects/section-zero-blender/unit3-build/kit-staging'); sys.path.insert(0,S)
import arrow_seat as A, leader_rig as L
res=[]
def case(name, cond): res.append((name,cond)); print(('PASS ' if cond else 'FAIL ')+name)
# H1: kept overlap shrink (INVENTORY-GEN keep list: canoe/kayak x0.904, houseboat/speedboat x0.612, world overlap)
for f in (0.904, 0.612):
    hl,hb=A.standard_head(0.018)
    hl2,hb2=hl*f,hb*f
    rec={'id':'speedboat head','shaft_d':0.018,'head_len':hl2,'head_base_d':hb2,'surface_z':0.086,'axis_z':0.086+hb2/2}
    p=A.check_arrow(rec)
    case('H1 kept overlap shrink x%.3g seated head accepted or declarable (got %s)'%(f,p), p==[])
    try:
        A.plan_arrow({'id':'x','shaft_d':0.018,'surface_z':0.086,'head':'standard','overlap_factor':f})
        case('H1 plan_arrow has an overlap factor input', False)  # accepted silently, factor ignored?
    except Exception as e:
        case('H1 plan_arrow refuses/handles overlap factor: %s'%e, False)
# H2: leader world radius never judged: check_leader_obj has no world-radius evidence
good={'name':'B035 | Copper line','parent':'Tether.A | B035 | Copper line','constraints':[{'type':'STRETCH_TO','target':'Tether.B | B035 | Copper line','volume':'NO_VOLUME','rest_length':1.0}],
      'fcurves':['["sz_fade"]'],'visible_shadow':False,'mesh_axis':'Y','mesh_len':1.0}
bad=dict(good, parent_world_scale=[0.3,0.3,1.7], world_radius=0.0015, mesh_radius=0.05)
case('H2 leader under scaled parent (world radius 0.0015 vs 0.005, mesh radius 0.05) fails', L.check_leader_obj(bad)!=[])
track=[{'f':f,'end':[0,0,0],'attach':[0,0,0],'radius':0.0001} for f in range(10,21)]
case('H2 track with radius drift fails', L.check_leader_track(track,(10,20))!=[])
print('%d/%d PASS'%(sum(c for _,c in res),len(res)))
