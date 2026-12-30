"""Concept Space · camera and lens, on the chapter clock."""
import bpy
from struct import pack,unpack
import json
from pathlib import Path

from types import SimpleNamespace
from mathutils import Vector as V
from .path import follow, expand, fly
from .edit import apply, capture

SOURCE = Path(__file__).resolve().with_name('rail.json')


def _curve(action,path,index,rows):
    fc=action.fcurves.new(path,index=index)
    points=fc.keyframe_points
    points.add(len(rows))
    for i,(k,row) in enumerate(zip(points,rows)):
        t,v,mode=row[:3]
        if mode=='L' and i and i+1<len(rows):
            stored=unpack('f',pack('f',t))[0]
            a,b=rows[i-1],rows[i+1]
            # Transport to the nearest representable time on the full clock.
            # Steep fractional linear moves otherwise show float32 drift.
            v += (stored-t)*.5*((b[1]-v)/(b[0]-t)+(v-a[1])/(t-a[0]))
        k.co=(t,v)
        k.interpolation='LINEAR' if mode=='L' else 'BEZIER'
        if len(row)==7:
            _,_,_,l,dl,r,dr=row
            k.handle_left_type=k.handle_right_type='FREE'
            k.handle_left=(t-l,v+dl)
            k.handle_right=(t+r,v+dr)
        else:
            k.handle_left_type=k.handle_right_type='AUTO_CLAMPED'
    fc.update()
    return fc


class Rail:
    def __init__(self,spec):
        self.channels={key:list(rows) for key,rows in spec['framing'].items()}
        self.previous=None

    def last_position(self):
        return V(tuple(self.channels['location.'+str(i)][-1][1] for i in range(3)))

    def last_rotation(self):
        return self.previous.copy()

    def add(self,f,p,q,lens,x=0.,y=0.,mode='B'):
        if self.previous is not None and q.dot(self.previous)<0:
            q=q.copy()
            q.negate()
        self.previous=q.copy()
        for name,values in [('location',p),('rotation_quaternion',q),
                            ('lens',[lens]),('shift_x',[x]),('shift_y',[y])]:
            for i,v in enumerate(values):
                a=self.channels.setdefault(name+'.'+str(i),[])
                if a and a[-1][0]>=f:
                    raise ValueError((name,i,a[-1][0],f))
                a.append([f,v,mode])


def compile_rail(spec,houseboat_tip=None):
    from motion import HOUSEBOAT, LOCAL, COMMON, HOUSE, RADIUS, copy_progress
    delta=V(HOUSEBOAT if houseboat_tip is None else houseboat_tip)-V(LOCAL)
    if not delta.length:
        raise ValueError('A zero houseboat step cannot establish house')
    axis=delta.normalized().normalized()
    world=SimpleNamespace(local=V(LOCAL),bearing=V(spec['boat_bearing']).normalized(),
                          common=V(COMMON),house_axis=axis,step=delta.length,radius=RADIUS,
                          house=V(HOUSE) if houseboat_tip is None else V(COMMON)+axis*RADIUS,
                          progress=copy_progress)
    rail=Rail(spec)
    follow(rail,spec['fleet'],world)
    expand(rail,spec['sweep'],world)
    fly(rail,spec['surface'],world)
    return rail.channels


def _motion(owner):
    action=bpy.data.actions.new(owner.name+' • movement')
    owner.animation_data_create().action=action
    return action



def build(scene,source=SOURCE,*,houseboat_tip=None,edits=()):
    """Install a single native optical path on the supplied empty stage."""
    spec=json.loads(Path(source).read_text())
    if bpy.data.cameras:
        raise ValueError('Install the chapter camera only once, on an empty stage.')
    body=bpy.data.cameras.new('Optics • Concept Space')
    body.sensor_fit='HORIZONTAL'
    body.sensor_width=spec['sensor']
    body.clip_start,body.clip_end=spec['clip']
    body.dof.use_dof=False
    cam=bpy.data.objects.new('Camera • Concept Space',body)
    cam.rotation_mode='QUATERNION'
    target=bpy.data.objects.new('Aim • local map',None)
    target.empty_display_type='PLAIN_AXES'
    target.empty_display_size=.015
    scene.collection.objects.link(cam)
    scene.collection.objects.link(target)
    scene.camera=cam
    tr=cam.constraints.new('TRACK_TO')
    tr.name='Map bearing'
    tr.track_axis='TRACK_NEGATIVE_Z'
    tr.up_axis='UP_Y'
    tr.target=target
    rail=_motion(cam)
    aim=_motion(target)
    optics=_motion(body)
    for name,rows in compile_rail(spec,houseboat_tip).items():
        path,index=name.rsplit('.',1)
        action=rail
        if path.startswith('aim.'):
            action=aim
            path=path[4:]
        elif path=='tracking':
            path=tr.path_from_id('influence')
        elif path in ('lens','shift_x','shift_y'):
            action=optics
        _curve(action,path,int(index),rows)
    apply(cam,edits)
    scene.frame_set(scene.frame_current)
    return cam
