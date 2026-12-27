"""U34-APPLY2: one apply session per unit. args: -- <unit 3|4> <OUT.blend>
U4: FA-J28 v2 card lift (fix-lane-u34/fix_u4b.py, save removed) with continuity/scope proof, then fonts+border (fixes-u12/fix_u12.py).
U3: fonts+border only."""
import bpy, sys, json, math
P='/home/hatch/workspace/projects/section-zero-blender/'
argv=sys.argv[sys.argv.index('--')+1:]; UNIT=int(argv[0]); OUT=argv[1]
R={}
if UNIT==4:
    w=bpy.data.objects['Word | speedboat']; sc=bpy.context.scene
    def samp():
        out=[]
        for f in range(1,421):
            sc.frame_set(f); out.append((tuple(w.delta_location), w.matrix_world.to_scale().x))
        return out
    before=samp()
    ks=[k.co[0] for c in w.animation_data.action.fcurves if c.data_path=='delta_location' for k in c.keyframe_points]
    R['J28_key_range']=[min(ks),max(ks)]
    # FA-J28 v3 (U34-APPLY2): fix_u4b's plateau starts at f10 but the word has no keys before f24, so constant
    # extrapolation lifted the card 0.117 u already at f1 = a jump at the U3->U4 join (U4 f1 = U3 last frame).
    # v3: remove the v1 bump, then key EVERY frame f1-330 = original + lift*L(f); L: 0 at f1, smoothstep to 1 by f40,
    # 1 through f240 (covers the settled defect window f57-217 at >= the verified plateau), smoothstep to 0 by f310.
    def ss(t):
        t=min(1,max(0,t)); return t*t*(3-2*t)
    def L(f):
        if f<=40: return ss((f-1)/39)
        if f<=240: return 1.0
        return 1-ss((f-240)/70)
    def bump(f,a,b):
        if f<=a or f>=b: return 0.0
        u=(f-a)/(b-a); return math.sin(math.pi*u)**2
    act=w.animation_data.action
    for idx,amp1,amp in ((2,0.11,0.30),(0,0.04,0.06)):
        c=act.fcurves.find('delta_location',index=idx); assert c,idx
        base={f:c.evaluate(f)-amp1*bump(f,24,260) for f in range(1,421)}
        for f in range(1,331):
            k=c.keyframe_points.insert(f, base[f]+amp*L(f), options={'REPLACE','FAST'}); k.interpolation='LINEAR'
        c.update()
        for f in range(331,421): assert abs(c.evaluate(f)-base[f]-amp1*bump(f,24,260))<1e-5,(idx,f)
    after=samp()
    dz=[after[i][0][2]-before[i][0][2] for i in range(420)]
    dx=[after[i][0][0]-before[i][0][0] for i in range(420)]
    changed=[i+1 for i in range(420) if abs(dz[i])>1e-6 or abs(dx[i])>1e-6]
    visible_changed=[i+1 for i in range(420) if (abs(dz[i])>1e-6 or abs(dx[i])>1e-6) and after[i][1]>1e-4]
    steps=[abs(after[i+1][0][2]-after[i][0][2]) for i in range(419)]
    stepsb=[abs(before[i+1][0][2]-before[i][0][2]) for i in range(419)]
    R['J28']=dict(changed_frames=[min(changed),max(changed)] if changed else None, visible_changed=[min(visible_changed),max(visible_changed)] if visible_changed else None,
        dz_max=round(max(dz),4), dz_at={f:round(dz[f-1],4) for f in (1,10,24,40,57,100,190,217,240,260,300,310,311)}, max_step_after=round(max(steps),4), max_step_before=round(max(stepsb),4),
        scale_at={f:round(after[f-1][1],4) for f in (1,10,23,24,30,57,300,301,400)})
    assert changed and min(changed)>=2 and max(changed)<=310, R['J28']
    assert abs(dz[0])<1e-6 and abs(dx[0])<1e-6, 'f1 join moved'
    assert max(steps)<=0.03, ('jump', R['J28'])
print('APPLYPRE'+json.dumps(R))
sys.argv=[sys.argv[0],'--',str(UNIT),OUT]
exec(compile(open(P+'fixes-u12/fix_u12.py').read(),'fix_u12.py','exec'),{'__file__':P+'fixes-u12/fix_u12.py','__name__':'__main__'})
