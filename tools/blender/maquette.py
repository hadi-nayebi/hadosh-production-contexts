"""Shared Blender helpers for the maquette world (Quadrillion — Claude scale cut)."""
import bpy, bmesh, math, random
from mathutils import Vector

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    return bpy.context.scene

def _p(m): return m.node_tree.nodes["Principled BSDF"]

def plaster(name="plaster", col=(0.86,0.84,0.80), rough=0.8):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=_p(m)
    b.inputs["Base Color"].default_value=(*col,1); b.inputs["Roughness"].default_value=rough
    return m

def board(name="board", col=(0.74,0.71,0.66)):
    return plaster(name,col,0.9)

def amber_glass(name="amber", grid=None, glow=1.0, col=(1.0,0.56,0.16), grain=None):
    """Amber token glass. grid = tile size in object units to etch a tile grid."""
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=_p(m)
    b.inputs["Base Color"].default_value=(*col,1)
    b.inputs["Roughness"].default_value=0.08
    b.inputs["Subsurface Weight"].default_value=0.0
    b.inputs["Transmission Weight"].default_value=0.75
    b.inputs["Subsurface Radius"].default_value=(1.0,0.45,0.15)
    b.inputs["Subsurface Scale"].default_value=0.3
    b.inputs["Coat Weight"].default_value=0.35; b.inputs["Coat Roughness"].default_value=0.05
    b.inputs["Emission Color"].default_value=(1.0,0.42,0.08,1)
    b.inputs["Emission Strength"].default_value=glow
    if grain:
        tc=nt.nodes.new("ShaderNodeTexCoord"); vo=nt.nodes.new("ShaderNodeTexVoronoi")
        vo.inputs["Scale"].default_value=1.0/grain
        nt.links.new(tc.outputs["Object"], vo.inputs["Vector"])
        ramp=nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position=0.0; ramp.color_ramp.elements[0].color=(0.55,0.55,0.55,1)
        ramp.color_ramp.elements[1].position=1.0; ramp.color_ramp.elements[1].color=(1.25,1.25,1.25,1)
        nt.links.new(vo.outputs["Distance"], ramp.inputs[0])
        em=nt.nodes.new("ShaderNodeMath"); em.operation='MULTIPLY'; em.inputs[1].default_value=glow
        nt.links.new(ramp.outputs[0], em.inputs[0]); nt.links.new(em.outputs[0], b.inputs["Emission Strength"])
    if grid:
        tc=nt.nodes.new("ShaderNodeTexCoord"); br=nt.nodes.new("ShaderNodeTexBrick")
        br.offset=0.0; br.inputs["Scale"].default_value=1.0/grid
        br.inputs["Mortar Size"].default_value=0.04; br.inputs["Brick Width"].default_value=1.0; br.inputs["Row Height"].default_value=1.0
        br.inputs["Color1"].default_value=(1,1,1,1); br.inputs["Color2"].default_value=(1,1,1,1); br.inputs["Mortar"].default_value=(0,0,0,1)
        nt.links.new(tc.outputs["Object"], br.inputs["Vector"])
        mix=nt.nodes.new("ShaderNodeMath"); mix.operation='MULTIPLY_ADD'
        mix.inputs[1].default_value=0.75; mix.inputs[2].default_value=0.25
        nt.links.new(br.outputs["Fac"], mix.inputs[0])
        em=nt.nodes.new("ShaderNodeMath"); em.operation='MULTIPLY'; em.inputs[1].default_value=glow
        nt.links.new(mix.outputs[0], em.inputs[0]); nt.links.new(em.outputs[0], b.inputs["Emission Strength"])
        rg=nt.nodes.new("ShaderNodeMath"); rg.operation='MULTIPLY_ADD'; rg.inputs[1].default_value=-0.5; rg.inputs[2].default_value=0.6
        nt.links.new(br.outputs["Fac"], rg.inputs[0]); nt.links.new(rg.outputs[0], b.inputs["Roughness"])
    return m

def box(x,y,w,d,h,m,z=0.0,bevel=0.03,name="box"):
    me=bpy.data.meshes.new(name); bm=bmesh.new()
    bmesh.ops.create_cube(bm,size=1.0)
    for v in bm.verts: v.co=Vector((v.co.x*w, v.co.y*d, v.co.z*h+h/2))
    if bevel>0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(w,d,h)*bevel, segments=2, affect='EDGES', profile=0.5)
    bm.to_mesh(me); bm.free()
    o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o)
    o.location=(x,y,z); me.materials.append(m)
    for p in me.polygons: p.use_smooth=(bevel>0)
    return o

def sun(elev=35, azim=35, energy=3.0, angle=2.0, col=(1.0,0.93,0.84)):
    d=bpy.data.lights.new("sun",'SUN'); d.energy=energy; d.angle=math.radians(angle); d.color=col
    o=bpy.data.objects.new("sun",d); bpy.context.collection.objects.link(o)
    o.rotation_euler=(math.radians(90-elev),0,math.radians(azim)); return o

def sky(top=(0.62,0.70,0.80), horizon=(0.93,0.90,0.86), strength=1.0):
    w=bpy.data.worlds.new("w"); bpy.context.scene.world=w; w.use_nodes=True; nt=w.node_tree
    bg=nt.nodes["Background"]; tc=nt.nodes.new("ShaderNodeTexCoord"); sep=nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp=nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color=(*horizon,1); ramp.color_ramp.elements[0].position=0.0
    ramp.color_ramp.elements[1].color=(*top,1); ramp.color_ramp.elements[1].position=0.45
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    mp=nt.nodes.new("ShaderNodeMapRange"); mp.inputs[1].default_value=0.5; mp.inputs[2].default_value=1.0
    nt.links.new(sep.outputs["Z"], mp.inputs[0]); nt.links.new(mp.outputs[0], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], bg.inputs[0]); bg.inputs[1].default_value=strength
    return w

