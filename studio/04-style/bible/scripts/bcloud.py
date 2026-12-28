"""Quadrillion visual development: the token cloud, one design (style bible section 5).

Form: big soft masses with heads at three scales (one tall tower, unequal spacing), a flat-ish base from which soft
pouches hang; no volumes (shot plan 5.0 rule 1): a closed surface (metaball union -> mesh) with displacement.
Look (the same in every appearance):
  - value groups, not noise: a warm lit mass (cream-peach), a lavender shadow mass, a dark mauve-grey underside;
  - a few crisp lit edges on the key side (a hard step in the ramp), soft shadow edges (a wide ramp on the far side);
  - honey only where light from within leaks through: the seams between the underside's pouches (cavity) and the
    thin newborn/film cloud, never on the lit tops (honey = tokens, shot plan 2.2);
  - painted brush breakup on the silhouette (alpha from facing, broken by the dab field), a warm rim where backlit.
"""
import math
import numpy as np
import bpy
from mathutils import Vector, noise
import blib
from blib import BP, L
from sflib import new_material


def puffs_deck(L=1600.0, D=900.0, base=600.0, T=800.0, seed=4.0, pitch=260.0, r=210.0):
    """the deck as overlapping columns of masses (continuous from the base to the crest, never stacked slabs):
    a jittered grid of columns whose height varies by a smooth field; the face along y = 0 bulges with heads at
    several heights; crest heads at three scales sit embedded in the column tops; one tall tower"""
    h = blib.hsh
    P = []
    nx, ny = int(L//pitch)+1, int(D//pitch)+1
    for i in range(nx):
        for j in range(ny):
            x = -L/2 + (i+0.3*(h(seed, i, j)-0.5))*pitch
            y = (j+0.3*(h(seed, i, j, 1)-0.5))*pitch
            g = 0.5+0.5*math.sin(x/430.0+seed)*math.cos(y/380.0-seed*0.7)
            ends = max(0.0, min(1.0, (L/2-abs(x))/260.0))
            top = base + T*(0.62+0.25*g+0.08*h(seed, i, j, 2))*(0.55+0.45*ends**0.6)
            z = base + r*0.55
            while z < top - r*0.4:
                P.append((x, y, z, r*(0.92+0.16*h(seed, i, j, int(z)))))
                z += r*0.75
            # crest heads embedded in the column top (scale 1 and 2; scale 3 on half of them)
            rr = r*(1.0+0.7*h(seed, i, j, 3))*(0.6+0.4*ends)
            P.append((x+50*(h(seed, i, j, 4)-0.5), y+50*(h(seed, i, j, 5)-0.5), top-rr*0.15, rr))
            if h(seed, i, j, 6) < 0.35:
                r3 = r*(0.40+0.25*h(seed, i, j, 7))
                P.append((x+90*(h(seed, i, j, 8)-0.5), y+90*(h(seed, i, j, 9)-0.5), top+rr*0.6, r3))
    # the face: heads bulging out of the cliff at several heights (cauliflower face, not a flat wall)
    for i in range(int(L//190)):
        x = -L/2 + (i+0.5+0.5*(h(seed, i, 30)-0.5))*190
        for k, fz in enumerate((0.18, 0.42, 0.66)):
            if h(seed, i, k, 31) < 0.75:
                rr = r*(0.8+0.6*h(seed, i, k, 32))*max(0.2, min(1.0, (L/2-abs(x))/260.0+0.2))
                P.append((x, -rr*0.25, base+T*fz+50*(h(seed, i, k, 33)-0.5), rr))
    # one tall tower, off-centre
    tx = -L*0.2
    for k in range(4):
        P.append((tx+15*k, pitch*1.2, base+T*0.80+k*r*0.85, r*(1.9-0.25*k)))
    return P


def puffs_bank(L=2400.0, base=600.0, T=800.0, seed=4.0, depth_y=900.0):
    """the deck's face as a bank of overlapping cumulus cells (each built like one cumulus: base masses, mid heads,
    crest heads), varied in width and height, one cell towering: reads as a cumulus bank at every distance"""
    P = []
    x = -L/2
    i = 0
    while x < L/2:
        w = 520.0 + 360.0*blib.hsh(seed, i, 40)
        d = T*(1.05 + 0.25*blib.hsh(seed, i, 41)) * (1.25 if i == 2 else 1.0)
        cell = puffs_cumulus(w=w*1.25, d=d, base=base, seed=seed*10+i, tower=(i == 2))
        for (px, py, pz, pr) in cell:
            for k in range(3):     # the cell's body runs back into the deck (rows behind the face)
                if k > 0 and pz > base + d*0.5:
                    continue
                P.append((px + x + w/2, py*0.6 + k*depth_y/3.0 + (pr*0.3 if k else 0.0), pz, pr))
        x += w*0.85
        i += 1
    return P


def puffs_cumulus(w=420.0, d=260.0, h=300.0, base=600.0, seed=0.0, tower=True, n_heads=(5, 9, 14)):
    """deterministic puff layout: a long base mass, mid heads, small heads on top (unequal spacing from a hash)"""
    P = []
    # base masses along x (the cloud's long axis)
    nb = 5
    for i in range(nb):
        t = (i+0.5)/nb
        x = (t-0.5)*w*0.92
        r = d*0.36*(0.85+0.3*blib.hsh(seed, i, 1.0))
        P.append((x, (blib.hsh(seed, i, 2.0)-0.5)*d*0.25, base+r*0.55, r))
    # mid heads (scale 2)
    for i in range(n_heads[0]):
        t = (i+0.3+0.4*blib.hsh(seed, i, 3.0))/n_heads[0]
        x = (t-0.5)*w*0.8
        r = d*0.26*(0.8+0.45*blib.hsh(seed, i, 4.0))
        z = base + d*0.40 + r*0.35*(0.7+0.6*blib.hsh(seed, i, 5.0))
        P.append((x, (blib.hsh(seed, i, 6.0)-0.5)*d*0.4, z, r))
    n_base_mid = len(P)
    # tower (one tall stack off-centre)
    if tower:
        tx = -w*0.16
        for k in range(4):
            r = d*0.26*(1.0-0.2*k)
            P.append((tx+k*14, 10.0, base+d*0.45+k*d*0.13, r))
    # small heads on the crest (scale 3)
    for i in range(n_heads[1]):
        t = (i+0.5*blib.hsh(seed, i, 7.0)+0.25)/n_heads[1]
        x = (t-0.5)*w*0.85
        # height follows the local crest: find the max top among the puffs near x
        if tower and abs(x - (-w*0.16)) < d*0.35:
            continue
        top = max(pz+pr*0.78 for (px, py, pz, pr) in P[:n_base_mid] if abs(px-x) < pr*1.1) if any(abs(px-x) < pr*1.1 for (px, py, pz, pr) in P[:n_base_mid]) else base+d*0.5
        r = d*0.15*(0.7+0.6*blib.hsh(seed, i, 8.0))
        P.append((x, (blib.hsh(seed, i, 9.0)-0.5)*d*0.35, top-r*0.75, r))
    return P


def cumulus_mesh(name, puffs, base, res=None, lobe_cell=60.0, lobe_depth=22.0, flat=True, seed=0.0, disp=1.0, coll=None, squash=0.78, flat_band=1e9):
    """metaball union of the puffs -> mesh; cauliflower displacement at two scales; the base flattened at 'base'
    with hanging pouches (soft cells) below it"""
    mb = bpy.data.metaballs.new(name+'_mb')
    rmax = max(p[3] for p in puffs)
    mb.resolution = res or rmax/9.0
    mb.render_resolution = mb.resolution
    mb.threshold = 0.6
    for (x, y, z, r) in puffs:
        e = mb.elements.new(type='ELLIPSOID')
        e.co = (x, y, z)
        e.radius = r*1.25
        e.size_x, e.size_y, e.size_z = 1.25, 1.0, squash     # heads wider than tall: masses, not balls
        e.stiffness = 2.0
    ob = bpy.data.objects.new(name+'_mbo', mb)
    bpy.context.scene.collection.objects.link(ob)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    bpy.data.objects.remove(ob)
    bpy.data.metaballs.remove(mb)
    me.name = name
    n = len(me.vertices)
    co = np.empty(n*3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    me.calc_normals() if hasattr(me, 'calc_normals') else None
    nr = np.empty(n*3); me.vertices.foreach_get('normal', nr); nr = nr.reshape(-1, 3)
    off = Vector((seed*31.7, seed*7.3, seed*3.1))
    out = co.copy()
    sz = rmax
    for i in range(n):
        p = Vector(co[i])
        # cauliflower: two scales of bulge, positive (heads bulge out, creases cut in)
        a = noise.noise(p/(sz*0.55)+off)
        b_ = noise.noise(p/(sz*0.20)+off*1.7)
        c = noise.noise(p/(sz*0.08)+off*2.3)
        up = max(nr[i][2], 0.0)
        k = disp*((0.10*sz*a)*(0.45+0.55*up) + (0.07*sz*b_ + 0.025*sz*c)*up*up)
        out[i] = co[i] + nr[i]*k
    seam = np.zeros(n, np.float32)
    if flat:
        # flatten the base, then hang soft pouches: Worley-like distance to a fixed lattice of cell centres;
        # 'seam' = 1 between pouches (where honey light leaks through), 0 at a pouch's belly
        band = min(sz*0.25, flat_band)
        low = out[:, 2] < base + band
        for i in np.where(low)[0]:
            x, y, z = out[i]
            t = np.clip((base + band - z)/band, 0, 1)
            lb = lobe(x, y, lobe_cell, lobe_depth, seed)
            zt = base - lb
            out[i, 2] = z*(1-t) + zt*t
            seam[i] = t*seam_of(x, y, lobe_cell, seed)
    me.vertices.foreach_set('co', out.ravel())
    at = me.attributes.new('seam', 'FLOAT', 'POINT')
    at.data.foreach_set('value', seam)
    me.update()
    me.shade_smooth()
    ob = bpy.data.objects.new(name, me)
    (coll or bpy.context.scene.collection).objects.link(ob)
    return ob


def lobe_f(x, y, cell, seed):
    """F1, F2 distances (in cells) to a jittered lattice of pouch centres (hash, not random)"""
    gx, gy = math.floor(x/cell), math.floor(y/cell)
    d1, d2 = 9.0, 9.0
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            cx = (gx+i+0.15+0.7*blib.hsh(gx+i, gy+j, seed))*cell
            cy = (gy+j+0.15+0.7*blib.hsh(gx+i, gy+j, seed+1))*cell
            dd = math.hypot(x-cx, y-cy)/cell
            if dd < d1:
                d1, d2 = dd, d1
            elif dd < d2:
                d2 = dd
    return d1, d2


def lobe(x, y, cell, depth, seed):
    """pouch depth: pouches fill their cells and round off toward the borders (F2 - F1), so the seams are narrow"""
    d1, d2 = lobe_f(x, y, cell, seed)
    e = d2 - d1
    t = min(1.0, e/0.5)
    big = 0.5+0.5*math.sin(x/310.0+seed)*math.cos(y/270.0+seed*1.3)
    sz = 0.7+0.6*blib.hsh(math.floor(x/(cell*2.3)), math.floor(y/(cell*2.3)), seed+5)
    return depth*sz*math.sqrt(max(0.0, 1-(1-t)**2))*(0.8+0.2*(1-d1)) + depth*0.8*big


def seam_of(x, y, cell, seed):
    """honey glow pockets (where words enter and light leaks through): soft round pools at about half of the points of
    a coarse lattice (4.5 cells), never a network of seams (a network reads as honeycomb or cracked lava)"""
    C = cell*4.5
    gx, gy = math.floor(x/C), math.floor(y/C)
    best = 0.0
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            if blib.hsh(gx+i, gy+j, seed+7) > 0.5:
                continue
            cx = (gx+i+0.2+0.6*blib.hsh(gx+i, gy+j, seed+8))*C
            cy = (gy+j+0.2+0.6*blib.hsh(gx+i, gy+j, seed+9))*C
            rr = C*(0.18+0.12*blib.hsh(gx+i, gy+j, seed+10))
            d = math.hypot(x-cx, y-cy)/rr
            best = max(best, math.exp(-d*d*1.4))
    return best


# ------------------------------------------------------------------ the cloud material (one design)
CLOUD = dict(top=BP['cl_top'], lit=BP['cl_lit'], mid=BP['cl_mid'], shadow=BP['cl_shadow'], under=BP['cl_under'],
             under_b=BP['cl_under_b'], seam=BP['cl_seam'], rim=BP['cl_rim'], haze=BP['cl_haze'],
             haze_D=9000.0, haze_max=0.55, dab=150.0, seam_k=0.9, glow_k=0.0, edge=0.14, ao_d=40.0, base=600.0, thick=800.0, sky_k=0.55)


def vary_c(b, col, f, amt):
    return blib.vary(b, col, f, amt)


def mat_cloud(name, mode, look=blib.LOOK_DUSK, c=None, scale=1.0):
    c = dict(CLOUD, **(c or {}))
    m, b = new_material(name)
    geo = b.geo()
    co = geo.outputs['Position']
    bf = blib.brush_field(b, co, scale=1.0/(c['dab']*scale), aniso=(1.0, 1.0, 1.8), seed=3.0, detail=1.0, fine=0.15)
    bump = b.node('ShaderNodeBump')
    b._set(bump.inputs['Strength'], 0.06)
    b._set(bump.inputs['Distance'], 4.0*scale)
    b._set(bump.inputs['Height'], bf)
    N = bump.outputs['Normal']
    Lk = b.vmath('NORMALIZE', b.vec(look['key_dir']))
    if mode == 'eevee':
        df = b.node('ShaderNodeBsdfDiffuse')
        b.nt.links.new(N, df.inputs['Normal'])
        s2r = b.node('ShaderNodeShaderToRGB')
        b.nt.links.new(df.outputs[0], s2r.inputs[0])
        lv = b.node('ShaderNodeRGBToBW'); b.nt.links.new(s2r.outputs['Color'], lv.inputs[0])
        half = b.add(0.25, b.mul(0.75, b.clamp01(lv.outputs[0])))
    else:
        half = b.add(0.5, b.mul(0.5, b.dot(N, Lk)))
    v = b.add(half, b.mul(0.05, b.sub(bf, 0.5)))
    # the painted ramp: shadow -> (soft) mid -> (crisp step) lit -> top
    rn = b.node('ShaderNodeValToRGB')
    cr = rn.color_ramp
    cr.interpolation = 'LINEAR'
    stops = [(0.0, c['shadow']), (0.44, c['shadow']), (0.53, c['mid']), (0.585, c['mid']), (0.61, c['lit']), (0.84, c['top']), (1.0, c['top'])]
    cr.elements[0].position = 0.0; cr.elements[0].color = L(stops[0][1])
    cr.elements[1].position = 1.0; cr.elements[1].color = L(stops[-1][1])
    for (pp, hx) in stops[1:-1]:
        e = cr.elements.new(pp); e.color = L(hx)
    b._set(rn.inputs['Fac'], v)
    col = rn.outputs['Color']
    # the sky dome from above lights the tops (with the key behind, the tops stay the brightest: R83-2)
    upk = b.smooth(0.05, 0.95, b.sep(N)[2])
    col = b.mix(b.mul(upk, c['sky_k']), col, b.rgb(c['lit']))
    # value by height: a cloud's foot is darker and cooler than its tops (R83-2)
    zz = b.sep(co)[2]
    hk = b.smooth(c['base'], c['base']+c['thick']*0.65, zz)
    col = b.mix(hk, b.cmul(col, b.rgb('#B8A4B4')), col)
    # underside: normals facing down go to the dark mauve-grey (pouch bellies a touch lighter)
    nz = b.sep(N)[2]
    und = b.smooth(-0.15, -0.65, nz)
    # the underside: dark mauve-grey; each pouch's belly lit softly by the afterglow from below-west
    Lb = b.vmath('NORMALIZE', b.vec((look['key_dir'][0], look['key_dir'][1], -0.45)))
    bl = b.smooth(0.1, 0.9, b.add(0.5, b.mul(0.5, b.dot(N, Lb))))
    ucol = b.mix(b.mul(bl, 0.85), b.rgb(c['under']), b.rgb(c['under_b']))
    ucol = vary_c(b, ucol, bf, 0.04)
    col = b.mix(und, col, ucol)
    # honey seams: cavities on the underside (ray-traced occlusion over ao_d metres)
    if c.get('ao_samples', 6) > 0:
        ao = b.node('ShaderNodeAmbientOcclusion')
        ao.samples = c.get('ao_samples', 6)
        b._set(ao.inputs['Distance'], c['ao_d']*scale)
        aov = ao.outputs['AO']
    else:
        aov = b.attr('aovis', 'GEOMETRY').outputs['Fac']
    cav = b.smooth(0.25, 0.75, b.sub(1.0, aov))
    sa = b.attr('seam', 'GEOMETRY').outputs['Fac']

    seam = b.mul(b.mul(b.math('MAXIMUM', b.mul(cav, 0.25), sa), und), c['seam_k']*0.8)
    col = b.cadd(col, b.cscale(b.rgb(c['seam']), seam))
    # honey glow (the thin film / newborn cloud): a uniform inner light
    if c['glow_k'] > 0:
        col = b.mix(c['glow_k'], col, b.cadd(b.cscale(col, 0.6), b.cscale(b.rgb(BP['honey']), 0.55)))
    # rim on the backlit silhouette
    I = geo.outputs['Incoming']
    facing = b.math('ABSOLUTE', b.dot(geo.outputs['Normal'], I))
    back = b.clamp01(b.mul(b.dot(I, Lk), -1.0))
    rim = b.mul(b.smooth(0.40, 0.90, b.sub(1.0, facing)), b.add(0.15, b.mul(0.85, back)))
    rim = b.mul(rim, b.smooth(0.0, 0.45, b.sep(geo.outputs['Normal'])[2]))     # crests and tops only, never the underside
    col = b.mix(b.mul(rim, 0.75), col, b.rgb(c['rim']))
    # haze
    d = b.camdist()
    f = b.mul(b.sub(1.0, b.math('EXPONENT', b.math('DIVIDE', b.mul(d, -1.0), c['haze_D']))), c['haze_max'])
    col = b.mix(f, col, b.rgb(c['haze']))
    # painted silhouette: alpha from facing, broken by the dab field
    alpha = b.smooth(0.02, b.add(c['edge']*0.5, b.mul(c['edge'], bf)), facing) if c['edge'] > 0 else c.get('opacity', 1.0)
    alpha = b.mul(alpha, b.sub(1.0, geo.outputs['Backfacing']))
    if mode == 'real':
        pr = b.node('ShaderNodeBsdfPrincipled')
        b._set(pr.inputs['Base Color'], b.rgb('#F0E2E6'))
        b._set(pr.inputs['Roughness'], 1.0)
        b.nt.links.new(N, pr.inputs['Normal'])
        em = b.node('ShaderNodeEmission')
        b._set(em.inputs['Color'], b.cscale(b.rgb(c['seam']), seam))
        ad = b.node('ShaderNodeAddShader')
        b.nt.links.new(pr.outputs[0], ad.inputs[0]); b.nt.links.new(em.outputs[0], ad.inputs[1])
        tr = b.node('ShaderNodeBsdfTransparent')
        mx = b.node('ShaderNodeMixShader')
        b._set(mx.inputs[0], alpha)
        b.nt.links.new(tr.outputs[0], mx.inputs[1]); b.nt.links.new(ad.outputs[0], mx.inputs[2])
        o = b.node('ShaderNodeOutputMaterial', target='ALL')
        b.nt.links.new(mx.outputs[0], o.inputs['Surface'])
        return m
    b.out_emission(col, alpha=alpha)
    return m


def rain_threads(name, tops, z_bottom, mat_thread, mat_bead, beads=6, coll=None, width=0.6, bead_r=1.1):
    """token rain: from each (x, y, z_top) a faint honey thread to its roof (z_bottom[i]) with beads sliding down"""
    from bgeo import Acc
    th, bd = Acc(), Acc()
    import bpeople
    for i, (x, y, zt) in enumerate(tops):
        zb = z_bottom[i]
        th.box((x, y, (zt+zb)/2), (width, width, zt-zb))
        for k in range(beads):
            t = (k+0.5*blib.hsh(i, k))/beads
            bpeople.ellipsoid(bd, (x, y, zb+(zt-zb)*t), bead_r, bead_r, bead_r*1.5, seg=10, rings=6)
    out = [th.build(name+'_threads', mat_thread, coll=coll), bd.build(name+'_beads', mat_bead, smooth=True, coll=coll)]
    return out
