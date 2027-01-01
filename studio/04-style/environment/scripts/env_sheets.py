"""Compose the four environment sheets from renders/ (run after the final batch):
finish.jpg, cloud-sheet.jpg, quay.jpg, city-sheet.jpg (in studio/04-style/environment/)."""
import os
import sys
import json
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import env_sheet as SH  # noqa: E402

ENV = os.path.dirname(HERE)
R = os.path.join(ENV, 'renders')
C = '/home/claude/q4/wt/studio/04-style/concepts'
LK = '/home/claude/q4/wt/studio/04-style/lookdev/renders'
T = json.load(open(os.path.join(R, 'times.json')))


def r(n):
    return os.path.join(R, n)


def t(label):
    d = T.get(label)
    if not d:
        return '?'
    return '%.1f s wall, %.1f s cpu/4, load %.1f' % (d['seconds'], d.get('cpu4', d['seconds']), d.get('load', 0))


def tt(label):
    d = T.get(label, {})
    return d.get('cpu4', d.get('seconds', 0.0)), d.get('seconds', 0.0)


def phone(path):
    im = Image.open(path).convert('RGB')
    return im.resize((390, int(390 * im.size[1] / im.size[0])), Image.LANCZOS)


def finish_sheet():
    qb, qa = r('quay_before.png'), r('quay.png')
    crops = [('wall (hero front)', (1180, 360, 1580, 660)), ('roof (mansard, dormers)', (1250, 120, 1650, 420)),
             ('foliage (leaf-clump crown)', (700, 420, 1100, 720)), ('water (reflection, ripples, light columns)', (860, 760, 1260, 1060))]
    rows = [
        dict(label='The same quay, before (lookdev v1 finish: smooth wrap-lambert, clean mirror, no filter) and after '
                   '(EnvPaint strokes in every material, comp reflection, Kuwahara 5 + canvas)',
             items=[(qb, 'Before: ' + t('quay_frame_pass_before'), None), (qa, 'After: ' + t('quay_frame_pass'), None)]),
        dict(label='1:1 crops, before', items=[(qb, c, b) for c, b in crops]),
        dict(label='1:1 crops, after', items=[(qa, c, b) for c, b in crops]),
        dict(label='Tuning vignette (wall, slate, leaf clumps, water) and the stroke atlas (432 dabs, tileable)',
             items=[(r('finish_before.png'), 'Vignette before: ' + t('finish_before'), None),
                    (r('finish_after.png'), 'Vignette after: ' + t('finish_after'), None),
                    ('/home/claude/q4/wt/studio/04-style/environment/bake/stroke_atlas.png',
                     'Stroke atlas (R value, G hue, B bristles and ridges), shown in false colour', (0, 0, 1024, 576))]),
        dict(label='At phone size (390 px wide, no upscaling)', native=True, h=220,
             items=[(phone(qb), 'before', None), (phone(qa), 'after', None), (phone(C + '/concept-KF36.png'), 'concept KF36', None)]),
    ]
    notes = ('* How it works (blend/paint_lib.blend: EnvStrokes, EnvJitter, EnvPaint, EnvPaintSky; scripts/env_paint.py)\n'
             'Strokes live in the materials: a tileable atlas of 432 dabs (128 x 36 px, +-22 % length, +-7 deg tilt, a blunt loaded end and a tapered dry end, '
             'ragged rims, 5-8 bristles) is sampled in each surface\'s own stroke frame: the tangent N x Up on planes (so strokes follow ashlar rows, roof courses '
             'and, with Up = the view ray, a cloud lobe\'s silhouette), the dominant-axis plane on curved forms (foliage, trunks), or a baked stroke_uv attribute '
             '(the cloud: arcs round each head). The stroke size is held at 20-30 px on screen by sampling two power-of-two octaves round '
             'view distance x pixel angle and cross-fading them, so strokes never pop as the camera moves. EnvPaint lights each surface with a painted '
             'terminator: a lilac shadow side lifted toward the edge, a peach lit side, a rose hot band at the terminator, and the terminator itself broken by '
             'the strokes (light + 0.16-0.26 x stroke). Inside strokes: value +-6-13 %, hue +-4-10 deg, bristles +-4 %. The Kuwahara (anisotropic, size 5, '
             'high precision off) only blends; the canvas tooth goes after it (soft light 0.35), because the filter erased any tooth put into the materials.\n'
             'Honest read: at 1:1 the fronts, roofs and water now carry strokes and a painted light edge; the foliage breaks into leaf dabs at its rim. The '
             'strokes are still finer and more regular than KF36\'s and the Kuwahara softens them into a clean illustration look in flat areas; the sky strokes '
             'are faint.')
    SH.sheet(os.path.join(ENV, 'finish.jpg'), 'Painted finish in the materials: before and after',
             '2027-01-01. Environment team. Wall, roof, foliage and water at 1:1 and at phone size. 1920x1080, Cycles 16 spp, 4 CPU cores shared with the character team.',
             rows, notes)


