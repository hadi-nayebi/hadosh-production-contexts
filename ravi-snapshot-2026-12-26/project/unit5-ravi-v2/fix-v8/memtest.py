import bpy, resource, sys
print('RSS after load MB', resource.getrusage(resource.RUSAGE_SELF).ru_maxrss//1024, 'objects', len(bpy.data.objects))
sys.path.insert(0,'/tmp/u5')
exec(open('/tmp/u5/stage2a.py').read().split('# ---------------------------------------------------------------- FA-J3')[0])
print('RSS after helpers MB', resource.getrusage(resource.RUSAGE_SELF).ru_maxrss//1024)
sh=bpy.data.objects['Shaft | canoe']
for f in (1,1000,2000,3236): print(f, world_at(sh,f).translation[:])
print('RSS after world_at MB', resource.getrusage(resource.RUSAGE_SELF).ru_maxrss//1024)
