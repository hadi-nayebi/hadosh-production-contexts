"""Compose the bible's sheets from our own renders (no outside images): render-rule test, cloud model sheet,
character sheet, city sheet, colour script, reference board. usage: python3.13 make_sheets.py"""
import os
import sys
import json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import compose as C

B = '/home/claude/q4/wt/studio/04-style/bible'
R = B+'/renders'


def J(p):
    try:
        return json.load(open(p))
    except Exception:
        return {}


def rr_sheet():
    T = dict(a1='90.2 s', a1d='85.4 s', a2='17.3 s', c='63.0 s (cold 148.5 s)', d='37.7 s', e='109.4 s', ed='151.6 s', f='57.2 s')
    P = [
        dict(img=R+'/rr/a1_real.png', caption=f'(a) Cycles, real lights: key lamp + sky dome, 2 diffuse bounces, 16 spp, no denoiser. {T["a1"]} a frame. Real shadows, but grainy and dull; 3.6x the budget.'),
        dict(img=R+'/rr/a1_real_oidn.png', caption=f'(a2) the same with OIDN. {T["a1d"]}. Clean, still 3.4x the budget and flat in colour.'),
        dict(img=R+'/rr/a2_emit.png', caption=f'(b) Cycles emission-only, pre-lit (the v3 rule). {T["a2"]}. No light direction, no shadows: the untextured-CG look the client scored 10/100.'),
        dict(img=R+'/rr/c_eevee.png', caption=f'(c) EEVEE, Diffuse -> Shader to RGB -> painted ramp, real sun shadows. {T["c"]} on software OpenGL: 2.5x the budget.'),
        dict(img=R+'/rr/d_paint.png', caption=f'(d) Cycles painted light: analytic key, painted ramp, brushed normals, AO node 8 samples. {T["d"]}. No cast shadows yet.'),
        dict(img=R+'/rr/e_toon.png', caption=f'(e) Cycles Toon BSDF + real key lamp (real cast shadows) + painted shadow side. {T["e"]} ({T["ed"]} with OIDN).'),
        dict(img=R+'/rr/f_paint_kuwahara.png', caption=f'(f) (d) + anisotropic Kuwahara in the compositor. {T["f"]}: +20 s, and it smears far windows and type.'),
        dict(img=R+'/rr/g2_paint_baked_imagetex.png', caption='(g) CHOSEN rule, timing stand-in: (d) with key shadows and contact occlusion baked per vertex, textures as image lookups (box-projected, the worst case). 21.1 s a frame, measured.'),
    ]
    C.sheet(B+'/render-rule-test.jpg', 'Render-rule test: one corner, five rules',
            'Same scene, 1920x1080, 4-core CPU, 16 spp, warm frame (persistent data). Budget 25 s a frame for 4,362 frames. Images (a)-(f) are the same build; (g) and the large frame use the final look.',
            P, cols=4, panel_w=700)
    im = Image.open(B+'/render-rule-test.jpg')
    big = Image.open(R+'/rr/h_chosen_paint_baked.png').convert('RGB')
    W = im.width
    h = int(big.height*(W-96)/big.width)
    out = Image.new('RGB', (W, im.height+h+110), C.PAPER)
    out.paste(im, (0, 0))
    out.paste(big.resize((W-96, h), Image.LANCZOS), (48, im.height))
    d = ImageDraw.Draw(out)
    d.text((48, im.height+h+14), 'The chosen rule with the bible look (painted light, baked key shadows and occlusion, procedural textures as authored): '
           'Act 1 key from the south-west at 22 deg; the far bank shades into haze; the cast shadow of the west row lies on the east facade.',
           font=C.font(C.SANS, 22), fill=C.INK)
    out.save(B+'/render-rule-test.jpg', quality=90)


