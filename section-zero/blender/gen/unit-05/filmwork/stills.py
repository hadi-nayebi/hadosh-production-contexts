import bpy,sys,os,pathlib
p=pathlib.Path(__file__).resolve().parent
sc=bpy.context.scene;r=sc.render
r.resolution_percentage=int(os.getenv('RES','50'));sc.cycles.samples=int(os.getenv('SAMPLES','2'));r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB'
r.threads_mode='FIXED';r.threads=8
# Re-evaluate the linked emission material after each visibility change.
r.use_persistent_data=(int(sc['unit'])!=5)
args=sys.argv[sys.argv.index('--')+1:]
for f in map(int,args[1:]):
 if (p/args[0]/("%05d.png"%f)).exists():continue
 sc.frame_set(f);r.filepath=str(p/args[0]/('%05d.png'%f));bpy.ops.render.render(write_still=True);print('STILL',f,flush=True)
