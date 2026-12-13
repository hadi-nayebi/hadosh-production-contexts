"""Shared U1 set: the dusk model city, the month cube (2026) and its two companions.
Everything in metres; 1 token = one 1 cm tile."""
import sys, math; sys.path.insert(0,'/home/claude/q4/blender')
from world_city import *
from mathutils import Vector
import bpy, bpy_extras
s=SIDE['2026']; cx,cy=-300,350
DIR1=Vector((-0.55,-0.75,0.30)).normalized()
RIGHT=Vector((0.75,-0.55,0)).normalized()      # camera right on the ground
FWD=Vector((0.55,0.75,0)).normalized()         # away from camera on the ground
C2026=Vector((cx,cy,0))
C2024=C2026 - RIGHT*1500 - FWD*450             # left, a little nearer
CPUB =C2026 + RIGHT*2050 + FWD*500             # right, a little farther
SIDES={'2026':s,'2024':SIDE['2024'],'pub':SIDE['300T']}
H=(0.085,0.08,0.09)
def build(carve=True):
    reset()
    cv=[(C2024.x,C2024.y,SIDES['2024']/2+12),(CPUB.x,CPUB.y,SIDES['pub']/2+12)] if carve else ()
    city(clear=(cx,cy,s*0.72+60), extent=8000, core=(cx,cy), core_r=3200, carve=cv)
def resin(name,**k):
    d=dict(glow=0.08, edge=6.0, body=(0.45,0.10,0.005)); d.update(k); return token_resin(name, grain=6.0, **d)
def light():
    sun(elev=12, azim=-58, energy=1.6, angle=1.5, col=(1.0,0.82,0.62))
    sky(top=(0.02,0.025,0.04),horizon=H,strength=1.0)
def end_camera(overscan=1.0):
    tgt=Vector((cx,cy,s*0.60)); cam=camera(tgt+DIR1*5600,tgt,lens=38/overscan,clip=60000); return cam
def project(points, w, h):
    bpy.context.view_layer.update(); sc=bpy.context.scene; cam=sc.camera; out={}
    for k,p in points.items():
        co=bpy_extras.object_utils.world_to_camera_view(sc,cam,Vector(p)); out[k]=[round(co.x*w,1),round((1-co.y)*h,1),round(co.z,1)]
    return out