def cloud_sheet():
    P = [
        dict(img=R+'/cloud/face.png', caption='1 Face, side-on (Act 1, line 8): a bank of cumulus cells, one towering; backlit by the afterglow (camera faces west), tops lit by the sky, foot darker and cooler.'),
        dict(img=R+'/cloud/three4.png', caption='2 Three-quarter from below the base: face, foot and underside together; the afterglow under the base.'),
        dict(img=R+'/cloud/under.png', caption='3 Underside from below (Act 1, C1): dark mauve-grey pouches, bellies lit softly from the west, honey only in a few glow pockets where words enter.'),
        dict(img=R+'/cloud/top.png', caption='4 Top from above (Act 2, C8): cauliflower heads on the lit tops, lavender shadow masses. Region scale adds the translucent glow (style guide v3, R83-3).'),
        dict(img=R+'/cloud/seed.png', caption='5 The newborn seed (Act 3, line 34): flat-based, wider than tall, 3-5 heads, lit honey from within; motes rise to it in lanes leaning 35 deg with the wind.'),
        dict(img=R+'/cloud/film.png', caption='6 The Act 4 film: a thin translucent honey sheet, its front a continuous lobed roll (heads 20-60 m), never beads.'),
        dict(img=R+'/cloud/rain.png', caption='7 Rain threads: one faint honey thread per roof, beads sliding down it; threads never cross and never fall on streets.'),
    ]
    C.sheet(B+'/cloud-model-sheet.jpg', 'The token cloud: one design in every appearance',
            'Painted-light Cycles, 960x540 panels. Same mesh recipe (bcloud.py) and the same material (mat_cloud) everywhere; only the light of the beat changes.',
            P, cols=2, panel_w=900)


def char_sheet():
    poses = Image.open(R+'/chars/poses.png')
    a0 = poses.split()[-1]
    bb = a0.point(lambda v: 255 if v > 8 else 0).getbbox()
    bb = (0, max(0, bb[1]-30), poses.width, min(poses.height, bb[3]+30))
    poses = poses.crop(bb)
    bg = Image.new('RGBA', poses.size, C.PAPER+(255,))
    bg.alpha_composite(poses.convert('RGBA'))
    a = poses.split()[-1]
    # silhouettes at 150 px figure height (the window-distance read): figures are about 330 px tall in the pose render
    k = 150/330.0
    sil = Image.new('RGB', poses.size, C.PAPER)
    sil.paste((58, 46, 38), (0, 0), a.point(lambda v: 255 if v > 128 else 0))
    sil = sil.resize((int(poses.width*k), int(poses.height*k)), Image.LANCZOS)
    P = [
        dict(img=R+'/chars/lineup.png', caption='The cast at one scale (5 heads; the son 4.2): her, the woman on the phone (room 2), the lease reader (room 3), the older man (room 4), the father, the son, and the 2017 team (three researchers).', span=2),
        dict(img=R+'/chars/turn.png', caption='Her turnaround: front, three-quarter, side, back. Soft swept limbs (no joints show), bob haircut with fringe, green jumper, navy trousers.'),
        dict(img=Image.open(R+'/chars/faces.png').convert('RGB').crop((0, 150, 1920, 900)), caption='Her expressions: neutral, smile, curious, talk, surprised, focused (brows, eye scale, mouth shape, gaze).'),
        dict(img=Image.open(R+'/chars/faces2.png').convert('RGB').crop((0, 380, 1920, 1080)), caption='Every other face: each has its own hair mass, skin tone and one accessory (glasses, beard) for a silhouette of its own.', span=2),
        dict(img=bg.convert('RGB'), caption='Key poses with their props: typing at the desk, phone at the ear, reading the lease, the tablet, the family at dinner, the team at the board, with the paper, typing.', span=2),
        dict(img=sil, caption='Silhouette test at 150 px figure height (the window-distance read): each pose must read from its outline alone.', span=2),
        dict(img=R+'/chars/window.png', caption='At the film\'s window distance (C5: 13.5 m, 45 mm): her at her desk behind the open casement, the lamp lighting the desk.', span=2),
    ]
    C.sheet(B+'/character-sheet.jpg', 'Characters: soft puppets, 5 heads, readable at window distance',
            'Painted-light Cycles. Interior key: warm lamp from the front-left; cool window rim from behind. Faces carry the expression; poses read in silhouette.',
            P, cols=2, panel_w=960)


