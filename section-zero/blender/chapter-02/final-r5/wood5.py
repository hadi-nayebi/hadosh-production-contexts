"""Chapter 2. Reuse three native specimens at the material-group reveal.

Install on the R4 clock, before remapping chapter time. All planes and
meshes are world objects viewed through the existing perspective camera.
"""
from math import radians
from mathutils import Vector, Matrix, Quaternion
import bpy
from animate import channel, visible, vector


def install(s):
    def frame(t):
        return round(30 * t) + 1

    f0 = s.frame_current
    camera = s.camera
    assert camera.data.type == 'PERSP' and s.render.resolution_x == 1280
    color = {
        'wood': ((1., .631, .312), (.58,.238,.060), (.28,.093,.032),
                 (.90,.491,.168), (.121,.054,.018), (.99,.685,.277)),
        'stone': ((.65,.87,1.), (.315,.444,.546), (.142,.209,.288),
                  (.526,.664,.756), (.112,.177,.239), (.667,.776,.854)),
        'brick': ((1.,.422,.315), (.53,.103,.052), (.26,.048,.029),
                  (.80,.239,.134), (.147,.029,.017), (.96,.413,.273))
    }
    cream = (1.,.933,.699)
    first = frame(237.58)
    last = frame(238.14)
    plans = [
        ('wood',823,111,1.56,frame(227.24),frame(237.45),11),
        ('stone',731,99,1.34,first,last,2),
        ('brick',918,99,1.34,first+8,last,2)
    ]
    for tag, x, y, size, start, end, fade in plans:
        s.frame_set((start+end)//2)
        pose = camera.matrix_world.normalized()
        hub = s.objects['arrow/home.cabin/shaft'].matrix_world.translation
        depth = -(pose.inverted() @ hub).z * .81
        pixel = depth * camera.data.sensor_width / (1280 * camera.data.lens)
        assert depth > 0

        def point(u,v):
            return pose @ Vector(((u-640+1280*camera.data.shift_x)*pixel,
                                  (360-v+1280*camera.data.shift_y)*pixel,
                                  -depth))

        def make(part, rgb=None, alpha=1.):
            src = s.objects['Sample | '+tag+' | '+part]
            data = src.data
            if part == 'label':
                # The earlier label is editable separately from this reveal.
                data = data.copy()
                data.name = 'Evidence • '+tag
                data.size = 45*pixel
                data.body = tag
            obj = bpy.data.objects.new('Evidence | '+tag+' | '+part, data)
            src.users_collection[0].objects.link(obj)
            if data is None:
                return obj
            if part != 'label':
                obj.parent = pivot
                assert data is src.data
            visible(obj, [(start,end)])
            obj.color = (*rgb, alpha)
            channel(obj,'color',3,[(start,0.),(start+fade,alpha),
                                   (end-fade,alpha),(end,0.)])
            return obj

        pivot = make('equal volume')
        pivot.location = point(x,y)
        pivot.rotation_mode = 'QUATERNION'
        view = (pose.translation-pivot.location).normalized()
        right = (pose.to_3x3() @ Vector((0,1,0))).cross(view).normalized()
        face = Matrix((right,view.cross(right),view)).transposed().to_quaternion()
        frames = [start,start+fade,(start+end)//2,end-fade,end]
        poses = []
        for f in frames:
            u = (f-start)/(end-start)
            yaw = -22.-u*13. if tag=='wood' else -25.-u*6.
            poses.append(face @ Quaternion((1,0,0),radians(18.+u*2.)) @
                         Quaternion((0,1,0),radians(yaw)))
        vector(pivot,'rotation_quaternion',frames,poses)
        vector(pivot,'scale',frames,[(pixel*size*factor,)*3
                                    for factor in (.88,1.,1.,1.,.95)])
        label, *faces = color[tag]
        for part, rgb in zip(('broad','end','upper','texture','light'),faces):
            make(part,rgb)
        make('outline',cream)
        if tag != 'wood':
            make('recess',(.026,.039,.056),.61)
            make('mortar',cream,.91)
            word = make('label',label)
            word.rotation_mode='QUATERNION'
            word.rotation_quaternion = pose.to_quaternion()
            word.location = point(x,169)
    s.frame_set(f0)
