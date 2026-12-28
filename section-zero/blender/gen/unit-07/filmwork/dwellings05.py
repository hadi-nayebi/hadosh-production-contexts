"""One Blender vocabulary bank for the linked approach and word map.

To rebuild from the filmwork directory into a new file, run
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P dwellings05.py -- sources/new-dwellings.blend
The output opens on the gallery camera. The production scenes append its editable
curves to the same Home rig, maintaining the original emission material, colors,
and sizes. All silhouettes have a local baseline of 0. Front is +Z, up is +Y.
"""
from pathlib import Path
from math import sin, cos, pi
import sys, hashlib
import bpy
WORDS=('castle','cave','palace','hut','fortress','villa','cottage','cabin','mansion','bungalow','townhouse','high-rise')
ENVELOPES=((76,63),(76,50),(76,61),(65,50),(76,39),(75,48),(66,53),(68,49),(76,55),(72,39),(55,60),(44,66))
PARTS=('rim','line','detail','gold')
RADII=dict(zip(PARTS,(1.12,.82,.685,.98)))
P=Path(__file__).resolve().parent
def name(w,k):return 'Dwelling | '+w+' | '+k
def install(words=WORDS, source=None):
    """Take the four local spline parts for each word from the shared bank."""
    words=tuple(words)
    assert len(words)==len(WORDS) and set(words)==set(WORDS)
    f=Path(source) if source else P/'sources/dwellings05.blend'
    names=[name(w,k) for w in words for k in PARTS]
    with bpy.data.libraries.load(str(f),link=False) as (a,d):
        assert set(names)<=set(a.curves)
        d.curves=names[:]
    data={name(c["headword"],c["stroke"]):c for c in d.curves}
    for i,w in enumerate(words):
        for k in PARTS:
            o=bpy.data.objects[f'Home {i:02d} | {k}']
            old=o.data; mat=old.materials[0]
            c=data[name(w,k)]
            assert c['headword']==w and c['stroke']==k and len(c.splines)>0
            c.materials.clear();c.materials.append(mat)
            o.data=c
            o['headword']=w
            o['stroke']=k
    bpy.context.scene['dwellings_source_sha256']=hashlib.sha256(f.read_bytes()).hexdigest()
    bpy.context.view_layer.update()

