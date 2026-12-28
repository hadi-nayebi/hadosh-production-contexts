"""Quadrillion stage 3: the characters' shared treatments (never graded, never baked, emissive).

- rising words by their em on screen (shot plan 2.1, revision 8): em >= 20 px a real short word in cream Lora SemiBold,
  8-20 px a word-shaped cream block (rounded x-height band, ascender/descender stems, word gaps), under 8 px a soft
  cream mote; cross-faded over em 18-23 and 7-9 px exactly as world.word_texture does
- light points (town lights, honey points): camera-facing soft sprites, a core and a wide low halo, one mesh
"""
import math
import numpy as np
import bpy
import sflib as L
from sflib import PAL, lin, hsh

WORDS8 = ['rain?', 'hola', 'translate this', '2 cups', 'bus times', 'merci', 'is it open?', 'ok!', 'danke',
          'how far?', 'thanks!', 'recipe', 'on my way', 'gracias', 'tickets', 'see you at 6', 'bonjour', 'what time?',
          'ciao', 'summary?', 'late again', 'pharmacy', 'grazie', 'how do I']


def _ss(x):
    x = min(max(x, 0.0), 1.0)
    return x*x*(3-2*x)


def mat_sprite(name, halo=0.35, core=0.22, soft=0.08):
    """a soft round light: uv-space core disc (radius `core` of the quad's half size) with a smooth edge, and a halo of
    luminance falling as a Gaussian; per-face colour 'scol' and strength 'sk'"""
    m, b = L.new_material(name)
    uv = b.node('ShaderNodeUVMap')
    uv.uv_map = 'uv'
    u, v, _ = b.sep(uv.outputs[0])
    r = b.math('SQRT', b.add(b.math('POWER', b.sub(u, 0.5), 2.0), b.math('POWER', b.sub(v, 0.5), 2.0)))
    r = b.mul(r, 2.0)
    c_ = b.sub(1.0, b.smooth(core-soft, core+soft, r))
    h_ = b.mul(halo, b.math('EXPONENT', b.mul(b.math('POWER', b.math('DIVIDE', r, 0.55), 2.0), -1.0)))
    h_ = b.mul(h_, b.sub(1.0, b.smooth(0.85, 1.0, r)))
    a = b.clamp01(b.add(c_, h_))
    col = b.attr('scol').outputs['Color']
    sk = b.attr('sk').outputs['Fac']
    b.out_emission(col, alpha=b.mul(a, sk))
    return m


def sprites(name, cam, P, size_m, cols, strength, mat, lift=0.0, elong=1.0):
    """P (n,3) world points; size_m (n,) half size in metres; cols (n,3) linear; strength (n,); elong stretches the
    quad along the screen's vertical (a falling drop's drawn smear)"""
    P = np.asarray(P, float)
    n = len(P)
    R = cam.right[None, :]; U = cam.up[None, :]
    s = np.asarray(size_m, float)[:, None]
    if lift:
        # pull each sprite toward the lens by a few of its own sizes, so its quad never cuts into the ground under it
        # (a half-buried sprite reads as a half-dome)
        dv = cam.pos[None, :]-P
        dl = np.linalg.norm(dv, axis=1, keepdims=True)
        P = P+dv/dl*np.minimum(lift*s, 0.5*dl)
    V = np.concatenate([P-R*s-U*s*elong, P+R*s-U*s*elong, P+R*s+U*s*elong, P-R*s+U*s*elong], 0)
    idx = np.arange(n)
    F = np.stack([idx, idx+n, idx+2*n, idx+3*n], 1).astype(np.int32)
    ob = L.mesh_obj(name, V, F, attrs={'scol': ('FACE', np.asarray(cols, np.float32)), 'sk': ('FACE', np.asarray(strength, np.float32))}, mat=mat)
    me = ob.data
    uvl = me.uv_layers.new(name='uv')
    cu = np.array([[0, 0], [1, 0], [1, 1], [0, 1]], np.float32)
    uvs = np.tile(cu, (n, 1))
    uvl.data.foreach_set('uv', uvs.ravel())
    return ob