def city_sheet():
    P = [
        dict(img=R+'/city/districts.png', caption='Districts: old town (brick, coursing under painted dabs, white sashes, slate mansard and dormers), mid city (plaster in cream, ochre and sage, casements with shutters, clay tiles), new town (pale stone, dark frames, set-backs).'),
        dict(img=R+'/city/landmarks.png', caption='Landmarks: the old-town clock tower (stone, copper-green spire), the mid-city domed market hall, the three-arch stone bridge.'),
        dict(img=R+'/city/herblock.png', caption='Her block: six storeys of pale stone, top-floor double casements 2.8 m wide on a 4.5 m pitch, a skylight over each top-floor room.'),
        dict(img=R+'/city/office.png', caption='The 2017 building: a narrow old-town house in red brick, a green timber ground floor, cream window surrounds, two tall east casements lit by the brass lamp.'),
        dict(img=R+'/city/power.png', caption='The power station: a brick turbine hall with tall windows, four banded stacks; lattice pylons carry the wires toward the city.'),
        dict(img=R+'/city/streams.png', caption='The two streams side by side: electrons (pale blue pulses along wires: plant -> pylon -> posts -> lamps) and tokens (honey beads down threads: cloud -> roof -> room).'),
    ]
    C.sheet(B+'/city-sheet.jpg', 'The city and its buildings', 'Painted-light Cycles, Act 1 dusk key. Soft corners (r 0.22-0.35 m), bands with soft profiles, hand-made lean at most 0.25 deg.',
            P, cols=2, panel_w=960)


def colour_script():
    acts = [('Act 1: the fact (0:00-0:38)', ['c1', 'c2', 'c3'], ['0:00 her window', '0:05 under the base', '0:25 the wall']),
            ('Act 2: what it means now (0:39-1:23)', ['r1', 'r2', 'p1', 'u1', 'u2'], ['0:45 the answer', '0:52 rain on roofs', '1:02 the power station', '1:12 above the deck', '1:19 the planet']),
            ('Act 3: how it started (1:24-1:59)', ['w1', 'o1', 'o2', 's1'], ['1:23 the rewind', '1:27 the 2017 house', '1:45 the board', '1:58 the seed']),
            ('Act 4: the invitation (2:00-2:25)', ['f1', 'f2', 'e1'], ['2:05 the film spreads', '2:08 the wall again', '2:20 "river"'])]
    kw, kh = 360, 203
    W = 48*2 + 15*kw + 14*10 + 3*30
    H = 110 + 40 + kh + 70 + 260
    out = Image.new('RGB', (W, H), C.PAPER)
    d = ImageDraw.Draw(out)
    d.text((48, 36), 'Colour script: one key per beat', font=C.font(C.LORA, 46), fill=C.INK)
    x = 48
    fa = C.font(C.SANSB, 22); fc = C.font(C.SANS, 19)
    for (title, keys, caps) in acts:
        d.text((x, 116), title, font=fa, fill=C.INK)
        for k, cp in zip(keys, caps):
            out.paste(Image.open(R+f'/keys/{k}.png').convert('RGB').resize((kw, kh), Image.LANCZOS), (x, 150))
            d.text((x, 150+kh+8), cp, font=fc, fill=C.INK)
            x += kw+10
        x += 30
    notes = ('Arc: lavender dusk with a peach afterglow (Act 1) -> the dusk deepens to rose as the rain goes to work, then to the blue hour at the power station '
             '(Act 2) -> above the deck and from space the land goes to night and the only warm light is the limb and the honey -> Act 3 is night: deep blue '
             'outside, the warmest interiors of the film (the brass lamp) -> Act 4 climbs back to dusk, a touch warmer than Act 1, and ends on her window. '
             'Honey #E8A94A stays the one warm accent outdoors; electric #CFE0F2 appears only with the current (1:00-1:08) and the industrial-age lights (1:13-1:20).')
    lines = C.wrap(d, notes, C.font(C.SANS, 22), W-96)
    y = 150+kh+60
    for ln in lines:
        d.text((48, y), ln, font=C.font(C.SANS, 22), fill=C.INK); y += 30
    out = out.crop((0, 0, W, y+40))
    out.save(B+'/colour-script.jpg', quality=90)


