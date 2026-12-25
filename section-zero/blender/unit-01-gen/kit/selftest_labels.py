"""Label-builder self-test: build every kind at 16 px and 24 px, render one frame at
each size, measure cap height in pixels from the render, check leader + fly-in keys.
Run: blender -b --factory-startup -t 1 --python-exit-code 1 -P kit/selftest_labels.py
Writes kit/label-test-16.png, kit/label-test-24.png (+ 640 px phone-size copies).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
import labels
import render_preset
import style

HERE = os.path.dirname(os.path.abspath(__file__))
ok = True


def chk(name, cond, detail=''):
    global ok
    ok &= bool(cond)
    print(('PASS ' if cond else 'FAIL ') + name, detail, flush=True)


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.world = bpy.data.worlds.new('Atelier')
    s.world.color = (0, 0, 0)
    cam_data = bpy.data.cameras.new('Perspective 35 mm')
    cam_data.lens = 35
    cam = bpy.data.objects.new('Camera | Wide → Tray', cam_data)
    s.collection.objects.link(cam)
    cam.location = (0.1, -0.58, 5.60)          # Unit 2/3 overhead tray camera
    s.camera = cam
    sun_data = bpy.data.lights.new('Window wash', 'SUN')
    sun_data.energy = 2.87
    sun_data.color = (1.0, 0.93, 0.82)
    sun_data.angle = 0.0105
    sun = bpy.data.objects.new('Window wash', sun_data)
    s.collection.objects.link(sun)
    sun.location = (-6, -3, 9)
    sun.rotation_euler = (0.6879456, 0, -1.1324596)
    # cream tray plane under the labels
    labels.plate(None, 'Tray', (0.1, -0.58, -0.03), 5.6, 3.1, '#F3E5C3', 0.08, 0.04)
    render_preset.apply(s, threads=1)
    return s, cam


KINDS = [
    ('boat standard', lambda cap, ppu, loc: labels.boat_tag('kayak', cap_px=cap, px_per_unit=ppu, loc=loc, tilt=0)),
    ('boat oswald', lambda cap, ppu, loc: labels.boat_tag('galleon', 'oswald', cap, ppu, loc=loc, tilt=0)),
    ('boat lora', lambda cap, ppu, loc: labels.boat_tag('galleon', 'lora', cap, ppu, loc=loc, tilt=0)),
    ('axis title', lambda cap, ppu, loc: labels.axis_title('SIZE', cap, ppu, loc=loc, tilt=0)),
    ('direction', lambda cap, ppu, loc: labels.direction_word('smaller', cap, ppu, loc=loc)),
    ('readout', lambda cap, ppu, loc: labels.readout('[6, 2]', cap, ppu, loc=loc, tilt=0)),
    ('card lora', lambda cap, ppu, loc: labels.word_card('canoe', 'lora', cap, ppu, loc=loc, tilt=0)),
    ('card oswald', lambda cap, ppu, loc: labels.word_card('yacht', 'oswald', cap, ppu, loc=loc, tilt=0)),
]
# pixel-measure these: (kind, mask) where mask(rgb uint8 array) -> glyph pixels
MEASURE = {
    'boat standard': lambda a: (a.max(axis=2) < 90),                # ink on cream card; 'kayak' = ascender..baseline
    'boat oswald': lambda a: (a.max(axis=2) < 90),                    # dark ink on cream face
    'axis title': lambda a: (a.min(axis=2) > 165),                    # PAPER on teal pill
    'readout': lambda a: (a.min(axis=2) > 165),                       # PAPER on ink pill
}


def projected_bbox(scene, cam, obj):
    from bpy_extras.object_utils import world_to_camera_view
    bpy.context.view_layer.update()
    pts = [world_to_camera_view(scene, cam, obj.matrix_world @ Vector(c)) for c in obj.bound_box]
    w, h = scene.render.resolution_x, scene.render.resolution_y
    xs = [p.x * w for p in pts]
    ys = [(1 - p.y) * h for p in pts]
    return min(xs), min(ys), max(xs), max(ys)


def render_and_measure(cap_px):
    import numpy as np
    s, cam = reset_scene()
    ppu = labels.px_per_unit_at(cam, (0.1, -0.58, 0), (0, 1, 0))
    roots = {}
    for i, (kind, build) in enumerate(KINDS):
        loc = (-1.95 + (i % 4) * 1.35, 0.17 - (i // 4) * 1.05, 0)
        roots[kind] = build(cap_px, ppu, loc)
    # leader line from the oswald tag down to a point, faded in over 8 frames
    line = labels.leader_line((-1.95, -0.05, 0.01), (-1.55, -0.45, 0.01), style.BOATS['galleon'])
    labels.animate_leader(line, 10, 8, 'fade')
    s.frame_set(1)
    path = os.path.join(HERE, 'label-test-%d.png' % cap_px)
    s.render.filepath = path
    bpy.ops.render.render(write_still=True)
    # phone-size copy (640 px wide) for the eye check
    img = bpy.data.images.load(path)
    img.scale(640, 360)
    img.filepath_raw = os.path.join(HERE, 'label-test-%d-phone.png' % cap_px)
    img.save()
    bpy.data.images.remove(img)
    img = bpy.data.images.load(path)
    w, h = img.size
    a = (np.array(img.pixels[:]).reshape(h, w, 4)[::-1, :, :3] * 255).round().astype(np.int16)
    bpy.data.images.remove(img)
    print('cap %d px: px_per_unit %.1f, render %s' % (cap_px, ppu, path), flush=True)
    for kind, root in roots.items():
        txt = next(o for o in root.children_recursive if o.type == 'FONT')
        font_file = os.path.basename(txt.data.font.filepath)
        print('  %-12s font %-24s cap_world %.4f' % (kind, font_file, root['cap_world']), flush=True)
        if kind in MEASURE:
            x0, y0, x1, y1 = projected_bbox(s, cam, txt)
            crop = a[max(0, int(y0) - 2):int(y1) + 3, max(0, int(x0) - 2):int(x1) + 3]
            if kind == 'readout':  # brackets taller than digits; measure '6' inside the pill
                dark = crop.max(axis=2) < 90
                rr = np.where(dark.any(axis=1))[0]
                crop = crop[rr.min():rr.max() + 1]
                cw_ = crop.shape[1]
                crop = crop[:, int(cw_ * 0.17):int(cw_ * 0.33)]
            mask = MEASURE[kind](crop)
            rows = np.where(mask.any(axis=1))[0]
            glyph_px = (rows.max() - rows.min() + 1) if len(rows) else 0
            want = cap_px * (0.70 / labels.CAP_RATIO['book']) if kind == 'boat standard' else cap_px
            chk('%s cap height at %d px' % (kind, cap_px),
                abs(glyph_px - want) <= max(2, want * 0.12),
                'measured %d px, want %.1f px (asked %d px cap)' % (glyph_px, want, cap_px))
    return roots


for cap in (16, 24):
    render_and_measure(cap)

# ---- fonts per kind (the corrected style map)
chk('readout font is DM Mono', 'DMMono' in os.path.basename(style.font_path('readout')))
chk('axis font is Oswald', 'Oswald' in os.path.basename(style.font_path('axis')))
chk('word font is Lora', 'Lora' in os.path.basename(style.font_path('word')))

# ---- material contract: Body + Bounce only
m = labels.material('#9C3D23')
chk('material has Body+Bounce, no Glow', {'Body', 'Bounce'} <= {n.name for n in m.node_tree.nodes}
    and 'Glow' not in {n.name for n in m.node_tree.nodes})

# ---- leader entrances: fade (Unit 5) and grow (Unit 3), no pop-on
s, cam = reset_scene()
line = labels.leader_line((0, 0, 0), (0.4, 0.3, 0), style.INK)
labels.animate_leader(line, 20, 8, 'fade')
s.frame_set(19); hidden_before = line.hide_render
s.frame_set(20); f0 = line['sz_fade']; shown20 = not line.hide_render
s.frame_set(24); fm = line['sz_fade']
s.frame_set(28); f1 = line['sz_fade']
chk('leader fade (kit/fades): hidden before, sz_fade 1 -> 0 over 8 frames, smoothstep midpoint',
    hidden_before and shown20 and abs(f0 - 1) < 1e-6 and abs(fm - 0.5) < 1e-3 and abs(f1) < 1e-6,
    'f0 %.3f mid %.3f f1 %.3f' % (f0, fm, f1))
mat = line.material_slots[0].material
chk('leader material carries the ADD-0 sz_fade node; no colour alpha keys, no dissolves triplet',
    'SZ fade | mix' in mat.node_tree.nodes and 'dissolves' not in line.keys() and
    not [c for c in line.animation_data.action.fcurves if c.data_path == 'color'])
line2 = labels.leader_line((0, 0, 0), (0.4, 0.3, 0), style.INK, name='Leader grow')
labels.animate_leader(line2, 20, 9, 'grow')
s.frame_set(20); l0 = line2.scale.z
s.frame_set(29); l1 = line2.scale.z
chk('leader grow: length 0 -> full over 9 frames', l0 < 1e-4 and abs(l1 - 0.5) < 1e-6,
    'l0 %.5f l1 %.3f' % (l0, l1))

# ---- fly-in: arc from a named origin, dot -> full at apex, lands on the word, bounces
ppu = labels.px_per_unit_at(cam, (0, 0, 0), (0, 1, 0))
tag = labels.boat_tag('canoe', 'oswald', 16, ppu, tilt=0)

def project(p, i):
    from bpy_extras.object_utils import world_to_camera_view
    v = world_to_camera_view(s, cam, Vector(p))
    return (v.x * 1280, (1 - v.y) * 720)

info = labels.fly_in(tag, 'dictionary', (-2.3, 0.05, 0.45), (-0.5, 0.2, 0.05), 100,
                     up=(0, 1, 0.35), project=project, asset_kind='tag')
s.frame_set(info['launch_frame']); launch_scale = tag.scale.x
s.frame_set(info['apex_frame']); apex_scale = tag.scale.x
s.frame_set(100); land_loc = tuple(tag.location); land_scale = tag.scale.x
s.frame_set(119); rest_loc = tuple(tag.location)
chk('fly-in: 3% dot at launch', abs(launch_scale - 0.03) < 1e-6, '%.3f' % launch_scale)
chk('fly-in: full size at apex, never above', abs(apex_scale - 1) < 1e-6, '%.3f' % apex_scale)
chk('fly-in: lands on the word frame at the land point',
    land_scale == 1.0 and max(abs(a - b) for a, b in zip(land_loc, (-0.5, 0.2, 0.05))) < 1e-6,
    'frame 100 loc %s' % (tuple(round(v, 3) for v in land_loc),))
chk('fly-in: contacts land +0/+9/+15/+19, rest by +19',
    info['contact_frames'] == [100, 109, 115, 119]
    and max(abs(a - b) for a, b in zip(rest_loc, (-0.5, 0.2, 0.05))) < 1e-6,
    info['contact_frames'])
chk('fly-in: arc rise meets the 80 px rule', info['met'] and info['rise_px'] >= 80,
    'rise %.0f px' % info['rise_px'])
try:
    labels.fly_in(tag, '', (0, 0, 0), (0, 0, 0), 200, (0, 0, 1), project)
    chk('fly-in without origin refused', False)
except ValueError:
    chk('fly-in without origin refused', True)

# ---- label ROLES standard (Hadi, Dec 23 14:35)
import math as _m
chk('roles: no two roles share a colour', style.role_colour_clash() == [], style.role_colour_clash())
chk('roles: ink on card >= 7:1', style.contrast(style.LABEL_INK, style.LABEL_CARD) >= 7,
    '%.2f' % style.contrast(style.LABEL_INK, style.LABEL_CARD))
for _r in ('focus_boat', 'context_boat'):
    _c = style.contrast(style.LABEL_ROLES[_r]['accent'], style.TRAY)
    chk('roles: %s accent >= 3:1 on tray' % _r, _c >= 3.0, '%.2f' % _c)
chk('roles: boats lowercase Lora, axes CAPS Oswald',
    style.LABEL_ROLES['focus_boat']['case'] == style.LABEL_ROLES['context_boat']['case'] == 'lower'
    and 'Lora' in style.LABEL_ROLES['focus_boat']['font'] and style.LABEL_ROLES['axis']['case'] == 'upper')
chk('roles: SPEED has its own reserved axis colour', style.LABEL_ROLES['axis']['colours'].get('speed') == style.SPEED
    and style.SPEED in style.RESERVED_FOR_AXES and style.contrast(style.SPEED, style.TRAY) >= 3.0
    and style.contrast(style.PAPER, style.SPEED) >= 4.5,
    '%s tray %.2f paper-on-it %.2f' % (style.SPEED, style.contrast(style.SPEED, style.TRAY), style.contrast(style.PAPER, style.SPEED)))
chk('roles: axis colours never used for boats',
    not ({style.FOCUS, style.CONTEXT} & set(style.RESERVED_FOR_AXES)))
# colour-blind separation (Machado 2009 matrices), every role pair dE >= 15
_M = {'deut': [[0.367322,0.860646,-0.227968],[0.280085,0.672501,0.047413],[-0.011820,0.042940,0.968881]],
      'prot': [[0.152286,1.052583,-0.204868],[0.114503,0.786281,0.099216],[-0.003882,-0.048116,1.051998]],
      'trit': [[1.255528,-0.076749,-0.178779],[-0.078411,0.930809,0.147602],[0.004733,0.691367,0.303900]]}
def _lin(c):
    c /= 255; return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
def _lab(l):
    X = (0.4124*l[0]+0.3576*l[1]+0.1805*l[2])/0.95047; Y = 0.2126*l[0]+0.7152*l[1]+0.0722*l[2]
    Z = (0.0193*l[0]+0.1192*l[1]+0.9505*l[2])/1.08883
    f = lambda t: t ** (1/3) if t > 0.008856 else 7.787*t + 16/116
    return (116*f(Y)-16, 500*(f(X)-f(Y)), 200*(f(Y)-f(Z)))
def _sim(h, k):
    l = [_lin(int(h.strip('#')[i:i+2], 16)) for i in (0, 2, 4)]
    return [max(0, min(1, sum(_M[k][i][j]*l[j] for j in range(3)))) for i in range(3)]
_cols = dict(axis_size=style.TEAL, axis_time=style.INK, axis_speed=style.SPEED, focus=style.FOCUS, context=style.CONTEXT)
_worst = min((_m.dist(_lab(_sim(_cols[a], k)), _lab(_sim(_cols[b], k))), a, b, k)
             for k in _M for a in _cols for b in _cols if a < b)
chk('roles: distinguishable under deut/prot/trit (min dE >= 15)', _worst[0] >= 15,
    'worst %.1f %s vs %s (%s)' % _worst)
reset_scene()
_f = labels.boat_tag('kayak', cap_px=16, role='focus_boat', tilt=0)
_c = labels.boat_tag('yacht', cap_px=16, role='context_boat', loc=(0, -0.5, 0), tilt=0)
_ink = [o for o in _f.children if o.type == 'FONT'][0]
chk('standard boat tag: lowercase Lora text', _ink.data.body == 'kayak' and 'Lora' in _ink.data.font.name, _ink.data.body)
_rimf = [o for o in _f.children if o.name.startswith('Rim')][0].data.materials[0].name
_rimc = [o for o in _c.children if o.name.startswith('Rim')][0].data.materials[0].name
chk('standard boat tag: focus/context borders differ', _rimf != _rimc, '%s / %s' % (_rimf, _rimc))
_ax = labels.axis_title('size', tilt=0)
chk('axis title: CAPS, 16 px default (B)', [o for o in _ax.children if o.type == 'FONT'][0].data.body == 'SIZE'
    and _ax['cap_px'] == 16)
_ae = labels.axis_end_word('smaller')
chk('axis end word: CAPS in axis colour', [o for o in _ae.children if o.type == 'FONT'][0].data.body == 'SMALLER')

_d = labels.boat_tag('canoe', role='context_boat', loc=(0, -1.0, 0), tilt=0)
chk('boat tag: 20 px default (B), roles 20/18 floor, axis 16', _d['cap_px'] == 20 and style.LABEL_ROLES['context_boat']['cap_px'] == 20
    and style.LABEL_ROLES['focus_boat']['crowded_cap_px'] == 18 and style.LABEL_ROLES['axis']['cap_px'] == 16)
_r = labels.readout('[7, 4]')
chk('readout: >= 24 px default', _r['cap_px'] >= 24)

print('SELFTEST LABELS', 'ALL OK' if ok else 'FAILED')
sys.exit(0 if ok else 1)
