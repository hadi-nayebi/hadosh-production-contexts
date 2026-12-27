"""FA-J12 finish (measured, probe7): all 27 common shafts already sit with tail = Hub|common exactly
(loc = FAR_new, no parent, identity mpi, bbox z 0..1). check_scene's 6 remaining failures at f2220/2346
are invisible shafts (alpha 0, radius 0) whose head has moved to the house tip, so its farthest-from-head
cap is the far end, 0.853352 u from the hub. Fix in the scene, not the checker: on every frame where a
shaft is invisible (alpha<=0 or radius<=0) collapse its length to 0 as well, so nothing is drawn and
nothing stray is measured. Visible frames untouched. Also Hub|local := Step shaft tail (boatness tip,
0.0059 u from O) so that arrow's tail == its Hub exactly. Fcurve-only, no frame_set."""
import bpy, sys, time, json
t0=time.time(); OUT=sys.argv[sys.argv.index('--')+1]
sc=bpy.context.scene
names=['Shaft | '+k for k in ['canoe','kayak','longship','coracle','runabout','speedboat','galleon',
 'yacht','hovercraft','houseboat','cutter','carrack','trireme']]+['Mean • shaft','House mean • shaft']+['House %02d • shaft'%i for i in range(12)]
rep={}
for name in names:
    o=bpy.data.objects[name]; act=o.animation_data.action
    fc={(c.data_path,c.array_index):c for c in act.fcurves}
    a=fc.get(('color',3)); rx=fc.get(('scale',0)); rz=fc[('scale',2)]
    n=0
    for f in range(sc.frame_start,sc.frame_end+1):
        if (a and a.evaluate(f)<=0.0) or (rx and rx.evaluate(f)<=0.0):
            if abs(rz.evaluate(f))>0.0:
                k=rz.keyframe_points.insert(f,0.0,options={'FAST'}); k.interpolation='LINEAR'; n+=1
    rz.update(); rep[name]=n
step=bpy.data.objects['Step • original • shaft']; hub=bpy.data.objects['Hub | local']
old=[round(x,6) for x in hub.location]; hub.location=step.location
bpy.ops.wm.save_as_mainfile(filepath=OUT,compress=True,copy=False)
print('J12C DONE collapsed_keys',sum(rep.values()),'per_shaft',json.dumps(rep),
      'hub_local',old,'->',[round(x,6) for x in hub.location],'secs',round(time.time()-t0,1))
