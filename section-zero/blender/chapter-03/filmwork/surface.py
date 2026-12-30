"""Chapter 3 • carry the straight English bearing through its first tangent map.

The linked rod is unchanged. The local deformable occurrence is built from
that same section with the 191-cut native rig used by the inherited hero.
"""
import bpy
import bmesh
from mathutils import Vector as V
import space09 as S
import hubgrid

GROUP = "13 • First crossing"
Z = V((0,0,1))
PLANE = 31.98
OFFSET = .155

def seconds(f):
    return (f-1)/30

def curve_weight(z,lower,upper):
    """Return the transverse displacement and its derivative in world units."""
    if z <= lower or z >= upper:
        return 0.,0.
    u = (z-lower)/(upper-lower)
    return OFFSET*16*u*u*(1-u)**2, OFFSET*32*u*(1-u)*(1-2*u)/(upper-lower)

def refine(source,owner):
    mesh = source.copy()
    mesh.name = "Boat | transported shaft"
    bm = bmesh.new()
    bm.from_mesh(mesh)
    edges = [e for e in bm.edges if abs(e.verts[0].co.z-e.verts[1].co.z)>.92]
    assert edges, "Shared profile needs a longitudinal edge"
    bmesh.ops.subdivide_edges(bm,edges=edges,cuts=191,use_grid_fill=True)
    bm.to_mesh(mesh)
    bm.free()
    # Place more rings where the crossing happens. Preserve the exact profile.
    for v in mesh.vertices:
        z = min(1.,max(0.,v.co.z))
        v.co.z = z*.65/.35 if z<.35 else .65+(z-.35)*.35/.65
    mesh.update()
    assert len(mesh.vertices)==193*(len(source.vertices)//2),len(mesh.vertices)
    owner.data = mesh
    owner["profile_source"] = source.name
    owner["rings"] = 193
    owner["continuity_id"] = "English/boat"

def deform(shaft,direction):
    shaft.shape_key_add(name="Straight view",from_mix=False)
    bend = shaft.shape_key_add(name="Reveal the local origins",from_mix=False)
    sx,sy,sz = shaft.scale
    normal = shaft.rotation_quaternion.inverted() @ direction
    normal.z = 0.
    normal.normalize()
    lower = PLANE-1.85
    upper = min(sz-.015,PLANE+.16)
    # Aim the circular profile along the tangent instead of shearing it.
    for point in bend.data:
        x,y,z = point.co
        shift,slope = curve_weight(sz*z,lower,upper)
        tangent = (Z + slope*normal).normalized()
        section = Z.rotation_difference(tangent) @ V((x*sx,y*sy,0.))
        q = section + normal*shift + Z*(z*sz)
        point.co = q.x/sx,q.y/sy,q.z/sz
    for f,value in ((2820,0.), (2885,1.)):
        bend.value=value
        bend.keyframe_insert(data_path="value",frame=f)
    return bend

def build(data,traveller):
    O, B = data["O"], data["B"]
    axis = (B-O).normalized()
    # The visible section at the transfer owns the transverse dimensions.
    # Sample after the R8 camera and exposure controls have been promoted.
    saved = S.sc.frame_current
    S.sc.frame_set(2790)
    pair = []
    for part in ("shaft","head"):
        src = bpy.data.objects["Concept | boat · "+part]
        obj = S.obj("Crossing | boat · "+part,src.data,GROUP,S.hub)
        mat = src.matrix_world.copy()
        mat.translation -= O
        obj.matrix_basis = mat
        obj.color = tuple(src.color)
        obj["traveller"] = traveller.name
        if part=="shaft":
            refine(src.data,obj)
            deform(obj,data["d"].normalized())
        pair.append(obj)
    S.sc.frame_set(saved)
    shaft,head = pair
    assert ((head.matrix_basis @ Z)-(B-O)).length < .001, "Boat tip changed"
    for obj in pair:
        S.exposed(obj,[(seconds(f),a) for f,a in
                ((2790,0.),(2820,1.),(2850,.84),(2910,.38),(3100,.48),(3510,.48),(3540,0.))])
    # The local map is tangent to the sphere. Its parent remains planted
    # in the atlas and cannot rotate with the moving lens.
    plane = S.obj("Surface | tangent to boat",None,GROUP,S.hub,axis*PLANE)
    plane["stabilized_common_grid"] = True
    bpy.context.view_layer.update()
    grid = hubgrid.occurrence(S.sc,plane,1.11,dict(
        name="Inside boat",window=[2801,2980],open=26,exit=60,
        level=.28,z_axis=False,reason="First tangent crossing after the suffix moves"))
    plane.rotation_quaternion = shaft.rotation_quaternion.copy()
    family_clusters(data)
    return dict(plane=plane,grid=grid,shaft=shaft,head=head)

def family_clusters(data):
    """Reveal each physical family at its existing junction as the lens passes."""
    import bundles
    import fleet
    groups = (
        ("boat", bundles.FAMILY, 3114,3206),
        ("invention", "family:nouns/idea/invention",3220,3316),
        ("idea", "meaning:nouns/idea",3340,3436),
    )
    colors = ("#eaa86a","#76cbd9","#a790db","#6dd5ab","#f2d99e")
    orientation = bundles.basis()
    for name,node,start,end in groups:
        pivot = bpy.data.objects["Family | "+name]
        children = [k for k,r in bundles.N.items() if r["parent"]==node]
        if name=="boat":
            children = [k for k in children if k[5:] in data["tips"]]
            assert len(children)==13
        elif name=="invention":
            children = [k for k in children if k.startswith("word:") and k!="word:invention"]
        for i,key in enumerate(children):
            word=key.split(":")[-1].split("/")[-1]
            hero=word in {"canoe","kayak","boat","invention","design"}
            tip = V(bundles.local(key)-bundles.local(node)).normalized()
            # Same local headings and physical identities, scaled to fit
            # each close-up. Keep either side of the focus line visible.
            length = .71 + .29*(i%5)/4
            if name=="idea":
                length *= .93
            tip = orientation @ (tip*length)
            color = (fleet.SPEC["id_colors"][word] if name=="boat" else
                     "#ffcf88" if hero else colors[i%len(colors)])
            anchor = S.obj("Fork | "+name+" • "+word,None,GROUP,pivot)
            anchor["map_node"] = key
            anchor["junction"] = node
            pair = S.arrow("Fork | "+name+" • "+word,GROUP,anchor,S.zero,tip,color,
                           r=.0043 if hero else .0031,
                           h=.066 if hero else .049,w=.019 if hero else .0145)
            delay = min(10,i*2)
            a = start+delay
            enter = a+21
            leave = end-40
            # The fleet draws back into boat first. The shared white line
            # continues through the next junction even during the fade.
            S.size(anchor,[(seconds(a),.05),(seconds(enter),1.),
                           (seconds(leave),1.),(seconds(end-5),.27)])
            alpha = .86 if hero else .47
            fleet.envelope(pair,[(a,0),(enter,alpha),(leave,alpha),(end-6,0)])
