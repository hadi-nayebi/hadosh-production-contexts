"""Compose the round-2 sheets from our own renders (no outside images). usage: python3.13 make_sheets2.py [sheet ...]
Sheets: rr (render rule, moving test), cloud, chars, city, colour (colour script), ref (reference board)."""
import os, sys, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
import compose as C
import measure_skin as MS

B = '/home/claude/q4/wt/studio/04-style/bible'
R = B+'/renders/v2'


def J(p, d=None):
    try:
        return json.load(open(p))
    except Exception:
        return d if d is not None else {}


def Lstar(hx):
    r, g, b = [int(hx[i:i+2], 16)/255 for i in (1, 3, 5)]
    lin = [c/12.92 if c <= 0.04045 else ((c+0.055)/1.055)**2.4 for c in (r, g, b)]
    Y = 0.2126*lin[0]+0.7152*lin[1]+0.0722*lin[2]
    return 116*Y**(1/3)-16 if Y > 0.008856 else 903.3*Y


def text_panel(lines, w=900, h=None, size=24, title=None):
    tmp = Image.new('RGB', (10, 10)); d = ImageDraw.Draw(tmp)
    f = C.font(C.SANS, size); ft = C.font(C.LORA, size+8)
    out = []
    for ln in lines:
        out += C.wrap(d, ln, f, w-40) + ['']
    H = h or (60 + (size+8)*len(out) + (size+20 if title else 0))
    im = Image.new('RGB', (w, H), (246, 242, 234))
    d = ImageDraw.Draw(im)
    y = 20
    if title:
        d.text((20, y), title, font=ft, fill=C.INK); y += size+22
    for ln in out:
        d.text((20, y), ln, font=f, fill=C.INK); y += size+8
    return im


def chart_times(times, budget=25.0, w=1400, h=420, title=''):
    im = Image.new('RGB', (w, h), (246, 242, 234)); d = ImageDraw.Draw(im)
    f = C.font(C.SANS, 20)
    if not times:
        d.text((20, 20), 'no frame times', font=f, fill=C.INK); return im
    wall = [t['wall_s'] for t in times]; cpu = [t['cpu_s']/4 for t in times]
    top = max(max(wall), budget)*1.15
    x0, y0, x1, y1 = 70, 30, w-20, h-50
    def Y(v): return y1-(y1-y0)*v/top
    d.line((x0, Y(budget), x1, Y(budget)), fill=(190, 70, 60), width=2)
    d.text((x1-260, Y(budget)-26), f'budget {budget:.0f} s a frame', font=f, fill=(190, 70, 60))
    n = len(wall)
    for i in range(n):
        xa = x0+(x1-x0)*i/n; xb = x0+(x1-x0)*(i+0.8)/n
        d.rectangle((xa, Y(wall[i]), xb, y1), fill=(120, 110, 150))
        d.rectangle((xa, Y(cpu[i]), xb, Y(cpu[i])+3), fill=(232, 169, 74))
    for v in range(0, int(top)+1, 10):
        d.text((10, Y(v)-10), f'{v} s', font=f, fill=C.MUTED)
    d.text((x0, h-40), title + '   bars: wall time a frame; honey ticks: CPU time / 4 cores', font=f, fill=C.INK)
    return im