def geometry(word):
    strokes={k:[] for k in PARTS}
    def draw(k,*coords,z=16):
        seq=[]
        for item in coords:
            if len(item)==2:item=(*item,z)
            assert len(item)==3 and abs(item[2])<=17.5
            seq.append(item)
        assert len(seq)>1 and not any(a==b for a,b in zip(seq,seq[1:]))
        strokes[k].append(seq)
    def r(*args,**kwargs):draw('rim',*args,**kwargs)
    def l(*args,**kwargs):draw('line',*args,**kwargs)
    def d(*args,**kwargs):draw('detail',*args,**kwargs)
    def g(*args,**kwargs):draw('gold',*args,**kwargs)
    def rect(x,y,w,h,pen=g,z=16):
        pen((x-w/2,y),(x+w/2,y),(x+w/2,y+h),(x-w/2,y+h),(x-w/2,y),z=z)
    def arch(x,y,w,h,pen=g,z=16):
        rad=w/2
        pen((x-rad,y),*((x-rad*cos(i*pi/10),y+h-rad+rad*sin(i*pi/10))for i in range(11)),(x+rad,y),z=z)
    def span(x,y,z=16,back=-14,pen=l):
        pen((x,y,z),(x,y,back))
    def side(x,y,base=0,z=16,back=-14,pen=l):
        pen((x,base,z),(x,base,back),(x,y,back),(x,y,z))
    def cypress(x,h):
        l((x,0),(x,7),(x-3,11),(x-2,h*.71),(x,h),(x+2,h*.71),(x+3,11),(x,7),z=7)
    def roof(x,y,w,h,z=16,back=-14):
        r((x-w/2,y),(x,y+h),(x+w/2,y),z=z)
        span(x,y+h,z,back);span(x+w/2,y,z,back)
        l((x,y+h,back),(x+w/2,y,back))
    if word=='castle':
        # A high roofed keep between two crenellated towers. The lower gate
        # recedes behind their front walls and the cross slit stays dark.
        r((-34,0),(34,0))
        for x in (-26,26):
            r((x-8,0),(x-8,32),(x-10,35),(x-10,43),(x-6,43),(x-6,38),
              (x-2,38),(x-2,43),(x+2,43),(x+2,38),(x+6,38),(x+6,43),
              (x+10,43),(x+10,35),(x+8,32),(x+8,0))
            l((x-8,32),(x+8,32))
            g((x,16),(x,25))
            span(x+10,43,16,-6)
            d((x+10,43,-6),(x+10,35,-6),(x+8,32,-6),(x+8,0,-6),(x+8,0,16))
        r((-18,24),(-11,24),(-11,39),(-13,39),(0,56),(13,39),(11,39),(11,24),(18,24),z=9)
        l((-11,39),(11,39),z=9)
        d((11,39,9),(11,39,-8),(11,24,-8),(11,24,9))
        d((-11,24),(11,24),z=9)
        g((0,29),(0,34),z=9)
        g((0,55),(0,61),(10,59),(0,57),z=9)
        arch(0,0,15,17,z=9)
        for x in (-2.5,2.5): d((x,0),(x,13),z=9)
    elif word=='cave':
        # Rock shelf, jagged outer ribs, irregular opening. A tiny fire on
        # the ground at the mouth distinguishes a shelter from a mountain.
        r((-36,0),(-34,10),(-29,16),(-28,26),(-19,38),(-10,39),(-4,46),
          (9,47),(16,42),(24,40),(29,30),(29,23),(35,16),(36,0),(21,0))
        r((-36,0),(-20,0),(-19,11),(-14,22),(-5,28),(8,27),(17,20),(20,12),(21,0))
        l((-28,26),(-18,29),(-10,39))
        l((9,47),(7,39),(15,32),(24,33),(24,40))
        d((15,32),(12,25))
        l((-34,10),(-27,11),(-23,18),(-28,26))
        d((-27,11),(-24,2))
        l((35,16),(26,17),(29,23))
        d((26,17),(25,7),(31,0))
        l((-20,0,16),(-13,0,3),(-11,10,0),(-6,18,0),(4,21,0),(12,17,0),(17,0,3),(21,0,16))
        d((-14,22,16),(-6,18,0));d((8,27,16),(4,21,0))
        d((29,30,16),(28,24,-6),(30,4,-8),(36,0,16))
        d((9,47,16),(7,43,-9),(19,36,-10),(28,24,-6))
        g((-7,1),(7,1),z=11)
        g((-3,3),(-6,7),(-3,6),(0,15),(2,8),(5,10),(5,6),(3,3),z=11)
    elif word=='palace':
        # Raised central drum and cupola, covered galleries and a portico.
        r((-36,0),(36,0))
        for s in (-1,1):
            r((s*35,0),(s*35,23),(s*34,26),(s*15,26),(s*15,33),(s*12,33),z=10)
            l((s*15,24),(s*35,24),z=10)
            l((s*15,0),(s*15,26),z=10)
            for x in (20,29):arch(s*x,4,5,13,z=10)
        r((-12,33),(-12,40),*((-12*cos(i*pi/16),40+13*sin(i*pi/16)) for i in range(1,17)),
          (12,33),(-12,33),z=10)
        l((-12,40),(12,40),z=10)
        d(*((-5*cos(i*pi/12),40+13*sin(i*pi/12)) for i in range(13)),z=10)
        g((0,53),(0,59),z=10)
        for sign in (-1,1):
            l((sign*31,26),(sign*31,38),z=10)
            g((sign*31,38),(sign*23,36),(sign*31,34),z=10)
        r((-17,22),(0,31),(17,22),(-17,22))
        l((-15,18),(15,18))
        for x in (-13,-6,6,13):g((x,4),(x,18))
        l((-17,4),(17,4))
        side(35,23,z=10);span(34,26,z=10)
        d((15,33,10),(15,33,-9),(15,26,-9))
    elif word=='hut':
        # Pointed thatch built around a pair of crossed poles.
        r((-30,21),(-21,28),(-8,37),(0,42),(9,36),(21,29),(30,21),
          (19,19),(0,18),(-19,19),(-30,21))
        r((-22,19),(-21,3),(-10,0),(10,0),(21,3),(22,19))
        g((-6,0),(-6,14),(6,14),(6,0))
        for x in (-14,14):l((x,2),(x,18))
        for x in (-17,-8,8,17):d((x,21),(.28*x,36),z=15)
        l((-4,48),(4,40));l((4,48),(-4,40))
        d((22,19,16),(21,21,-4),(0,42,-4),(0,42,16))
        d((21,3,16),(19,5,-4),(21,21,-4))
    elif word=='fortress':
        # Low, heavy, battered walls. No roof or residential turrets.
        r((-36,0),(-30,23),(-32,26),(-32,35),(-25,35),(-25,29),(-19,29),(-19,35),
          (-11,35),(-11,29),(-5,29),(-5,35),(5,35),(5,29),(11,29),(11,35),(19,35),
          (19,29),(25,29),(25,35),(32,35),(32,26),(30,23),(36,0),(-36,0))
        l((-30,23),(30,23))
        for x in (-20,20):g((x,9),(x,16))
        arch(0,0,15,15)
        d((-2,1),(-2,13));d((2,1),(2,13))
        l((32,35,16),(32,35,-11),(32,26,-11),(30,23,-11),(36,0,-11),(36,0,16))
        span(30,23,back=-11)
        d((-30,6),(-10,6));d((10,6),(30,6))
    elif word=='villa':
        # Tiled roof, open arched loggia and cypress.
        r((-34,0),(27,0),(27,20),(0,20),(0,34),(-29,34),(-29,0),z=12)
        r((-33,34),(-22,43),(-9,43),(4,34),z=12)
        l((0,29),(18,29),(31,20),(27,20),z=12)
        l((0,0),(0,20),z=12)
        for x in (-21,-9):rect(x,19,6,8,z=12)
        for x in (-21,-9,7,19):arch(x,0,8,13,z=12)
        side(27,20,z=12)
        span(-9,43,z=12);span(4,34,z=12)
        d((-9,43,-14),(4,34,-14),(4,29,-14))
        cypress(33.25,40)
    elif word=='cottage':
        r((-27,0),(27,0),(27,26),(-27,26),(-27,0))
        roof(0,26,62,23)
        g((-21,33),(-21,47),(-14,47),(-14,39))
        d((-22,48),(-13,48))
        arch(0,0,10,18)
        for x in (-17,17):
            rect(x,7,9,10)
            d((x,7),(x,17));d((x-4,12),(x+4,12))
        l(*((4*cos(i*pi/8),35+4*sin(i*pi/8)) for i in range(17)))
        side(27,26)
    elif word=='cabin':
        r((-27,0),(27,0),(27,26),(-27,26),(-27,0))
        roof(0,26,65,19)
        for y in (5,11,17,23):
            l((-31,y),(-23,y))
            l((23,y),(31,y))
            d((27,y,16),(27,y,-14))
        rect(-12,0,11,20)
        rect(11,7,14,11)
        g((11,7),(11,18))
        d((4,13),(18,13))
        r((14,37),(14,46),(22,46),(22,32))
        side(27,26)
        d((-10,32),(10,32))
        d((-6,5),(23,5));d((-6,12),(3,12));d((-6,20),(23,20))
        d((-23,5),(-18,5));d((-23,12),(-18,12));d((-23,20),(-18,20))
    elif word=='mansion':
        # Staggered gables and two wings flank a tall entrance.
        r((-8.94,42),(-28,42),(-36,31),(-36,0),(36,0),(36,31),(28,42),(8.94,42))
        r((-13,0),(-13,37),(0,53),(13,37),(13,0))
        l(*((2.4*cos(i*pi/8),43+2.4*sin(i*pi/8)) for i in range(17)))
        l((-36,31),(-13,31));l((13,31),(36,31))
        l((-13,37),(13,37))
        for x in (-25,25):
            rect(x,5,9,8);rect(x,19,9,8)
        arch(0,3,11,17);rect(0,24,8,7)
        l((-9,3),(9,3))
        d((0,53,16),(0,53,1),(13,37,1),(13,37,16))
        side(36,31);span(28,42)
        l((28,42,-14),(36,31,-14))
    elif word=='bungalow':
        r((-30,0),(30,0),(30,23),(-30,23),(-30,0))
        r((-34,23),(-18,35),(18,35),(34,23))
        l((-33,18),(33,18))
        for x in (-24,24):l((x,0),(x,18))
        rect(0,0,9,14)
        for x in (-15,15):rect(x,6,9,7)
        span(18,35);span(34,23)
        l((18,35,-14),(34,23,-14))
        side(30,23)
        d((-27,3),(27,3))
    elif word=='townhouse':
        for x in (-12,12):
            r((x-12,0),(x+12,0),(x+12,48),(x-12,48),(x-12,0))
            l((x-12,48),(x-8,55),(x+8,55),(x+12,48))
            rect(x-4,4,7,13);rect(x+5,7,5,9)
            for y in (23,37):rect(x,y,11,7)
            d((x-9,4),(x,4))
        l((-26,48),(26,48))
        side(24,48);span(20,55)
        l((20,55,-14),(24,48,-14))
    elif word=='high-rise':
        r((-17,0),(17,0),(17,49),(11,49),(11,60),(-11,60),(-11,49),(-17,49),(-17,0))
        l((-11,49),(11,49))
        l((6,60),(6,64))
        g((-6,55),(6,55))
        for y in (14,22,30,38,46):
            for x in (-8,8):g((x-4,y),(x+4,y))
        rect(0,0,10,8)
        side(17,49);span(11,60)
        l((11,60,-14),(11,49,-14),(17,49,-14))
        d((11,49,16),(11,49,-14))
        for y in (14,30,46):d((17,y,16),(17,y,-14))
    else:raise KeyError(word)
    return strokes

