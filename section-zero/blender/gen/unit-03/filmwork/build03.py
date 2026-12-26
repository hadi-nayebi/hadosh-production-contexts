"""Generate the editable Unit 3 scene from the shared kit, local overrides, and the unit data."""
import sys, time, pathlib, json, bpy, os
p=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(p/'kit'))
import build_unit as b, grid_asset as G
early='--early' in sys.argv
d=str(p/'unit3-build'/('spec-chunk-0001-0842' if early else 'spec'))
if not early:
    import u3_late
    u3_late.prepare(d)
b.E.refuse_placeholder(d)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
b.L0_render(sc,d);so=b.L1_sets(sc,d);b.L2_assets(sc,d);b.L3_desk_words(sc,d,so)
ap=b.L2c_arrows(sc,d);b.L4_anim(sc,d,so);hp=b.L4b_hide(sc,d)
b.L5_look(sc,d);fd=b.L5b_fades(sc,d,hp)
cam=b.L6_camera(sc,d);b.L6b_rigs(sc,d);b.L6c_grid(sc,ap,cam);b.L7_sound(sc,d)
adjust=json.loads((p/'start03.json').read_text())
# Match the three exact letter sizes in the last picture of Unit 2.
for name,size in adjust['ordinal_ink'].items():
    ob=sc.objects['Ink | '+name]
    if ob.data.library or ob.data.users>1: ob.data=ob.data.copy()
    ob.data.size *= size / 0.22452829778194427
# Preserve the grid's linked geometry. Use the workshop ink on the light tray.
grid=sc.objects['Origin grid | Grid • size and history']
md=grid.modifiers[G.MOD_WIDTH]
mk=G._ident(md.node_group, 'Material')
mat=md[mk].copy();mat.name='Workshop | teal grid ink'
nt=mat.node_tree
em=next(x for x in nt.nodes if x.type=='EMISSION')
mix=nt.nodes.new('ShaderNodeMixRGB')
mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1.
mix.inputs[2].default_value=adjust['grid_ink']
nt.links.new(em.inputs[0].links[0].from_socket,mix.inputs[1]); nt.links.new(mix.outputs[0],em.inputs[0])
md[mk]=mat
md[G._ident(md.node_group,'Floor px')]=adjust['grid_floor']
# Keep the axis name clear of the brass spindle during the low angle shot.
tag=sc.objects['Tag | EARLIER']
for frame,x in adjust['earlier']:
    tag.location.x=x
    tag.keyframe_insert('location',index=0,frame=frame)
if not early:
    u3_late.apply(sc,d,1,4084)
    import late_fix, leader_entry
    late_fix.constrain_head(sc)
    leader_entry.apply(sc)
    import shutter
    shutter.seat(sc)
    sc['galleon_leader_entry']=219
    sc['B033 shutter frame']=2964
sc.frame_set(1)
sc['source_spec']=str(pathlib.Path(d).relative_to(p))
sc['unit_number']=3
sc['draft_scope']='1-842' if early else '1-4084'
sc['reference']='Unit 3 reference v6 | a61a5be80de42cdcf7fe87afacce37402bce094fe0b8551ccb2f9c2fd44a3c7a'
sc.render.filepath='//exports/03/'
sc.render.threads_mode='AUTO'
out=p/'unit3-build'/('Early.blend' if early else 'Picture-03-GEN.blend')
assert not [l.name for l in bpy.data.libraries if l.is_missing]
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=True)
print("ASSEMBLED",out,len(sc.objects))