def rr_sheet():
    mt = R+'/mt/run2'
    ft = J(mt+'/frame_times.json', [])
    ab = J(R+'/mt/abl/ablation.json', [])
    bs = J(mt+'/bake_stats.json', J(R+'/hero/bake_act1/bake_stats.json', {}))
    frames = [p for p in (mt+'/frames/f001.png', mt+'/frames/f030.png', mt+'/frames/f060.png') if os.path.exists(p)]
    P = []
    for k, p in enumerate(frames):
        P.append(dict(img=p, caption=f'Moving test, frame {os.path.basename(p)[1:4]} of 60 (2 s at 30 fps, 1920x1080): baked set, deck drifting and churning, her walking, the word rising on its own 64 spp layer, motion blur, paper grain.'))
    w = np.array([t['wall_s'] for t in ft]) if ft else np.array([0.0])
    c = np.array([t['cpu_s'] for t in ft])/4 if ft else np.array([0.0])
    P.append(dict(img=chart_times(ft, title=f'{len(ft)} frames: wall mean {w.mean():.1f} s, median {np.median(w):.1f}, max {w.max():.1f}; CPU/4 mean {c.mean():.1f} s'), span=3,
                  caption='Per-frame time of the moving test (each frame rendered on its own, including the per-frame scene update).'))
    lines = ['Ablation on frame 30, warm, before the words-layer fix (wall s / CPU s):'] + \
            [f'{a_["config"]}: {a_["wall_s"]} / {a_["cpu_s"]}' for a_ in ab] + \
            ['Reading: the words layer rendered the whole scene at 64 spp (+37 s) because objects on the master collection cannot be excluded; '
             'now the set is in its own collection and the words layer sees the words only. Motion blur costs about 6 s, the deck about 11.5 s, the baked set and her about 5.5 s.']
    P.append(dict(img=text_panel(lines, w=900, title='Where the time goes'), caption=''))
    bl = ['Cycles bakes per asset and act (no Python ray casting): SHADOW with the key as a 10 deg sun lamp (the penumbra widens with distance: no per-vertex mottling), AO 1.4 m, then EMIT of the full painted shading into one paint map per asset (UV lm, about 1.7 cm a texel).',
          'At render each baked asset is one image lookup + rim + haze. Moving things are not re-baked: the cloud shades from attributes stored on its vertices (they move with the churn), she gets the live AO node, a shadow probe (the baked set ray-cast toward the key per frame) and contact decals.']
    for g, v in list(bs.items())[:9] if isinstance(bs, dict) else []:
        if isinstance(v, dict) and 'paint_res' in v:
            bl.append(f'{g}: paint {v["paint_res"]} px ({v["texel_cm"]} cm), shadow {v.get("shadow_s")} s, AO {v.get("ao_s")} s, emit {v.get("emit_s")} s')
    P.append(dict(img=text_panel(bl, w=900, title='The bake'), caption=''))
    lm = [p for p in (R+'/mt/run2/bake/b2_paint.png', R+'/mt/run2/bake/b2_shadow.png', R+'/mt/run2/bake/b2_ao.png') if os.path.exists(p)]
    for p in lm:
        im = Image.open(p).convert('RGB'); im = im.resize((900, 900))
        P.append(dict(img=im, caption='Lightmap ' + os.path.basename(p) + ' (the ochre corner building): ' +
                      dict(paint='the full painted shading, the only map read at render', shadow='the key cast shadow, soft penumbra', ao='contact occlusion, 1.4 m')[os.path.basename(p).split('_')[1].split('.')[0]]))
    C.sheet(B+'/render-rule-test.jpg', 'Render rule made real: painted light, baked to UV lightmaps',
            'Round 2. The rule is unchanged in kind (painted light in the shader), but the key shadows and occlusion are now Cycles texture bakes and the timed shot moves.',
            P, cols=3, panel_w=900)


def cloud_sheet():
    c = R+'/cloud'
    v = 'v2'
    P = [dict(img=f'{c}/final/{v}_face.png', caption='Face, side-on from 3 km: lit cream tops, lavender mid, the foot rolling into a calm mauve-grey base; a cumulus, not a dough or clay lump.'),
         dict(img=f'{c}/final/{v}_below.png', caption='Three-quarter from below: the base narrower than the cloud, pouches in the foot band, honey only in soft glow pools where words enter.'),
         dict(img=f'{c}/final/{v}_contre.png', caption='Contre-jour (facing the afterglow): the whole cloud in shade, a silver lining on the outer silhouette only.'),
         dict(img=f'{c}/final/{v}_top.png', caption='Top from above: cauliflower heads at three scales covering every parent (no smooth dome shows), lit caps, soft shaded troughs.'),
         dict(img=f'{c}/final/{v}_under.png', caption='Underside from the street, straight up: one calm base, lighter at its thin rim, bellies lit warm toward the afterglow, three glow pools of unequal size.'),
         dict(img=f'{c}/final/{v}_seed.png', caption='The seed: the same material, honey from within, flat-based and wider than tall.'),
         dict(img=f'{c}/deck/v2_street.png', caption='The deck over the city from the street (the client\'s picture): rows of cells at 28 deg to the streets, dark bases near, lit faces far, hazing toward the horizon.'),
         dict(img=f'{c}/deck/v2_up.png', caption='Looking up from the street at 48 deg: the near cells\' bases with their lit flanks and the sky lanes between the rows.'),
         dict(img=f'{c}/deck/v2_cliff.png', caption='The deck\'s east edge (the cliff over the quay) from 4 km, facing the afterglow: a bank of cumulus columns, a silver lining on the crests.')]
    P = [p for p in P if os.path.exists(p['img'])]
    vol = c+'/vol/vol_face.png'
    tl = ['Build chosen by test: heads placed by rule (a golden-angle spiral on each parent\'s cap, sizes 1 : 0.5 : 0.25 : 0.125 from fixed sequences), one SDF union (Points to SDF Grid), cut flat at the condensation level, meshed; every attribute computed analytically from the heads.',
          'Rejected: a volume (Principled Volume, 64 spp): 10.1 s at 960x540 for one 800 m cell, brown and banded without multiple scattering; the deck is 20-60 cells at four times the pixels.',
          'Measured: the SDF mean and fillet filters opened holes (1,220-35,484 boundary edges a cell); with both off, 0. Every cloud build now reports its boundary edges.',
          'Deck in the moving test: 4 bands (voxel 3.2 / 6 / 12 / 26 m), 2.9 M vertices, about 11.5 s of a 1080p frame.']
    P.append(dict(img=text_panel(tl, w=900, title='The build'), caption=''))
    if os.path.exists(vol):
        P.append(dict(img=vol, caption='Volume test (rejected): 10.1 s at 960x540 for one cell, 64 spp.'))
    C.sheet(B+'/cloud-model-sheet.jpg', 'The token cloud, round 2: one design, one material',
            'Lit cream tops, a lavender mid, a calm mauve-grey base; honey only in glow pools and from within. No specular, no ray-traced occlusion in creases, closed meshes.',
            P, cols=3, panel_w=900)