def word_block_polys(p, dv, nrm, xh, seed, nmin=2, nmax=4):
    """world.word_block as polygons: 2-4 words, each a rounded x-height band with stems (mostly ascenders)"""
    nw = nmin+int((nmax-nmin+1)*hsh(seed, 7, 301)) if nmax > nmin else nmin
    nw = min(nw, nmax)
    lens = [2.4+2.8*hsh(seed, k, 302) for k in range(nw)]
    total = sum(lens)*xh+0.9*xh*(nw-1)
    s0 = -total/2
    r = xh/2
    caps, quads = [], []
    for k, Ln in enumerate(lens):
        c0 = p+dv*(s0+r); c1 = p+dv*(s0+Ln*xh-r)
        pts = [c1+dv*r*math.cos(q)+nrm*r*math.sin(q) for q in np.linspace(-math.pi/2, math.pi/2, 6)]
        pts += [c0+dv*r*math.cos(q)+nrm*r*math.sin(q) for q in np.linspace(math.pi/2, 1.5*math.pi, 6)]
        caps.append(pts)
        slots = int((Ln-0.8)/1.1)+1
        for j in range(slots):
            if hsh(seed, k*7+j, 304) > 0.55:
                continue
            q = p+dv*(s0+xh*(0.45+1.1*j))
            sgn = 1.0 if hsh(seed, k*7+j, 307) < 0.75 else -1.0
            bw, bh = 0.22*xh, (0.6 if sgn > 0 else 0.45)*xh
            b0 = q+nrm*sgn*r*0.6
            b1 = b0+nrm*sgn*(r*0.4+bh)
            quads.append([b0-dv*bw/2, b0+dv*bw/2, b1+dv*bw/2, b1-dv*bw/2])
    return caps, quads


def rising_words(cam, t, lanes, density, clear_box=None, maxpx=58.0, zmin=8.0, zmax=590.0, law=45.0, maxd=6000.0,
                 col=PAL['cream'], speed=1.0, real_min_em=20.0, real_glyphs=True):
    """the far words rising over streets at film time t (world.draw_rising_words' lanes, heights and fades), as a list of
    (kind, data, alpha): ('word', (text, pos, lh), a) / ('block', (pos, xh, seed), a) / ('mote', (pos, r), a)"""
    U_IN, U_OUT = 0.12, 0.15
    out = []
    for (x, y, i, j) in lanes:
        if hsh(i, j, 60) > density:
            continue
        for k in range(3):
            u = (hsh(i, j, 61+k)+t*0.37*speed) % 1.0
            z = zmin*math.exp(math.log(zmax/zmin)*u)
            p = np.array([x, y, z])
            d = float(np.linalg.norm(p-cam.pos))
            if d > maxd:
                continue
            lh = z/law
            cc = cam.to_cam(p)
            if cc[2] < 1:
                continue
            px = lh*cam.fpx/cc[2]
            sx, sy = cc[0]/cc[2]*cam.fpx+960, 540-cc[1]/cc[2]*cam.fpx
            if px > maxpx or px < 1.2 or not (-100 < sx < 2020 and -100 < sy < 1180):
                continue
            a = _ss(u/U_IN)*_ss((1.0-u)/U_OUT)*_ss((maxpx-px)/(0.3*maxpx))*_ss((maxd-d)/(0.15*maxd))
            if clear_box is not None:
                hw = lh*3.4*cam.fpx/cc[2]
                o = max(clear_box[0]-hw-sx, sx-clear_box[2]-hw, clear_box[1]-px-sy, sy-clear_box[3]-px)
                if o <= 0:
                    continue
                a *= _ss(o/max(2.0*px, 40.0))
            if a < 0.01:
                continue
            seed = i*31+j*7+k
            em = px/1.28
            ww = _ss((em-7.0)/2.0) if real_glyphs else (_ss((em-18.0)/5.0) if em >= 18.0 else 0.0)
            wb = 0.0 if real_glyphs else _ss((em-7.0)/2.0)
            if ww > 0.005:
                wd = WORDS8[int(hsh(seed, 9, 306)*len(WORDS8)) % len(WORDS8)]
                out.append(('word', (wd, p, lh), 0.95*a*ww))
            rest = 1.0-ww
            if rest > 0.005 and wb > 0.005:
                out.append(('block', (p, lh*0.36, seed), 0.95*a*rest*wb))
            if rest > 0.005 and wb < 0.995:
                out.append(('mote', (p, max(1.6, em*0.55)*cc[2]/cam.fpx), 0.95*a*rest*(1-wb)))
    return out


def mat_word(name, col=PAL['cream']):
    m, b = L.new_material(name)
    a = b.attr('wa').outputs['Fac']
    b.out_emission(col, alpha=a)
    return m


