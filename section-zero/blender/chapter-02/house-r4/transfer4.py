"""One earlier boat, reconsidered. Apply after the native Chapter 2 clock edit."""
from math import radians

import bpy
from animate import channel, vector, visible


def install(s, offset=0.0):
    """Return a familiar canoe as a question, without an asserted vector match."""
    def tick(t):
        return round((t + offset) * 30) + 1

    a, b = tick(240.8), tick(245.95)
    move, reveal = tick(243.65), tick(244.10)
    wood = (1., .631, .312)
    white = (.87, .945, .99)

    def put(n, data=None, original=None, parent=None):
        ob = bpy.data.objects.new('Transfer | ' + n, data)
        col = original.users_collection[0] if original else bpy.data.collections['Controls']
        col.objects.link(ob)
        ob.parent = parent
        if data is not None:
            ob['design'] = data.name
        else:
            ob.empty_display_size = 1.
        return ob

    def expose(ob, start):
        visible(ob, [(start,b)])
        pts = [(start,0.), (start+11,1.), (b-10,1.), (b,0.)]
        channel(ob,'color',3,[(f,v,f-3,v,f+3,v) for f,v in pts])

    # Same memory grammar as the existing fleet callouts. Keep the object
    # in the free lower-left area as the camera and lens shift together.
    mount = put('memory',parent=s.camera)
    depth = .053
    cam = s.camera.data
    curves = cam.animation_data.action.fcurves
    times = list(range(a,b+1))
    loc, scales = [], []
    for f in times:
        def at(k):
            c = curves.find(k)
            return c.evaluate(f) if c else getattr(cam,k)
        px = depth*cam.sensor_width/(1280*at('lens'))
        loc.append(((276-640+1280*at('shift_x'))*px,
                    (360-460+1280*at('shift_y'))*px,-depth))
        scales.append((px,)*3)
    vector(mount,'scale',times,scales)
    vector(mount,'location',times,loc)

    turn = put('canoe view',parent=mount)
    turn.scale = (1.61,)*3
    turn.rotation_euler.x = radians(-12)
    channel(turn,'rotation_euler',1,[(a,radians(-4)),(b,radians(-13))])
    # All strokes are linked from the original asset, including the rim and oars.
    for part, start, end in (
        ('rim', (.31,1.,.47), wood),
        ('line', (.52,.81,.98), (1.,.81,.58)),
        ('detail', (.29,.61,.81), (.78,.43,.16)),
        ('gold', (1.,.63,.23), (1.,.63,.23)),
    ):
        src = s.objects['Wire boat | canoe | '+part]
        ob = put('canoe '+part,src.data,src,turn)
        ob.color = (*start,0.)
        expose(ob,a)
        for j in range(3):
            if start[j]!=end[j]:
                channel(ob,'color',j,[(move,start[j]),(reveal,end[j])])

    src = s.objects['Type | cutter hull']
    def word(body,rgb,first):
        data = src.data.copy()
        data.body = body
        data.name = 'Transfer • ' + body
        data.size = 44.
        data.align_x = 'LEFT'
        data.align_y = 'TOP_BASELINE'
        ob = put(body,data,src,mount)
        ob.color = (*rgb,0.)
        ob.location.y = -88.
        expose(ob,first)
        return ob

    boat = word('boat',white,a+4)
    # Leave a full interword gap even on the first frame of the new lettering.
    qualifier = word('wooden',wood,reveal-2)
    mark = word('?',white,reveal-2)
    bpy.context.view_layer.update()
    def bounds(ob):
        xs = [p[0] for p in ob.bound_box]
        return min(xs),max(xs)-min(xs)
    bx,bw = bounds(boat)
    qx,qw = bounds(qualifier)
    mx,mw = bounds(mark)
    left = -(qw+12+bw+3+mw)/2
    qualifier.location.x = left-qx
    mark.location.x = left+qw+12+bw+3-mx
    x0,x1 = -bw/2-bx,left+qw+12-bx
    channel(boat,'location',0,[(move,x0,move-5,x0,move+5,x0),
                               (reveal,x1,reveal-5,x1,reveal+5,x1)])
    bpy.context.view_layer.update()