def chars_sheet():
    c = R+'/chars'
    P = [dict(img=f'{c}/lineup.png', span=2, caption='The cast, round 2: tapered torsos running into the sleeves (no shoulder balls), necks 0.46 of the head width, a curve of action, flat-dyed cloth with ribbed hems, hair as smooth masses with locks and a sheen band.'),
         dict(img=f'{c}/faces.png', caption='Her expressions, pushed to read at 150 px: neutral, smile, curious, talk (an open D), surprised (brows up, eyes 1.2x, an o), focused.'),
         dict(img=f'{c}/hands.png', caption='Hands: a palm, four fingers and a thumb, curled per pose (relaxed, holding the phone, pointing, at the ear on a call).'),
         dict(img=f'{c}/poses.png', span=2, caption='Key poses with props and furniture; the phone call: elbow forward, the phone a clear slab from ear to mouth, the free hand open, mouth open.'),
         dict(img=f'{c}/window.png', caption='Her in the lit window room at the film\'s distance: the open middle casement 3.2 m wide with her on its centre line, a side wall, a shelf of books, a picture, a desk lamp with a cone shade and its pool.')]
    P = [p for p in P if os.path.exists(p['img'])]
    C.sheet(B+'/character-sheet.jpg', 'The people, round 2', 'Soft puppets: no knitted caps, no mittens, no fleece.', P, cols=3, panel_w=900)


def city_sheet():
    c = R+'/city'
    P = [dict(img=f'{c}/skyline.png', span=3, caption='The skyline, first: the old town\'s riverfront and the mid city under the deck, from the far quay. Roofs against the sky (mansards, gables, chimneys, the spire, the dome), lit crests over a quiet base, warm windows only as clusters in the nearest row, the far third as soft planes in haze. Widths, floors, styles and roofs come from designed sequences; lit clusters by index hash.'),
         dict(img=f'{c}/herblock.png', caption='Her block in its street: one even stone tone, one window type and pitch per floor, no slits.'),
         dict(img=f'{c}/landmarks.png', caption='Landmarks in context: the dome (smooth copper, 8 ribs, a lantern) on a windowed rotunda with a cornice, the clock tower, the bridge landing on its banks.'),
         dict(img=f'{c}/parallel.png', caption='The parallel in one frame: the power station (thicker, shorter stacks, a long hall with lit tall windows) and its feeder running beside the street with soft electron pulses; the token cloud above right, one thread per roof; the same block lit by both.')]
    P = [p for p in P if os.path.exists(p['img'])]
    C.sheet(B+'/city-sheet.jpg', 'The city, round 2: a skyline, never a sea of windows', 'Every panel in context; variation only by design rules.', P, cols=3, panel_w=900)


if __name__ == '__main__':
    want = sys.argv[1:] or ['rr', 'cloud', 'chars', 'city']
    for k in want:
        dict(rr=rr_sheet, cloud=cloud_sheet, chars=chars_sheet, city=city_sheet)[k]()
        print('SHEET', k, flush=True)
