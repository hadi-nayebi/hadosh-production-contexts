"""The one borrowed yacht and its invariant pale idea step, through every view."""
from space09 import *

def bind():
    objs=bpy.data.objects
    base=objs['Boat • continuous base']
    tip=anchor('Boat • continuous tip',offset,'03 • Carry one idea',base)
    tip['concept']='boat'
    tip['meaning_vector']=tuple(offset)

    def follow(target, first, last):
        c=base.constraints.new('COPY_LOCATION')
        c.name='Follow '+target.name
        c.target=target
        c.owner_space=c.target_space='WORLD'
        keys(c,'influence',[(first,0.),(last,1.)])

    # Blend only when the two bearings agree, or travel to the same hub
    # and on to the destination. Each later constraint covers the last.
    follow(objs['Mean | Spanish'],12,13)
    follow(hub,55.49,56.79)
    follow(objs['Mean | English'],56.79,58.86)
    follow(objs['Calculate • base'],59.1,60.4)
    follow(objs['Return to the model'],66.64,67.22)
    follow(objs['Mean | French'],73.25,73.98)
    follow(hub,81.88,83.61)
    follow(objs['Mean | English'],83.61,86.57)

    # A smaller pin remains attached when the drawing is too small to read.
    anchor_env=fade(16.14,17.32,58.87,59.89,.88)+fade(71.92,72.30,86.93,87.9,.9)
    pin=dot('Boat • idea pin','03 • Carry one idea',tip,zero,pale,.225)
    exposed(pin,anchor_env)
    # Carry the same hull back through the hub under the paper. The pin
    # takes over before the drawing could obscure the French label.
    hull_env=(fade(3.72,4.17,16.46,17.48)+fade(59.07,60.11,71.94,72.31)
              +fade(86.45,87.97,93,94))
    hull=vessel('traveller',tip,117,46,hull_env,'03 • Carry one idea')
    size(hull,[(3.6,72),(4.27,129),(5.2,124),(7.02,98),(9.7,117),
               (10.16,138),(10.79,118),(16.5,118),(59,119),(68,119),
               (70,101),(73,101),(86,128)])
    keys(hull,'location',[(16.5,(0,46,3)),(59,(0,48,3)),
                           (67.18,(0,48,3)),(67.94,(0,56,3)),(68.72,(0,48,3)),
                           (73,(0,48,3)),(86,(0,54,3))])
    # Use one mesh pair. Alter line weight during subtraction without
    # moving either end of the vector. Never paint a second result above it.
    for part,mult in [('shaft',1.),('head',2.8)]:
        ob=objs['Carry · '+part]
        exposed(ob,fade(2.45,2.98,16.78,17.88)+fade(55.06,56.13,74.25,75.07)
                +fade(82.03,82.94,86.52,87.26))
        for t,w in [(55,.09),(61,.09),(63.77,.129),(65.18,.129),(66.3,.096),(86,.068)]:
            for j in [0,1]:
                ob.scale[j]=w*mult
                ob.keyframe_insert(data_path='scale',index=j,frame=frame(t))
        if part=='head':
            # Base mesh is one unit high, with its tip at local z=1.
            for t,h in [(16.8,.065*3.9),(55,.41),(63.76,.49),(65.21,.49),(66.3,.41)]:
                key(ob,'location',t,offset-norm(offset)*h)
                ob.scale.z=h
                ob.keyframe_insert(data_path='scale',index=2,frame=frame(t))
        else:
            for t,h in [(16.8,.065*3.9),(55,.41),(63.76,.49),(65.21,.49),(66.3,.41)]:
                ob.scale.z=offset.length-.92*h
                ob.keyframe_insert(data_path='scale',index=2,frame=frame(t))