def cloud_sheet():
    names = [('street', 'From the street, 1.3 km'), ('eye', 'Eye level, 2 km'), ('sea', 'From the sea, 8 km'),
             ('above', 'From above, 4.3 km up'), ('night', 'Night (moon key, city glow on the base)'), ('kf16', 'Film camera KF16')]
    rows = [dict(items=[(r('cloudv2_%s.png' % n), '%s (%s)' % (c, t('cloudv2_' + n)), None) for n, c in names[:3]]),
            dict(items=[(r('cloudv2_%s.png' % n), '%s (%s)' % (c, t('cloudv2_' + n)), None) for n, c in names[3:]]),
            dict(label='Against the painted targets (the same cloud, its one size and place)',
                 items=[(C + '/concept-KF36.png', 'Concept KF36 (target)', None),
                        (r('cloudv2_kf36look.png'), 'Ours, KF36-like framing (%s)' % t('cloudv2_kf36look'), None),
                        (C + '/concept-KF07.png', 'Concept KF07 (target)', None),
                        (r('cloudv2_kf07look.png'), 'Ours, KF07-like framing from the sea, 4.6 km (%s)' % t('cloudv2_kf07look'), None)]),
            dict(label='At phone size (390 px wide, no upscaling)', native=True, h=220,
                 items=[(phone(r('cloudv2_%s.png' % n)), n, None) for n in ('street', 'eye', 'kf36look', 'kf16', 'night')]),
            dict(label='1:1 crops: ours (eye, 2 km), concept KF07, lookdev v2 (yesterday, the volume)',
                 items=[(r('cloudv2_eye.png'), 'v2 mesh + stroked rim, 1:1', (560, 160, 1120, 620)),
                        (C + '/concept-KF07.png', 'KF07 concept, 1:1', (640, 60, 1200, 520)),
                        (LK + '/cloud_eye.png', 'lookdev v2 volume, 1:1', (560, 160, 1120, 620))]),
            ]
    notes = ('* What changed (scripts/env_cloud.py, env_cloud_obj.py; blend/cloud_v2.blend, object cloud_v2, materials cloud_v2_dusk / cloud_v2_night)\n'
             'Kept: the one design (lookdev\'s 8 masses, place CC, base 420 m, crown about 1,450 m). Form: 5 named crowns at 0.48-0.66 of their mass stacked up and '
             'leaning SSW (the film cameras\' left, the key\'s side; sizes 260/185/220/185/165 m so no two read equal), body heads on every mass cap (0.36-0.50 r), '
             '22 mid heads on sunward upper surfaces, 96 scallops 18-36 m on the rim band as the film cameras see it (|n.view| < 0.4), a flat base (smooth max '
             'with the 420 m plane, 30 m rounding), no pouches. Light per vertex: t = 0.50 n.key x vis + 0.45 n_z + 0.10 (1 - AO), creases one step darker '
             '(cavity), the lowest 160 m darker still, mid values lifted (t^0.65); the ramp is interpolated in Oklab (lilac base #6A5A8E, rose #D99AA5, '
             'peach #F0B4A8, cream #FFE8CA), so no step passes through olive. A cream rim (1 - facing)^4 on the key side. Render: a 250k-triangle mesh '
             '(marching cubes once, custom normals from the field) with an emission shader and an alpha rim that follows the strokes (2-4 px, ragged), '
             'instead of a marched volume: the cloud itself costs about 1-2 s; the panels\' 7-9 s cpu/4 are mostly the painted sky and the comp.\n'
             'Honest read: it now reads as one cumulus with a flat darker base, lit cream-peach caps and lilac shadows, crisper than the volume. It is still '
             'lumpier and less orderly than KF07 (heads of one size class crowd the front; the crown hierarchy reads only from the side), and the stroke arcs '
             'show as concentric swirls on the largest lobes at 1:1.')
    SH.sheet(os.path.join(ENV, 'cloud-sheet.jpg'), 'THE cloud, v2 (mesh, painted light per head, stroked rim)',
             '2027-01-01. Environment team. One cumulus, one size, every view; against concepts KF36 and KF07. 1920x1080, 16 spp, Kuwahara 5 + canvas.',
             rows, notes)


