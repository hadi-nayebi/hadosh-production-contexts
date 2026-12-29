"""The inward and outward views use one hierarchy, in the original survey.
Run after node motion.cjs. Native Blender 4.3.2. No handlers on reload.
"""
import sys, math, json, argparse
from pathlib import Path
import bpy
from mathutils import Matrix, Vector as V

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import tree_r3 as tr
import word_sphere as ws

BASIS=Matrix(((0,0,-1),(0,1,0),(1,0,0)))
K1,K2=150.,155.7
INSIDE=('wheel','canoe','kayak','engine')
def rotation(row):
    return (Matrix.Rotation(math.radians(-row[7]),3,'Y') @
            Matrix.Rotation(math.radians(-row[8]),3,'X') @
            Matrix.Rotation(math.radians(-row[9]),3,'Z'))

def animate(tree,frame,external=False):
    g=tree.graph
    primary=ws.physical_route(g,'boat')
    house=ws.physical_route(g,'house')
    assert primary[:4]==house[:4] and len(primary)==6
    rays={k:i for i,w in enumerate(INSIDE) for k in ws.physical_route(g,w) if k not in primary}
    def key(o,prop,pairs,index=-1):
        for t,v in pairs:
            if index<0:setattr(o,prop,v)
            else:getattr(o,prop)[index]=v
            o.keyframe_insert(data_path=prop,index=index,frame=frame(t))
    def window(o,a,b):
        for prop in ('hide_render','hide_viewport'):
            key(o,prop,[(a-1/30,True),(a,False),(b,True)])
    # Child joints are relative. A moving parent carries its entire subtree.
    # All five knots expand in register with the incoming cylindrical hero.
    for j,k in enumerate(primary[1:],1):
        pivot=tree.joints[k]
        length=V(tree.nodes[k]).length-V(tree.nodes[primary[j-1]]).length
        key(pivot,'location',[(K1,V((length,0,0))),(K2,pivot.location.copy())])
        if external:continue
        curve=tree.edges[k]
        curve.shape_key_add(name='Family projection')
        line=curve.shape_key_add(name='Along common direction')
        neck=length-(ws.head_scale(g,k)[1]*.84 if j==5 else 0.)
        for i,v in enumerate(line.data):v.co=V((neck*i/(len(line.data)-1),0,0))
        key(line,'value',[(K1,1.),(K2,0.)])
    for k,o in tree.elements():
        leaf=bool(o.get('pruned'))
        hero=k in primary and not leaf
        if hero and external:
            o.hide_viewport=o.hide_render=True
            continue
        if k=='origin':
            key(o,'scale',[(128,(.024,)*3),(150,(.034,)*3),(156,(.4,)*3)])
            continue
        n=g['nodes'][k]; depth=n['level']; role=n['trunk']
        paired=k in house and not leaf
        high=n.get('featured',False)
        early=role!='nouns' and not leaf and depth<=3
        close=k in rays and not leaf
        if hero:o.color=(1.92,2.06,2.22,1)
        elif paired:o.color=(.16,1.76,1.4,1.)
        elif close:o.color=(1.55,.99,.38,1.)
        # Distant tips remain faint throughout the inside view. The five
        # strongest role bundles emerge first. Secondary stems follow.
        a=(111.85 if role=='adjectives' else 116.1 if role=='verbs'
           else 121 if role in ('adverbs','pronouns') else 123.9)+.44*(depth-1)
        if leaf:a=143+.32*depth+.48*o.get('twig_order',0)
        elif hero:a=111.
        elif close:a=141.15+.22*rays[k]
        elif not early:a=140.2+.27*depth+(.67 if not high else 0.)
        window(o,a,176.2)
        if o.type=='CURVE':
            width=o.data.bevel_depth
            # Adaptive width keeps foreground stems from eclipsing the view
            # from less than one world unit behind the shared origin.
            inner=(.009 if depth==1 else .012 if depth==2 else .021 if depth==3 else .035)
            outer=width*(.57 if not leaf else .94)
            if hero:outer=.166
            if close or paired:outer*=1.34
            key(o.data,'bevel_depth',[(112,inner*.61),(139,inner),(149,inner),
                (151,inner*1.33),(155.7,outer)])
            if not hero:
                key(o.data,'bevel_factor_end',[(a,.0001),(a+1.17,1.)])
        else:
            a+=1.14
        full=.21 if leaf else .47 if high else .29
        if hero or paired:full=1.
        start=.10 if early else .035 if leaf else .16 if high else .07
        if hero:start=1.
        if close:start=.78
        if paired and not hero:start=.4
        seq=[(a,0.),(a+.65,start)]
        if early:seq.extend([(130,start),(143,.17)])
        if close:
            t=145.1+.66*rays[k]
            seq.extend([(t-.42,.38),(t,1.),(t+.52,1.),(t+1.16,.40)])
        seq.extend([(150.55,1. if hero else .12 if leaf else .35 if close else .22),
                    (155.9,full),(159.35,full),(161.4,1. if hero else .17 if high else .07)])
        if k in (g['index']['canoe'],g['index']['kayak']) and not leaf:
            seq.extend([(163.05,.3),(163.48,1.),(165.63,1.),(166.26,.3)])
        elif paired and not hero:seq.extend([(165.5,.25),(166.15,.93),(166.66,.93)])
        seq.extend([(168,full),(170,full if hero else full*.5),
                    (171.9,1. if hero else .105),(173.75,full),(176,full)])
        key(o,'color',seq,3)
    return primary