def camera(loc, target, lens=50, fstop=None, focus=None, clip=50000, shift=(0,0)):
    c=bpy.data.cameras.new("cam"); c.lens=lens; c.clip_end=clip; c.clip_start=max(0.001, clip*1e-6)
    o=bpy.data.objects.new("cam",c); bpy.context.collection.objects.link(o); bpy.context.scene.camera=o
    o.location=Vector(loc); d=Vector(target)-o.location
    o.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
    c.shift_x, c.shift_y = shift
    if fstop:
        c.dof.use_dof=True; c.dof.aperture_fstop=fstop; c.dof.focus_distance=focus or d.length
    return o

def mist(start, depth, col=(0.9,0.89,0.87), density=None):
    """Aerial perspective via a world volume."""
    w=bpy.context.scene.world; nt=w.node_tree
    vs=nt.nodes.new("ShaderNodeVolumeScatter"); vs.inputs["Density"].default_value=density or (1.0/depth)
    vs.inputs["Color"].default_value=(*col,1)
    nt.links.new(vs.outputs[0], nt.nodes["World Output"].inputs["Volume"])

def apply_haze(start, depth, col=(0.78,0.76,0.74), amount=0.85, power=1.3):
    """Aerial perspective baked into every material: mix toward a haze emission by view distance."""
    for m in bpy.data.materials:
        if not m.use_nodes: continue
        nt=m.node_tree; out=nt.nodes.get("Material Output")
        if out is None or not out.inputs["Surface"].links: continue
        src=out.inputs["Surface"].links[0].from_socket
        cam=nt.nodes.new("ShaderNodeCameraData")
        mr=nt.nodes.new("ShaderNodeMapRange"); mr.inputs[1].default_value=start; mr.inputs[2].default_value=start+depth
        mr.inputs[3].default_value=0.0; mr.inputs[4].default_value=1.0; mr.clamp=True
        nt.links.new(cam.outputs["View Distance"], mr.inputs[0])
        pw=nt.nodes.new("ShaderNodeMath"); pw.operation='POWER'; pw.inputs[1].default_value=power
        nt.links.new(mr.outputs[0], pw.inputs[0])
        am=nt.nodes.new("ShaderNodeMath"); am.operation='MULTIPLY'; am.inputs[1].default_value=amount
        nt.links.new(pw.outputs[0], am.inputs[0])
        em=nt.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value=(*col,1); em.inputs[1].default_value=1.0
        mx=nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(am.outputs[0], mx.inputs[0]); nt.links.new(src, mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], out.inputs["Surface"])

def render(path, w=1920, h=1080, samples=128, transparent=False, exposure=0.0, look='AgX - Punchy'):
    S=bpy.context.scene
    S.render.engine='CYCLES'; S.cycles.device='CPU'; S.cycles.samples=samples
    S.cycles.use_denoising=True; S.cycles.use_adaptive_sampling=True
    S.cycles.max_bounces=6; S.cycles.transmission_bounces=6
    S.view_settings.view_transform='AgX'; S.view_settings.look=look; S.view_settings.exposure=exposure
    S.render.resolution_x=w; S.render.resolution_y=h; S.render.resolution_percentage=100
    S.render.film_transparent=transparent
    S.render.image_settings.file_format='PNG'; S.render.image_settings.color_mode='RGBA' if transparent else 'RGB'
    S.render.filepath=path
    S.render.use_persistent_data=True
    bpy.ops.render.render(write_still=True)

def token_resin(name="resin", body=(0.62,0.16,0.01), glow=0.25, edge=2.5, edge_col=(1.0,0.55,0.15), grain=None, trans=0.0):
    """Token material: a deep amber resin with a luminous Fresnel rim.
    Faces keep sun-vs-shade contrast; silhouette edges glow so the volume reads."""
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=_p(m)
    b.inputs["Base Color"].default_value=(*body,1)
    b.inputs["Roughness"].default_value=0.22
    b.inputs["Transmission Weight"].default_value=trans
    b.inputs["Coat Weight"].default_value=0.6; b.inputs["Coat Roughness"].default_value=0.04
    b.inputs["Emission Color"].default_value=(*edge_col,1)
    lw=nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value=0.12
    pw=nt.nodes.new("ShaderNodeMath"); pw.operation='POWER'; pw.inputs[1].default_value=1.6
    nt.links.new(lw.outputs["Facing"], pw.inputs[0])
    ma=nt.nodes.new("ShaderNodeMath"); ma.operation='MULTIPLY_ADD'; ma.inputs[1].default_value=edge; ma.inputs[2].default_value=glow
    nt.links.new(pw.outputs[0], ma.inputs[0])
    out=ma
    if grain:
        tc=nt.nodes.new("ShaderNodeTexCoord"); vo=nt.nodes.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value=1.0/grain
        nt.links.new(tc.outputs["Object"], vo.inputs["Vector"])
        r=nt.nodes.new("ShaderNodeMapRange"); r.inputs["To Min"].default_value=0.7; r.inputs["To Max"].default_value=1.3
        nt.links.new(vo.outputs["Distance"], r.inputs["Value"])
        mm=nt.nodes.new("ShaderNodeMath"); mm.operation='MULTIPLY'
        nt.links.new(ma.outputs[0], mm.inputs[0]); nt.links.new(r.outputs["Result"], mm.inputs[1]); out=mm
    nt.links.new(out.outputs[0], b.inputs["Emission Strength"])
    return m
