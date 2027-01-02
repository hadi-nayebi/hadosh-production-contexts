"""Boat discoveries. Apply once to the retimed Chapter 2 scene."""
from math import radians
import bpy
import numpy as np
from animate import channel, visible, vector
from clock3 import map_time, x as clock_source, y as clock_scene

# Each copy, its dotted guide, its local step, and the new word use a
# single clock. Anchor coordinates refer to original frames and new seconds.
FLIGHTS = {
    'sport': [(7170,234.9),(7202,238.73),(7223,239.94),
              (7267,242.14),(7278,242.58),(7294,242.94),(7310,248.25)],
    'transport': [(7218,238.5),(7226,243.53),(7243,245.15),
                  (7287,247.34),(7292,247.55),(7311,248.45)]
}
TINTS = {'house':(1.,.70,.16), 'patrol':(.30,.655,1.),
         'sport':(.31,1.,.47), 'transport':(1.,.285,.61)}
PARTS = ('rim','line','gold','detail')


def _retime(o, anchors):
    """Warp only this source's action, leaving composition and rig intact."""
    pairs = [(7070,None), *anchors, (7330,None)]
    old = map_time(np.array([x for x,_ in pairs],float))
    new = np.array([1+30*t if t is not None else f for f,(_,t) in zip(old,pairs)])
    assert np.all(np.diff(old)>0) and np.all(np.diff(new)>0)
    action = o.animation_data.action
    assert action.users == 1
    for c in action.fcurves:
        pts=c.keyframe_points
        if not pts or pts[-1].co.x<old[0] or pts[0].co.x>old[-1]:
            continue
        a=np.empty((len(pts),2),np.float32)
        for attr in ('co','handle_left','handle_right'):
            pts.foreach_get(attr,a.ravel())
            use=(a[:,0]>old[0]) & (a[:,0]<old[-1])
            raw=np.interp(a[use,0], clock_scene, clock_source)
            a[use,0]=np.interp(raw,[p[0] for p in pairs],new)
            pts.foreach_set(attr,a.ravel())
        c.update()


def _colors(s):
    # Keep the original transition into the purpose axes and brightness cues.
    for n,kind,group in [
        (0,'transport',('longship','galleon','carrack','trireme')),
        (1,'sport',('kayak','canoe','coracle','runabout','speedboat'))]:
        txt=s.objects['Use '+str(n)]
        assert txt.data.body==kind
        txt.color[:3]=TINTS[kind]
        for boat in group:
            for p in ('shaft','head'):
                o=s.objects['arrow/boat.'+boat+'/'+p]
                for c in o.animation_data.action.fcurves:
                    if c.data_path!='color' or c.array_index==3:
                        continue
                    change=TINTS[kind][c.array_index]-c.evaluate(4000)
                    for key in c.keyframe_points:
                        if key.co.x<=3480:continue
                        u=min(1.,(key.co.x-3480)/191.)
                        key.co.y+=change*(u*u*(3-2*u))
                    c.update()


def _mount(s,name,x,y,a,b):
    """Camera-space drawing support. Compensate for focal length on the rig."""
    m=bpy.data.objects.new('Recall mount | '+name,None)
    bpy.data.collections['Controls'].objects.link(m)
    m.parent=s.camera
    m.empty_display_size=2
    depth=.053
    lens=s.camera.data.animation_data.action.fcurves.find('lens')
    times=list(range(a,b,4))+[b]
    scale=[depth*s.camera.data.sensor_width/(1280*lens.evaluate(f)) for f in times]
    vector(m,'scale',times,[(v,v,v) for v in scale])
    vector(m,'location',times,[((x-640)*v,(360-y)*v,-depth) for v in scale])
    return m


def _expose(o,a,b):
    visible(o,[(a,b)])
    rows=[]
    for f,alpha in ((a,0.),(a+11,1.),(b-12,1.),(b,0.)):
        rows.append((f,alpha,f-3.5,alpha,f+3.5,alpha))
    channel(o,'color',3,rows)


def _text(s,m,word,color,size,baseline,a,b):
    src=s.objects['Type | cutter hull']
    data=src.data.copy()
    data.name='Returning boat • '+word
    data.body=word
    data.align_y='TOP_BASELINE'
    data.size=size
    obj=bpy.data.objects.new('Recall word | '+word,data)
    src.users_collection[0].objects.link(obj)
    obj.parent=m
    obj.color=(*color,0.)
    obj.location=(0,-baseline,0)
    obj['design']=data.name
    _expose(obj,a,b)


def _illustration(s,word,src,kind,start,end,x,y,scale,offset,pitch=-5):
    a,b=round(start*30)+1,round(end*30)+1
    m=_mount(s,word,x,y,a,b)
    turn=bpy.data.objects.new('Recall view | '+word,None)
    bpy.data.collections['Controls'].objects.link(turn)
    turn.parent=m
    turn.empty_display_size=1
    turn.scale=(scale,)*3
    turn.rotation_euler.x=radians(pitch)
    # Rotate the original wire drawing slightly to reveal the deck.
    channel(turn,'rotation_euler',1,[(a,radians(-4)),(b,radians(-10))])
    for part in PARTS:
        original=s.objects[src+part]
        obj=bpy.data.objects.new('Recall drawing | '+word+' • '+part,original.data)
        original.users_collection[0].objects.link(obj)
        obj.parent=turn
        obj['design']=original.data.name
        rgb={'rim':TINTS[kind], 'line':(.52,.81,.98),
             'detail':(.29,.61,.81), 'gold':(1.,.63,.23)}[part]
        obj.color=(*rgb,0.)
        _expose(obj,a,b)
    _text(s,m,word,TINTS[kind],48,offset,a+2,b)


def install(s):
    _colors(s)
    for kind,anchors in FLIGHTS.items():
        names=['Travel trace | '+kind,'Carried tip | '+kind,'Type | intro '+kind]
        names += ['arrow/'+k+'.'+kind+'/'+p for k in ('concept','step') for p in ('head','shaft')]
        for name in names:_retime(s.objects[name],anchors)
    # Keep the existing cutter pose and clear it before the paddling examples.
    for n in ['Fleet drawing | cutter','Type | cutter hull','Text position | cutter hull',
              *['cutter | '+p for p in PARTS]]:
        _retime(s.objects[n],[(7119,232.88),(7143,233.62),(7228,237.45),(7241,237.86)])
    _illustration(s,'houseboat','Illustration | houseboat 1455 ','house',
                  229.85,232.84,1064,187,1.72,129)
    a,b=round(230.25*30)+1,round(232.96*30)+1
    _text(s,_mount(s,'house',319,222,a,b),'house',TINTS['house'],55,14,a,b)
    _illustration(s,'kayak','Illustration | kayak 1140 ','sport',
                  237.95,243.05,1060,164,1.61,81,-12)
    _illustration(s,'canoe','Wire boat | canoe | ','sport',
                  238.59,243.12,1060,365,1.61,88,-12)
    _illustration(s,'carrack','Illustration | carrack 1084 ','transport',
                  243.30,248.83,217,218,1.93,136)
    bpy.context.view_layer.update()