def proof(dest,samples=None):
    if dest.exists():raise FileExistsError(dest)
    if not bpy.app.background or bpy.data.filepath:raise RuntimeError('Start a fresh Blender process')
    bpy.ops.wm.read_factory_settings(use_empty=True)
    plan=json.loads((HERE/'blocking.json').read_text())
    s=bpy.context.scene
    s.world=bpy.data.worlds.new('Direction space')
    s.world.color=(.0029,.006,.013)
    s.render.engine='CYCLES';s.cycles.samples=4
    s.cycles.max_bounces=1;s.cycles.transparent_max_bounces=24
    s.cycles.use_denoising=False
    s.view_settings.view_transform='Standard'
    s.render.resolution_x=960;s.render.resolution_y=540
    s.render.resolution_percentage=100;s.render.fps=30
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGB'
    parent=bpy.data.objects.new('Tree in inherited survey',None)
    s.collection.objects.link(parent)
    parent.rotation_mode='QUATERNION';parent.rotation_quaternion=BASIS.to_quaternion()
    g=tr.solve()
    tree=tr.build(g,parent=parent)
    tr.verify_native(tree)
    # This isolated sequence is an optics test. The production uses the voice clock.
    def frame(t):return round((t-144)*15)+1
    s.frame_start=1;s.frame_end=frame(176)-1
    p=animate(tree,frame)
    cam=bpy.data.objects.new('Looking out',bpy.data.cameras.new('Survey lens'))
    cam.rotation_mode='QUATERNION';cam.data.lens=35;cam.data.sensor_width=36;cam.data.clip_end=350.
    s.collection.objects.link(cam);s.camera=cam
    prev=None
    for row in plan['frames'][144*30::2]:
        q=rotation(row).to_quaternion()
        if prev and prev.dot(q)<0:q.negate()
        prev=q.copy()
        cam.location=V(row[10:]);cam.rotation_quaternion=q
        for prop in ('location','rotation_quaternion'):cam.keyframe_insert(data_path=prop,frame=frame(row[0]))
    for fc in cam.animation_data.action.fcurves:
        for k in fc.keyframe_points:k.interpolation='LINEAR'
    def check(scene):
        from bpy_extras.object_utils import world_to_camera_view as project
        scene.frame_set(frame(147))
        c=scene.camera
        tip=project(scene,c,V((0,0,g['radius'])))
        base=project(scene,c,V((0,0,0)))
        assert c.location.length<1 and .1<base.x<tip.x<.93 and tip.z>30 and .1<tip.y<.9
        src=tr.Tree.from_root(bpy.data.objects['Word Sphere | Common origin'])
        worst=0.
        for t in (145,147,150,151,152.6,154,155.7,157,169,175):
            scene.frame_set(frame(t))
            for i,k in enumerate(p[1:]):
                obj=src.edges[k].evaluated_get(bpy.context.evaluated_depsgraph_get())
                # Curve.splines retains basis coordinates even on an evaluated
                # ID. Test the centers of the deformed mesh end rings instead.
                me=obj.to_mesh()
                try:
                    ring=4+2*obj.data.bevel_resolution
                    count=len(obj.data.splines[0].points)
                    # Blender may duplicate both end rings for flat cap normals.
                    assert len(me.vertices) in (ring*count,ring*(count+2)),(k,len(me.vertices),count)
                    def center(target):
                        pts={tuple(v.co) for v in me.vertices}
                        near=sorted(map(V,pts),key=lambda x:(x-target).length_squared)
                        return sum(near[:ring],V((0,0,0)))/ring
                    a0=center(V((0,0,0)))
                    a1=center(src.joints[k].location) if i<4 else None
                finally:
                    obj.to_mesh_clear()
                prev=src.joints[p[i]];here=src.joints[k]
                worst=max(worst,(obj.matrix_world@a0-prev.matrix_world.translation).length)
                if i<4:worst=max(worst,(obj.matrix_world@a1-here.matrix_world.translation).length)
            assert (src.joints[p[-1]].matrix_world.translation - V((0,0,g['radius']))).length<1.e-4
        assert worst<.0002,worst
        scene.frame_set(frame(158))
        for o in src.heads.values():
            xy=project(scene,c,o.parent.matrix_world.translation)
            assert .018<xy.x<.982 and .018<xy.y<.982 and xy.z>0
        print('Verified inside view, stationary boat, shared joint error',worst,'and 500 framed tips.')
    check(s);s.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
    bpy.ops.wm.open_mainfile(filepath=str(dest),load_ui=False)
    check(bpy.context.scene)
    if samples:
        samples.mkdir(exist_ok=False)
        for t in (147,152.6,158):
            s=bpy.context.scene;s.frame_set(frame(t))
            s.render.filepath=str(samples/('sample-%04d.png'%round(t*10)))
            bpy.ops.render.render(write_still=True)
            assert Path(s.render.filepath).stat().st_size>3000
if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('--save',required=True,type=Path)
    a.add_argument('--samples',type=Path)
    args=a.parse_args(sys.argv[sys.argv.index('--')+1:])
    proof(args.save.resolve(),args.samples)