def reference_board():
    """our own renders and swatches; outside references are links and descriptions in style-bible.md appendix B"""
    from PIL import Image as I
    h = I.open(R+'/rr/h_chosen_paint_baked.png').convert('RGB')
    crops = [('brick, old town (painted, coursing at 28 %)', h.crop((60, 280, 360, 480))),
             ('plaster in the shade, mid city', h.crop((1500, 560, 1800, 760))),
             ('cobbles and kerb', h.crop((700, 900, 1000, 1080))),
             ('far bank in the haze', h.crop((700, 620, 1100, 820))),
             ('lit room behind a sash', h.crop((80, 640, 280, 840))),
             ('the cumulus over the far bank', h.crop((600, 60, 1100, 360)))]
    cl = I.open(R+'/cloud/under.png').convert('RGB')
    crops += [('cloud underside: pouches, honey pocket', cl.crop((520, 0, 960, 300)))]
    tops = I.open(R+'/cloud/top.png').convert('RGB')
    crops += [('cloud top: cauliflower heads', tops.crop((300, 150, 740, 450)))]
    fc = I.open(R+'/chars/faces.png').convert('RGB')
    crops += [('faces: eyes with a catch-light, brows, mouth', fc.crop((560, 300, 1360, 700)))]
    P = [dict(img=im, caption=cp) for (cp, im) in crops]
    import blib
    BP = blib.BP
    sw1 = C.swatches([('cream', BP['cream'], 'words'), ('honey', BP['honey'], 'tokens'), ('electric', BP['electric'], 'current'), ('ink', BP['ink'], 'glyph'),
                      ('key dusk', BP['key_dusk'], 'x albedo'), ('shadow dusk', BP['shadow_dusk'], 'x albedo'), ('fill sky', BP['fill_dusk'], 'up'),
                      ('rim', BP['rim_dusk'], 'silhouette'), ('occlusion', BP['occl_dusk'], 'contact'), ('haze', BP['haze_dusk'], 'air')],
                     w=1920, title='Characters and light (Act 1)')
    sw2 = C.swatches([('brick', BP['brick'], ''), ('mortar', BP['mortar'], ''), ('slate', BP['slate'], ''), ('sash', BP['sash'], ''),
                      ('plaster cream', BP['plaster_cream'], ''), ('plaster ochre', BP['plaster_ochre'], ''), ('plaster sage', BP['plaster_sage'], ''),
                      ('plaster rose', BP['plaster_rose'], ''), ('clay tile', BP['tile'], ''), ('stone', BP['stone'], ''),
                      ('cobble', BP['cobble'], ''), ('pave', BP['pave'], ''), ('green timber', '#3F6A58', '2017'), ('copper', '#6E9A88', 'spire'),
                      ('foliage', BP['foliage'], ''), ('room warm', BP['room_warm'], ''), ('curtain', BP['curtain'], ''), ('glass sky', BP['glass_sky'], ''),
                      ('lamp', BP['lamp_glow'], ''), ('water far', '#D9B6A2', '')], w=1920, title='The stage: districts, rooms, water')
    sw3 = C.swatches([('cloud top', BP['cl_top'], ''), ('cloud lit', BP['cl_lit'], ''), ('cloud mid', BP['cl_mid'], ''), ('cloud shadow', BP['cl_shadow'], ''),
                      ('underside', BP['cl_under'], ''), ('belly', BP['cl_under_b'], ''), ('pocket', BP['cl_seam'], 'honey'), ('rim', BP['cl_rim'], ''),
                      ('skin a', BP['skin_a'], ''), ('skin b', BP['skin_b'], ''), ('skin c', BP['skin_c'], ''), ('skin d', BP['skin_d'], ''),
                      ('hair brown', BP['hair_brown'], ''), ('hair black', BP['hair_black'], ''), ('hair auburn', BP['hair_auburn'], ''),
                      ('hair grey', BP['hair_grey'], ''), ('her jumper', '#5F8A72', ''), ('phone blouse', '#D88A7A', ''), ('son hoodie', '#E0B44E', ''), ('cardigan', '#B49870', '')],
                     w=1920, title='The cloud and the people')
    P += [dict(img=sw1, caption='', span=3), dict(img=sw2, caption='', span=3), dict(img=sw3, caption='', span=3)]
    C.sheet(B+'/reference-board.jpg', 'Reference board: our own renders and swatches',
            'Painted storybook 3D: soft painted light with a direction, cast and contact shadows, painted dabs on every large surface, no outlines. '
            'Outside references (Blender Studio open films and docs) are described and linked in style-bible.md, appendix B; no outside image is copied here.',
            P, cols=3, panel_w=620)


if __name__ == '__main__':
    which = sys.argv[1:] or ['rr', 'cloud', 'char', 'city', 'colour', 'ref']
    for w in which:
        dict(rr=rr_sheet, cloud=cloud_sheet, char=char_sheet, city=city_sheet, colour=colour_script, ref=reference_board)[w]()
        print('made', w)
