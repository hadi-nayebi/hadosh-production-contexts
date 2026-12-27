import bpy,sys,os
sys.path.insert(0,os.path.join(os.getcwd(),'project'))
import light
sc=bpy.context.scene; r=light.Renderer(sc)
for f in [int(x) for x in sys.argv[sys.argv.index('--')+1:]]:
    sc.frame_set(f); buf=r.render()
    open(f'labels2/f{f}.rgb','wb').write(buf); print('wrote',f)
r.close()
