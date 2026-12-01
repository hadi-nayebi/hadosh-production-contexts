import bpy,json
from pathlib import Path
font=bpy.data.fonts.load('/usr/share/fonts/opentype/urw-base35/URWBookman-Demi.otf')
Path('mesh').mkdir(exist_ok=True)
for item in json.load(open('qa/word-cues.json')):
 word=item['word']
 bpy.ops.object.text_add();o=bpy.context.object;o.data.body=word.upper();o.data.font=font;o.data.extrude=.083;o.data.bevel_depth=.012;o.data.bevel_resolution=2;o.data.resolution_u=9;bpy.ops.object.convert(target='MESH');m=o.data;m.calc_loop_triangles();json.dump({'v':[list(v.co) for v in m.vertices],'t':[list(t.vertices) for t in m.loop_triangles]},open('mesh/'+word+'.json','w'));bpy.data.objects.remove(o,do_unlink=True)