def build_words(cam, items, prefix='words', col=PAL['cream']):
    """turn rising_words() items into objects: one mesh for all blocks, one sprite mesh for motes, text objects for words"""
    mw = mat_word(prefix+'_mat', col)
    up = np.array([0.0, 0.0, 1.0])
    caps, quads, ca, qa = [], [], [], []
    motes, mr, ma = [], [], []
    texts = []
    for kind, data, a in items:
        if kind == 'block':
            p, xh, seed = data
            dv = cam.right
            nrm = np.cross(cam.fwd, dv); nrm /= np.linalg.norm(nrm)
            if nrm[2] < 0:
                nrm = -nrm
            # face the camera: the plane spanned by dv and nrm is normal to fwd
            c, q = word_block_polys(p, dv, nrm, xh, seed)
            caps += c; quads += q; ca += [a]*len(c); qa += [a]*len(q)
        elif kind == 'mote':
            p, r = data
            motes.append(p); mr.append(r); ma.append(a)
        else:
            wd, p, lh = data
            texts.append((wd, p, lh, a))
    objs = []
    if caps:
        Vc = np.array(caps).reshape(-1, 3)
        Fc = np.arange(len(Vc)).reshape(-1, 12)[:, ::-1].copy()
        Vq = np.array(quads).reshape(-1, 3) if quads else np.zeros((0, 3))
        Fq = (np.arange(len(Vq)).reshape(-1, 4)+len(Vc))[:, ::-1].copy() if quads else np.zeros((0, 4), np.int32)
        faces = [Fc] + ([Fq] if len(Fq) else [])
        att = 0.8*np.array(ca+qa, np.float32)
        objs.append(L.mesh_obj(prefix+'_blocks', np.concatenate([Vc, Vq]), faces, attrs={'wa': ('FACE', att)}, mat=mw))
    if motes:
        ms = mat_sprite(prefix+'_mote_mat', halo=0.2, core=0.35, soft=0.3)
        cl = np.tile(np.array(lin(col)[:3], np.float32), (len(motes), 1))
        objs.append(sprites(prefix+'_motes', cam, motes, np.array(mr)*1.3, cl, np.array(ma)*0.16, ms))
    for n, (wd, p, lh, a) in enumerate(texts):
        mt = L.new_material(f'{prefix}_t{n}')
        m, b = mt
        b.out_emission(col, alpha=a)
        objs.append(L.text_obj(f'{prefix}_word{n}', wd, 'lora', lh/1.28, p, cam.right, up, m))
    return objs


def declutter(cam, items, margin=0.35, edge=6.0):
    """review-style-v1 SF1 5: no two words, and no word and a mote, overlap at any size, and a word is never cut by
    the frame edge in a still (in motion words may cross the edge; the asset stage keeps them whole by fading them
    over the last em before the edge). Greedy by strength: the stronger item stays, a weaker one that would overlap is
    dropped. Deterministic."""
    def box(kind, data):
        if kind == 'word':
            wd, p, lh = data
            c = cam.to_cam(p); z = c[2]
            em = lh/1.28*cam.fpx/z
            sx, sy = c[0]/z*cam.fpx+960, 540-c[1]/z*cam.fpx
            hw = 0.27*len(wd)*em+margin*em; hh = 0.55*em+margin*em
            return sx-hw, sy-hh, sx+hw, sy+hh
        if kind == 'mote':
            p, r = data
            c = cam.to_cam(p); z = c[2]
            rp = 1.3*r*cam.fpx/z
            sx, sy = c[0]/z*cam.fpx+960, 540-c[1]/z*cam.fpx
            return sx-rp, sy-rp, sx+rp, sy+rp
        p = data[0]
        c = cam.to_cam(p); z = c[2]
        sx, sy = c[0]/z*cam.fpx+960, 540-c[1]/z*cam.fpx
        return sx-10, sy-5, sx+10, sy+5
    order = sorted(range(len(items)), key=lambda i: (items[i][0] != 'word', -items[i][2]))
    keep, boxes, seen = [], [], set()
    for i in order:
        kind, data, a = items[i]
        if kind == 'word':
            if data[0] in seen:              # one of each word in a frame: repeats read as a template
                continue
        bx = box(kind, data)
        if kind == 'word' and (bx[0] < edge or bx[1] < edge or bx[2] > L.W-edge or bx[3] > L.H-edge):
            continue
        if any(bx[0] < q[2] and bx[2] > q[0] and bx[1] < q[3] and bx[3] > q[1] for q in boxes):
            continue
        keep.append(i); boxes.append(bx)
        if kind == 'word':
            seen.add(data[0])
    return [items[i] for i in sorted(keep)]
