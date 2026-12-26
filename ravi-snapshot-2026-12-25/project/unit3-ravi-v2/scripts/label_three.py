"""Hadi 04:44: ONE frame, three label groups: Oswald caps now (~16 px), Oswald caps x1.5 (~24 px), Unit 2 style lowercase Lora Bold at Unit 2's plaque size (world ink scale 0.225, Unit 2 'Ink | canoe.002')."""
import bpy, sys
out = sys.argv[sys.argv.index('--')+1]
BIG = ['Word | galleon','Word | yacht','Word | runabout','Tag | RECENT']
LORA = {'Word | coracle':'Ink | CORACLE','Word | trireme':'Ink | TRIREME','Word | speedboat':'Ink | SPEEDBOAT'}
for n in BIG:
    o=bpy.data.objects[n]; o.delta_scale=tuple(v*1.5 for v in o.delta_scale); print('BIG',n)
lora=bpy.data.fonts['Lora Bold']; sc=bpy.context.scene; sc.frame_set(2700)
for root,ink in LORA.items():
    o=bpy.data.objects.get(ink)
    if o is None: o=[c for c in bpy.data.objects[root].children if c.type=='FONT'][0]
    ws=o.matrix_world.to_scale()[0]; f=0.225/ws
    o.data.font=lora; o.data.body=o.data.body.lower(); o.delta_scale=tuple(v*f for v in o.delta_scale)
    print('LORA',root,o.name,o.data.body,'factor',round(f,3))
bpy.ops.wm.save_as_mainfile(filepath=out, copy=True)
