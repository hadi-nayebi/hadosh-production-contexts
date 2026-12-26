import bpy, json
sc=bpy.context.scene
p=sc.get('retime'); print('PREV_RETIME', p)
open('/tmp/u5v2/prev_retime.json','w').write(p or 'null')
del sc['retime']