def build(out):
    from mathutils import Vector
    import math
    if out.exists():raise FileExistsError(out)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    sc=bpy.context.scene
    sc.name='Word gallery • Twelve dwellings'
    sc.render.engine='CYCLES';sc.cycles.samples=3;sc.cycles.use_denoising=False
    sc.render.resolution_x=1280;sc.render.resolution_y=720;sc.render.resolution_percentage=100
    sc.render.dither_intensity=0;sc.render.image_settings.color_mode='RGB'
    sc.render.image_settings.file_format='PNG';sc.view_settings.view_transform='Standard'
    world=bpy.data.worlds.new('Night');world.use_nodes=True;sc.world=world
    world.node_tree.nodes['Background'].inputs[0].default_value=(.004,.024,.036,1.)
    world.cycles.sampling_method='NONE'
    with bpy.data.libraries.load(str(P/'sources/fleet06.blend'),link=False) as (a,data):
        data.materials=['Glass • object emission']
    mat=data.materials[0]
    colors=((.22,.761,.533,1),(.188,.552,.578,1),(.06,.287,.361,1),(1.,.694,.309,1))
    parts=[]
    for i,w in enumerate(WORDS):
        col=bpy.data.collections.new(w)
        sc.collection.children.link(col)
        root=bpy.data.objects.new(w,None);col.objects.link(root)
        strokes=geometry(w)
        root.location=((i%4-1.5)*136, (1-i//4)*100-ENVELOPES[i][1]*.5,0)
        lo=Vector((100.,)*3);hi=-lo
        for k,color in zip(PARTS,colors):
            c=bpy.data.curves.new(name(w,k),'CURVE')
            c.dimensions='3D'; c.resolution_u=1; c.bevel_depth=RADII[k]; c.bevel_resolution=0
            c.use_fill_caps=True; c['headword']=w;c['stroke']=k
            c.materials.append(mat)
            for stroke in strokes[k]:
                sp=c.splines.new('POLY')
                sp.points.add(len(stroke)-1)
                sp.points.foreach_set('co',[v for pt in stroke for v in (*pt,1.)])
            ob=bpy.data.objects.new(name(w,k),c)
            col.objects.link(ob)
            ob.parent=root;ob.visible_shadow=False;ob.color=color
            parts.append(ob)
        bpy.context.view_layer.update()
        for ob in parts[-4:]:
            for b in ob.bound_box:
                for j in range(3):lo[j]=min(lo[j],b[j]);hi[j]=max(hi[j],b[j])
        print('ART',i,w,tuple(round(x,3)for x in lo),tuple(round(x,3) for x in hi))
        assert lo[0]>=-ENVELOPES[i][0]*.5 and hi[0]<=ENVELOPES[i][0]*.5
        assert lo[1]>=-1.5 and hi[1]<=ENVELOPES[i][1]
        assert lo[2]>=-19 and hi[2]<=19
    cam=bpy.data.cameras.new('Proof lens');cam.type='ORTHO';cam.ortho_scale=543
    ob=bpy.data.objects.new('Gallery camera',cam);ob.data.clip_end=5000
    ob.location=(0,0,1200);sc.collection.objects.link(ob);sc.camera=ob
    for scr in bpy.data.screens:
        for area in scr.areas:
            if area.type=='VIEW_3D':
                area.spaces.active.region_3d.view_perspective='CAMERA'
                area.spaces.active.overlay.show_overlays=False
    bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)

if __name__=='__main__':
    build(Path(sys.argv[sys.argv.index('--')+1]).resolve())
