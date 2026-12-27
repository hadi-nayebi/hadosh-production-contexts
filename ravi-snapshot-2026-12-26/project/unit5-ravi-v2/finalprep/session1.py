import bpy,sys,os,json
P='/home/hatch/workspace/projects/section-zero-blender/unit5-ravi-v2/'
sys.path.insert(0,P+'project')
# sig before
out={}
for a in bpy.data.actions:
    for fc in a.fcurves:
        out[f"{a.name}|{fc.data_path}[{fc.array_index}]"]=[[round(k.co.x,3),round(k.co.y,6)] for k in fc.keyframe_points]
json.dump(out,open(P+'finalprep/sig-before.json','w'))
print('SIG actions',len(bpy.data.actions),'curves',len(out),'objects',len(bpy.data.objects),'frames',bpy.context.scene.frame_start,bpy.context.scene.frame_end)
exec(compile(open(P+'finalprep/probe.py').read(),'probe.py','exec'))
import light
sc=bpy.context.scene
os.makedirs(P+'finalprep/before',exist_ok=True)
r=light.Renderer(sc); sc.frame_set(150); open(P+'finalprep/before/f150-oldprint.rgb','wb').write(r.render()); r.close(); print('wrote old150')
old=bpy.data.images['B033-exposure.png']
new=bpy.data.images.load(P+'photos/B033-exposure-v2.png',check_existing=False); new.pack()
old.user_remap(new); print('SWAPPED in memory',new.size[:])
r=light.Renderer(sc)
for f in (150,220,260,290):
    sc.frame_set(f); open(f'{P}finalprep/before/f{f}.rgb','wb').write(r.render()); print('wrote',f)
r.close()