def quay_sheet():
    q = r('quay.png')
    m4, f4 = tt('quay_mirror_pass')[0], tt('quay_frame_pass')[0]
    rows = [dict(items=[(q, 'Quay set (no characters), %s mirror pass + %s frame and comp = %.1f s cpu/4 total'
                         % (t('quay_mirror_pass'), t('quay_frame_pass'), m4 + f4), None)]),
            dict(items=[(C + '/concept-KF36.png', 'Concept KF36 (target)', None),
                        (LK + '/city_quay_paint.png', 'Lookdev v2 near quay (yesterday, the greybox)', None)]),
            dict(label='1:1 crops', items=[(q, 'hero front: framed windows, lit rooms, string courses, balconies with flowers', (1120, 300, 1560, 640)),
                                            (q, 'mansard, slate dormers, chimneys, cornice', (1160, 110, 1600, 450)),
                                            (q, 'trees (lobed leaf-clump crowns), lamps, quay wall and coping', (40, 440, 480, 780)),
                                            (q, 'river: broken reflection, warm light columns', (1000, 760, 1440, 1080))]),
            dict(label='At phone size (390 px wide, no upscaling)', native=True, h=220,
                 items=[(phone(q), 'ours', None), (phone(C + '/concept-KF36.png'), 'KF36', None),
                        (phone(LK + '/city_quay_paint.png'), 'lookdev v2', None)]),
            ]
    notes = ('* The kit (scripts/env_kit.py builders; blend/quay_kit.blend one collection per module; blend/quay_set.blend this frame)\n'
             'Walls are built round real openings (piers and spandrels, no booleans), ground floor rusticated. Window module: architrave surround, sill with a '
             'shadow decal, cap cornice or keystone, stone reveal, casement frame with mullion and transom, dark sky-tinted glass or a lit-room card 0.35 m '
             'behind (4 rooms: lamp and armchair, bookshelf, plant and picture, pendant and table; curtains at the sides). Balconies on consoles with an iron '
             'railing card and flowers, flower boxes, shutters, string courses, a stepped cornice with modillions, quoins, a 70 deg slate mansard with a zinc '
             'roll, slate dormers and chimneys; quay wall in coursed stone with a coping, flagstone promenade, cast-iron lamps (lantern 7x, fog glow), 4 tree '
             'designs (3-5 limbs, 65-80 clumps on a lobed shell, a stroked alpha rim). Lit rule: a flat is 2 bays on one floor, lit when its hash < 0.20-0.22. '
             'The river is not ray-traced: a mirrored half-resolution pass (camera through the water plane, flipped) is displaced by ripple bands that thin '
             'toward the far bank, mixed with the stroked water by a band mask, and the reflection\'s highlights are stretched 46 px into warm dashed columns.\n'
             'Honest read: at phone size it now reads as a painted quay in the KF36 spirit (stone fronts, lit rooms, mansards, trees, lamps, broken reflections). '
             'Weaker than KF36: the fronts are too regular (one window type per front, evenly spaced), the light is flat (no warm sunset side), flower boxes are '
             'still small, the trees are saturated and similar, and the sky lacks the painting\'s pink band. People are the character team\'s.')
    SH.sheet(os.path.join(ENV, 'quay.jpg'), 'Near quay / street kit (the KF36 spirit)',
             '2027-01-01. Environment team. Full-size render: renders/quay.png. 1920x1080, Cycles 16 spp, no GPU, 4 cores shared.',
             rows, notes)


