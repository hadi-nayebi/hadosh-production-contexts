"""Run in Blender on Unit 4. Check the fourth coordinate and its departure."""
import bpy
from mathutils import Vector
s=bpy.context.scene
assert s['unit']==4 and s.frame_end==1908
W,H=s.render.resolution_x,s.render.resolution_y
O=s.objects
slot=O['B046 | A fourth value']
rack=O['Coordinate register']
plate=O['Coordinate ink']
question=next(o for o in slot.children if o.type=='FONT' and o.data.body=='?')
words=[o for o in rack.children_recursive if o.type=='FONT']
pins=[o for o in s.objects if o.name.startswith('Map pin | ')]
assert len(pins)==13
tracked=[rack,slot,plate]+[o for o in rack.children_recursive if o.type=='CURVE']+words+pins
def bounds(o):
    m=VP @ o.matrix_world
    ps=[m @ Vector((*v,1)) for v in o.bound_box]
    if any(p.w<=s.camera.data.clip_start for p in ps):return None
    xx=[W*.5*(1+p.x/p.w) for p in ps]
    yy=[H*.5*(1-p.y/p.w) for p in ps]
    return min(xx),min(yy),max(xx),max(yy)
def onscreen(b):
    return b and 0<=b[0] and b[2]<=W and 0<=b[1] and b[3]<=H
def status(b):
    if onscreen(b):return 2
    if not b or b[2]<0 or b[0]>W or b[3]<0 or b[1]>H:return 0
    return 1
def freeze(o):
    return tuple(x for row in o.matrix_world for x in row)
history={o.name:[] for o in (plate,question)}
maxdrift=0.
for f in range(1597,1850):
    s.frame_set(f)
    cam=s.camera
    VP=cam.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(),x=W,y=H)@cam.matrix_world.normalized().inverted()
    b=bounds(plate)
    q=bounds(question)
    if f==1597:
        orig={o:freeze(o) for o in tracked}
        q0=q
        b0=b
    if f<=1848:
        for o in tracked:
            drift=max(abs(x-y) for x,y in zip(freeze(o),orig[o]))
            maxdrift=max(maxdrift,drift)
            assert drift<.00001 and not o.hide_render,(f,o.name,drift)
    for o,c in [(plate,b),(question,q)]:
        h=history[o.name]
        if f<=1848:
            st=status(c)
            if not h or st!=h[-1][1]:
                if h:assert st<h[-1][1],(f,o.name,h)
                h.append((f,st))
    if f<=1788:
        assert onscreen(b) and onscreen(q)
        assert min(b[0],W-b[2],b[1],H-b[3])>12
        assert min(q[0]-b[0],b[2]-q[2],q[1]-b[1],b[3]-q[3])>6
        assert max(abs(x-y) for x,y in zip(b+q,b0+q0))<.01
        boxes=sorted((bounds(o),o.name) for o in words)
        assert [o.data.body for o in sorted(words,key=lambda x:bounds(x)[0])]==['SIZE',',','HISTORY',',','SPEED',',','?']
        assert min(bb[0]-aa[2] for (aa,_),(bb,_) in zip(boxes,boxes[1:]))>=3
        if f==1597:print('Projected text boxes',boxes)
    if f in (1597,1700,1746,1768,1788,1796,1804,1812,1820,1830,1840,1848):
        print(f,'plate',b,'question',q)
assert history[question.name][-1][1]==history[plate.name][-1][1]==0
print('All four values held f1597–1788, world positions fixed through f1848, 13 pins tracked. Maximum matrix change',maxdrift)
print('Screen coverage 2 full, 1 partial, 0 clear',history)
