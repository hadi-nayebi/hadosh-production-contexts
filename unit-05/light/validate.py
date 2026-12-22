"""Validate the Unit 5 CPU pass. Run with Blender in background factory mode."""
from pathlib import Path
import sys
import numpy as np
import bpy
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R))
import light

bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.resolution_percentage=100
s.render.resolution_x=1280
s.render.resolution_y=720
def obj(name,data):
    o=bpy.data.objects.new(name,data)
    s.collection.objects.link(o)
    return o
c=s.camera=obj('Camera',bpy.data.cameras.new('Lens'))
c.data.sensor_width=36
c.data.lens=35
c.data.clip_start=.0003
c.location=(0,0,.1)
def quad(name,depth):
    m=bpy.data.meshes.new(name)
    m.from_pydata([(-.5,-.28125,0),(.5,-.28125,0),(.5,.28125,0),(-.5,.28125,0)],[],[(0,1,2,3)])
    m.update()
    q=obj(name,m)
    q.location=(0,0,.1-depth)
    q.scale=(depth*36/35,)*3
    q['flat']=True
    return q
def plate(name,depth):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    node=m.node_tree.nodes.new('ShaderNodeTexImage')
    node.name='Exposure'
    node.image=bpy.data.images.load(str(R/'assets'/name))
    node.image.pack()
    q=quad(name,depth)
    q.data.materials.append(m)
    q['plate']=True
    q.color=(1,1,1,1)
    data=np.empty(720*1280*4,dtype='f4')
    node.image.pixels.foreach_get(data)
    # These packed, byte-depth source PNGs read as sRGB values here.
    x=data.reshape(720,1280,4)[::-1,:,:3]
    return q,np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)
def update():
    bpy.context.view_layer.update()
def pixels(renderer):
    update()
    return np.frombuffer(renderer.render(),dtype=np.uint8).reshape(720,1280,3)
def srgb(values):
    return np.uint8(np.round(np.where(values<=.0031308,12.92*values,1.055*values**(1/2.4)-.055)*255))
def check(a,b):
    assert np.array_equal(a,b),f'{np.count_nonzero(a!=b)} channel differences'
q1,r1=plate('B033-exposure.png',.75)
q2,r2=plate('B040-exposure.png',.5)
update()
r=light.Renderer(s,[q2,q1])
check(pixels(r),srgb(r2))
q2.color[3]=0
check(pixels(r),srgb(r1))
q2.color[3]=.5
assert abs(pixels(r).astype('i4')-srgb(.5*(r1+r2))).max()<=1
q2.color[3]=1
q2.scale*=.5
partial=pixels(r)
check(partial[:120],srgb(r1[:120]))
q2.scale*=2
check(pixels(r),srgb(r2))
r.close()
print('Both full exposures exact. Overlap, zoom and return passed.')
# Check front faces, three-layer order independence and reprojection
# with micrometric transforms and animated color/alpha.
aa=quad('Slate',.032)
bb=quad('Turquoise',.029)
cc=quad('Cream',.027)
aa.color=(.02,.05,.10,1.)
bb.color=(.10,.8,.7,.55)
cc.color=(1.,.91,.71,.48)
bb.scale*=.32
cc.scale*=.12
cc.location.x=.00012
update()
r=light.Renderer(s,[aa,bb,cc])
a=pixels(r)
r2=light.Renderer(s,[cc,aa,bb])
check(a,pixels(r2))
r2.close()
bb.color[3]=0
assert not np.array_equal(a,pixels(r))
bb.color[3]=.55
check(a,pixels(r))
cc['bloom']=1.0
cc.update_tag()
assert np.any(pixels(r)>a)
cc['bloom']=0.0
cc.update_tag()
check(a,pixels(r))
cc.location.z=.1-.0004
cc.scale=(.00002,)*3
cc.rotation_euler.y=.5
cc.scale[0]=.0009
clip=pixels(r)
cc.color[3]=0
assert not np.array_equal(clip,pixels(r))
r.close()
print('Linear color, layer order, animated opacity, bloom and near clipping passed.')
