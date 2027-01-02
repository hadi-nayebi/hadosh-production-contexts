"""Check actual geometry after reopening, including hidden-map tips and profile sharing."""
import json,math,sys,bpy
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import families,context_maps
s=bpy.context.scene
out={'comparisons':families.audit(s),'interior':[]}
s.frame_set(9467)
shared=set()
for i,rows in enumerate(context_maps.sectors,1):
    words=[];angles=[];gaps=[]
    for word,angle,reach,depth,side in rows:
        key=f'Interior {i} | {word} · '
        h=s.objects[key+'head'];rod=s.objects[key+'shaft']
        shared.add(h.data.as_pointer())
        assert h.parent==rod.parent and not h.hide_render and not rod.hide_render
        b=rod.data.splines[0].bezier_points
        v=(b[-1].co-b[-2].co).normalized()
        u=(b[1].co-b[0].co).normalized()
        angles.append(math.degrees(u.angle(v)))
        gaps.append((rod.matrix_world@b[-1].co-h.matrix_world.translation).length)
        assert v.dot(h.rotation_quaternion@Vector((0,0,1)))>.9999
        if side:
            name=h['reference']
            label=s.objects['Text | Inside '+name]
            tag=s.objects['Tag | Inside '+name]
            assert label.data.body==word and not label.hide_render and label.color[3]>.9
            assert (h.matrix_world@Vector((0,0,1))-tag.matrix_world.translation).length<.000003
            words.append(word)
    assert len(words)==3 and len(rows)==13 and min(angles)>68 and max(angles)<112 and max(gaps)<.000003
    out['interior'].append(dict(count=len(rows),labeled=words,angles=angles,max_gap=max(gaps)))
assert len(shared)==1
assert shared=={o.data.as_pointer() for o in s.objects if o.get('family_word') and o.type=='MESH' and o.name.endswith('· head')}
assert len([o for o in s.objects if o.name.startswith('Type | score ') and o.data.size>1.2])==12
Path(sys.argv[sys.argv.index('--')+1]).write_text(json.dumps(out,indent=2))
print('PASS 91 bearings, 31 focal and contextual names, 12 scores')
