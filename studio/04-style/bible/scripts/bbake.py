"""Quadrillion style bible v2: the render rule made real ("painted light, baked to UV lightmaps").

The static set is baked once per asset and act with Cycles' own texture baking (no per-vertex Python ray casting):
  1. group:   static meshes are joined per asset (a building, the street, the quay), each group with its own copies
              of its materials, and given a lightmap UV ('lm', Smart UV Project, uniform texel density);
  2. SHADOW:  the key's cast shadows, baked with the act's key as a sun lamp of its real angular size (10 deg), so
              the shadow edge is a soft penumbra that widens with distance from the caster (never per-vertex
              mottling); the cloud and the people cast nothing into the bake;
  3. AO:      contact occlusion (1.4 m), baked the same way;
  4. EMIT:    the full painted shading (albedo with dabs, coursing and grain, the key ramp on brushed normals, the
              baked shadow and AO, the sky fill), with the view-dependent parts (rim, haze) switched off, baked to a
              high-resolution 'paint' map at the asset's texel density;
  5. render:  each group gets one material: the paint map (one lookup) + the rim + the haze. Texture is kept
              because the bake samples the procedural material at about 1.5 cm a texel (finer than the dabs and
              the brick coursing), not a stand-in pattern.
Everything is deterministic: bake samples are fixed seeds, UVs come from the geometry."""
import math
import os
import time
import numpy as np
import bpy
import blib
from sflib import new_material


def mesh_area(ob):
    me = ob.data
    a = np.empty(len(me.polygons), np.float32)
    me.polygons.foreach_get('area', a)
    s = np.array(ob.matrix_world.to_3x3())
    return float(a.sum())*abs(np.linalg.det(s))**(2.0/3.0)


def join(objs, name):
    """join meshes into one object, each group with its own material copies (a group's bake image is its own)"""
    objs = [o for o in objs if o is not None and o.type == 'MESH' and len(o.data.polygons)]
    if not objs:
        return None
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1:
        bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    ob.name = name
    ob.data.name = name
    for i, slot in enumerate(ob.material_slots):
        if slot.material is not None:
            ob.data.materials[i] = slot.material.copy()
            ob.data.materials[i].name = f'{name}__{slot.material.name}'
    return ob


def lm_uv(ob, margin=0.0025):
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    me = ob.data
    if 'lm' not in me.uv_layers:
        me.uv_layers.new(name='lm')
    me.uv_layers.active = me.uv_layers['lm']
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(66.0), island_margin=margin, area_weight=0.0,
                             correct_aspect=True, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode='OBJECT')


def res_for(ob, texel, lo=512, hi=8192, eff=0.55):
    r = math.sqrt(mesh_area(ob)/eff)/texel
    p = 2**int(math.ceil(math.log2(max(r, lo))))
    return int(min(max(p, lo), hi))


def image(name, res, data=True):
    img = bpy.data.images.new(name, res, res, alpha=False, float_buffer=False)
    img.colorspace_settings.name = 'Non-Color' if data else 'sRGB'
    return img


def _target(mat, img):
    nt = mat.node_tree
    n = nt.nodes.get('BAKE_TARGET')
    if n is None:
        n = nt.nodes.new('ShaderNodeTexImage')
        n.name = 'BAKE_TARGET'
    n.image = img
    for x in nt.nodes:
        x.select = False
    n.select = True
    nt.nodes.active = n
    return n


def _bake(ob, kind, samples, margin=6):
    sc = bpy.context.scene
    sc.cycles.samples = samples
    sc.render.bake.margin = margin
    sc.render.bake.margin_type = 'EXTEND'
    sc.render.bake.target = 'IMAGE_TEXTURES'
    sc.render.bake.use_clear = True
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    t0 = time.time()
    if kind == 'SHADOW':
        bpy.ops.object.bake(type='SHADOW')
    elif kind == 'AO':
        bpy.ops.object.bake(type='AO')
    else:
        bpy.ops.object.bake(type='EMIT')
    return time.time()-t0


def bake_light(ob, img_sh, img_ao, sh_samples=24, ao_samples=16):
    """SHADOW and AO with a plain diffuse stand-in material on every slot (the bake passes need a BSDF)"""
    keep = [s.material for s in ob.material_slots]
    m, b = new_material(ob.name+'__bakeproxy')
    df = b.node('ShaderNodeBsdfDiffuse')
    o = b.node('ShaderNodeOutputMaterial', target='ALL')
    b.nt.links.new(df.outputs[0], o.inputs['Surface'])
    for i in range(len(ob.data.materials)):
        ob.data.materials[i] = m
    _target(m, img_sh)
    t_sh = _bake(ob, 'SHADOW', sh_samples)
    _target(m, img_ao)
    t_ao = _bake(ob, 'AO', ao_samples)
    for i, mm in enumerate(keep):
        ob.data.materials[i] = mm
    bpy.data.materials.remove(m)
    return t_sh, t_ao


