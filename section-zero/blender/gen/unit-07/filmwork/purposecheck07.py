"""Check what the word 'transport' is pointing to on the actual film clock."""
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector as V
from persistent07 import center, line_gap


def inspect_purpose(scene):
    saved=scene.frame_current
    o=scene.objects
    def project(p):
        q=world_to_camera_view(scene,scene.camera,p)
        return V((1280*q.x,720*(1-q.y)))
    def xy(name):
        return project(o[name].matrix_world.translation)
    def bounds(name):
        text=o['Type | intro '+name]
        assert not text.hide_render and text.color[3]>.5,(scene.frame_current,name)
        corners=[project(text.matrix_world@V(p)) for p in text.bound_box]
        x,y=zip(*corners)
        return min(x),max(x),min(y),max(y)
    nearest=[]
    clearance=[]
    try:
        # Settled copy through the size, age and speed reveal.
        for f in range(2134,2242):
            scene.frame_set(f)
            box=bounds('transport')
            p=center(box)
            origin=xy('Hub | common')
            own=xy('Carried tip | transport')
            wood=xy('Carried tip | wood')
            house=xy('Hub | house map')
            nearest.append((min((wood-p).length,(house-p).length)-(own-p).length,f))
            clearance.append((min(line_gap(origin,x,box) for x in (own,wood,house)),f))
            for other in ('sport','patrol'):
                x0,x1,y0,y1=bounds(other)
                assert max(box[0]-x1,x0-box[1],box[2]-y1,y0-box[3])>5,(f,other,box)
    finally:
        scene.frame_set(saved)
    print('PURPOSE07 nearest advantage',min(nearest),'shaft clearance',min(clearance),flush=True)
    assert min(nearest)[0]>5,('transport nearer to a different tip',min(nearest))
    assert min(clearance)[0]>3,('shaft touching transport',min(clearance))
    return min(nearest),min(clearance)
