import bpy,sys,os,json,re
sys.path.insert(0,os.path.join(os.getcwd(),'project'))
OUT=os.environ['OUT']; os.makedirs(OUT,exist_ok=True)
sc=bpy.context.scene
if os.environ.get('EVAL'):
    names=[o.name for o in bpy.data.objects if re.match(r'(Head|Shaft|Pin|Nucleus|Arrow base \| Head) \| ',o.name)]
    ev={}
    for n in names:
        o=bpy.data.objects[n]; fcs=[fc for fc in o.animation_data.action.fcurves if fc.data_path=='color' and fc.array_index==3] if o.animation_data and o.animation_data.action else []
        if fcs: ev[n]=[round(fcs[0].evaluate(f),6) for f in range(1,3096)]
    json.dump(ev,open(OUT+'/alpha-eval.json','w'))
import light
r=light.Renderer(sc)
for f in [int(x) for x in sys.argv[sys.argv.index('--')+1:]]:
    sc.frame_set(f); open(f'{OUT}/f{f}.rgb','wb').write(r.render()); print('wrote',f)
r.close()