def wire_lightmaps(mat, img_sh, img_ao):
    """replace the painted material's 'keyvis' and 'aovis' attribute reads by the baked lightmaps (UV 'lm')"""
    nt = mat.node_tree
    uv = nt.nodes.new('ShaderNodeUVMap'); uv.uv_map = 'lm'
    for nm, img in (('keyvis', img_sh), ('aovis', img_ao)):
        for n in list(nt.nodes):
            if n.bl_idname == 'ShaderNodeAttribute' and n.attribute_name == nm:
                t = nt.nodes.new('ShaderNodeTexImage'); t.image = img; t.interpolation = 'Linear'
                nt.links.new(uv.outputs[0], t.inputs['Vector'])
                for lk in list(n.outputs['Fac'].links):
                    nt.links.new(t.outputs['Color'], lk.to_socket)


def baked_material(name, img, look, rim_k=None):
    """the render material of a baked group: one paint-map lookup, the view-dependent rim and haze on top"""
    m, b = new_material(name)
    uv = b.node('ShaderNodeUVMap'); uv.uv_map = 'lm'
    t = b.node('ShaderNodeTexImage'); t.image = img; t.interpolation = 'Linear'
    b.nt.links.new(uv.outputs[0], t.inputs['Vector'])
    col = t.outputs['Color']
    geo = b.geo()
    I = geo.outputs['Incoming']
    Lk = b.vmath('NORMALIZE', b.vec(look['key_dir']))
    facing = b.math('ABSOLUTE', b.dot(geo.outputs['Normal'], I))
    back = b.clamp01(b.mul(b.dot(I, Lk), -1.0))
    rim = b.mul(b.smooth(0.55, 0.95, b.sub(1.0, facing)), back)
    col = b.cadd(col, b.cscale(b.rgb(look['rim']), b.mul(rim, look['rim_k'] if rim_k is None else rim_k)))
    col = blib.haze(b, col, look)
    b.out_emission(col)
    return m


def bake_groups(groups, look, texel=0.015, lm_div=4, sh_samples=16, ao_samples=12, outdir=None, log=print, looks=None, texels=None):
    """groups: {name: [objects]} of static meshes built with look keyvis=True, aovis=True (attribute reads in the
    painted materials). Returns {name: object} with baked render materials, and stats."""
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    w = sc.world
    w.light_settings.distance = look.get('occl_dist', 1.4)
    stats = {}
    joined = {}
    for gname, objs in groups.items():
        ob = join(objs, gname)
        if ob is None:
            continue
        t0 = time.time()
        lm_uv(ob)
        t_uv = time.time()-t0
        res = res_for(ob, (texels or {}).get(gname, texel))
        joined[gname] = (ob, res, t_uv)
    for gname, (ob, res, t_uv) in joined.items():
        rl = max(256, res//lm_div)
        ish = image(f'{gname}_shadow', rl)
        iao = image(f'{gname}_ao', rl)
        t_sh, t_ao = bake_light(ob, ish, iao, sh_samples, ao_samples)
        stats[gname] = dict(area_m2=round(mesh_area(ob), 1), faces=len(ob.data.polygons), paint_res=res, lm_res=rl,
                            texel_cm=round(100*math.sqrt(mesh_area(ob)/0.55)/res, 2), uv_s=round(t_uv, 1),
                            shadow_s=round(t_sh, 1), ao_s=round(t_ao, 1))
        joined[gname] = (ob, res, ish, iao)
        log(f'BAKE light {gname} {stats[gname]}')
    # the full painted shading, with the lightmaps wired in and the view-dependent parts off
    for gname, (ob, res, ish, iao) in joined.items():
        ip = image(f'{gname}_paint', res, data=False)
        for s in ob.material_slots:
            wire_lightmaps(s.material, ish, iao)
            _target(s.material, ip)
        t_e = _bake(ob, 'EMIT', 1, margin=8)
        stats[gname]['emit_s'] = round(t_e, 1)
        if outdir:
            for img in (ip, ish, iao):
                img.filepath_raw = os.path.join(outdir, img.name+'.png')
                img.file_format = 'PNG'
                img.save()
        fm = baked_material(f'{gname}__baked', ip, (looks or {}).get(gname, look))
        for i in range(len(ob.data.materials)):
            ob.data.materials[i] = fm
        log(f'BAKE paint {gname} res {res} {t_e:.1f}s')
        joined[gname] = ob
    return joined, stats


def load_groups(groups, look, bakedir, looks=None, log=print):
    """reuse a bake: join and unwrap the groups exactly as bake_groups does (Smart UV Project is deterministic for
    the same geometry), then load each group's saved paint map instead of baking it again"""
    out = {}
    for gname, objs in groups.items():
        ob = join(objs, gname)
        if ob is None:
            continue
        lm_uv(ob)
        p = os.path.join(bakedir, f'{gname}_paint.png')
        img = bpy.data.images.load(p)
        img.colorspace_settings.name = 'sRGB'
        fm = baked_material(f'{gname}__baked', img, (looks or {}).get(gname, look))
        for i in range(len(ob.data.materials)):
            ob.data.materials[i] = fm
        out[gname] = ob
        log(f'LOADED {gname} {img.size[0]}')
    return out