def city_sheet():
    rows = [dict(items=[(r('city_kf16.png'), 'KF16 film camera, v3 (%s)' % t('city_kf16'), None),
                        (r('city_kf31.png'), 'KF31 film camera, v3 (%s)' % t('city_kf31'), None)]),
            dict(items=[(r('region.png'), 'Region view in the KF20 spirit (%s)' % t('region'), None),
                        (C + '/concept-KF20.png', 'Concept KF20 (target; we take one station, no moon)', None)]),
            dict(label='Yesterday (lookdev v2), same cameras', items=[(LK + '/city_kf16_cloud.png', 'KF16 v2', None),
                                                                      (LK + '/city_kf31_cloud.png', 'KF31 v2', None)]),
            dict(label='1:1 crops', items=[(r('city_kf16.png'), 'KF16 near roofs (pitched near the camera, strokes)', (0, 700, 560, 1080)),
                                            (r('city_kf16.png'), 'KF16 far: value bands, painted horizon cards', (700, 520, 1260, 900)),
                                            (r('city_kf31.png'), 'KF31 park: mottled lawn, wide gravel path', (100, 560, 660, 940)),
                                            (r('region.png'), 'Region: hero town on the bend, its feeder and lit square', (300, 560, 860, 940))]),
            dict(label='At phone size (390 px wide, no upscaling)', native=True, h=220,
                 items=[(phone(r('city_kf16.png')), 'KF16', None), (phone(r('city_kf31.png')), 'KF31', None),
                        (phone(r('region.png')), 'region', None), (phone(C + '/concept-KF02.png'), 'KF02 (bands)', None),
                        (phone(C + '/concept-KF20.png'), 'KF20', None)]),
            ]
    notes = ('* What changed (scripts/env_city.py over lookdev\'s lcity, untouched; scripts/env_region.py; blend/city_look.blend, region.blend; a saved whole wide is 175 MB, over the asset limit, so the city geometry stays a script asset)\n'
             'Wides: within 800 m of the camera at most 30 % flat roofs (new town: eave gables, hips and modern mansards by hash), parapets and water tanks on '
             'the flat roofs left; the lit-window field sharpened so light gathers in warm quarters with dark blocks between, lights 1.8x with fog glow; '
             'strokes and jitter in every material; the depth pass mapped to 4 stepped value bands toward #9C8FB5 (sky, cloud and lights kept out); '
             'rectangular skyline cards replaced by painted hill cards with far domes and spires; the KF31 park path 3x wider in warm gravel and the lawn '
             'mottled at two scales; the cloud is cloud_v2 (linked), not the volume. Region: terrain 44 km with square-ish Voronoi fields and hedgerows, '
             'a meandering river round the hero town, woods along the banks and in copses, 6 towns lit as clusters, one station drawn 1.8x with a billowing '
             'plume, 6 feeder ribbons with pylons, the bay east.\n'
             'Honest read: KF16 now has air (bands) and a varied roofscape near the camera; it still reads as a procedural city from the air, not as KF02\'s '
             'painted bands, and the horizon cards read as a flat lilac strip. KF31 keeps its framing (key-frame team\'s camera): the cloud is cut at the top '
             'and foreground roofs are cut at the bottom. The region view has the right structure (station, feeders, glowing towns, bend) but is far from KF20: '
             'the land is one dark value with the fields reading as a mosaic, the woods are lost, the feeders are thin lines, the bay is a flat sheet and the '
             'plume is small and grey. Budget: KF16 23.5 s and KF31 25.4 s cpu/4 sit at the 25 s limit alone on the cores; with the character team rendering, '
             'wall time was twice that.')
    SH.sheet(os.path.join(ENV, 'city-sheet.jpg'), 'Far city wides v3 and the region view',
             '2027-01-01. Environment team. KF16 and KF31 film cameras, a KF20-like region view. 1920x1080, 16 spp, Kuwahara 5 + canvas.',
             rows, notes)


if __name__ == '__main__':
    which = sys.argv[1:] or ['finish', 'cloud', 'quay', 'city']
    for w in which:
        globals()[w + '_sheet']()
