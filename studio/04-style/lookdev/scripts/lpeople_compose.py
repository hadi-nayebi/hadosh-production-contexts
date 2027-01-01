"""Compose people-sheet.jpg (lineup, pose sheet, the size test in the warm window, faces, painted finish)."""
import os
import sys
import json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lsheet as SH  # noqa: E402

R = SH.R
t = SH.times()
info = json.load(open(os.path.join(R, 'people_info.json')))


def p(n):
    return os.path.join(R, n)


def cap(key, text):
    i = info.get(key, {})
    s = i.get('render_s')
    if s is None:
        return text
    return '%s (%s s, 960x540)' % (text, s)


w = info.get('window', {})


def cap1080(key, text):
    i = info.get(key, {})
    return '%s  (render %s s at 1080p; pre-light %s s once)' % (text, i.get('render_s'), i.get('light_s'))
rows = [
    dict(kind='panels', items=[(p('people_window.png'), cap1080('window', 'SIZE TEST: her in the warm window (1920x1080), 40 mm, %.2f m from her head' % w.get('cam_to_head_m', 0))),
                               (p('cmp_kf01.png'), 'Concept KF01 (target)')]),
    dict(kind='text', lines=['Size test measures: her head top to the sill = %.1f %% of frame height (target 35-45 %%); her head is %.0f px tall at 1080p; '
                             'light from the desk lamp, the laptop, a room light off screen and the dusk sky only.'
                             % (100 * w.get('her_frac_head_to_sill', 0), w.get('face_px', 0))]),
    dict(kind='panels', items=[(p('people_window_paint.png'), 'Painted finish at the environment setting (size 10): walls and shutters improve, her eyes smear'),
                               (p('people_window_paint_s4.png'), 'Painted finish at a character setting (size 4, underpainting 0.12): face survives')]),
    dict(kind='panels', items=[(p('people_lineup.png'), cap('lineup', 'Cast lineup: her, neighbour, grandfather, family, 2017 team')),
                               (p('people_faces.png'), cap('faces', 'Heads (her v2 bob, grandfather v2 hair)'))]),
    dict(kind='panels', items=[(p('people_typing.png'), cap('typing', 'Typing')),
                               (p('people_phone.png'), cap('phone', 'Phone call, balcony')),
                               (p('people_reading.png'), cap('reading', 'Reading a page into lamp light'))]),
    dict(kind='panels', items=[(p('people_board.png'), cap('board', 'Board: "cup" in the blank')),
                               (p('people_dish.png'), cap('dish', 'Passing a dish')),
                               (p('cmp_kf26.png'), 'Concept KF26 (board target)')]),
    dict(kind='390', items=[(p('people_window.png'), 'size test'), (p('people_typing.png'), 'typing'), (p('people_phone.png'), 'phone'),
                            (p('people_board.png'), 'board'), (p('people_dish.png'), 'dish')]),
    dict(kind='crops', size=420, items=[(p('people_window.png'), (860, 380, 1180, 700), 'size test face, 1:1 -> 1.3x'),
                                        (p('people_window_paint.png'), (860, 380, 1180, 700), 'finish size 10 (smears)'),
                                        (p('people_window_paint_s4.png'), (860, 380, 1180, 700), 'finish size 4 (keeps)'),
                                        (p('people_typing.png'), (330, 100, 650, 420), 'typing face (960 render), 1.3x'),
                                        (p('people_board.png'), (420, 150, 860, 590), 'board print (mirrored in v1)')]),
    dict(kind='text', lines=[
        'Two root causes of the v1 people renders found and fixed: (1) every wall/board quad faced away from the room (no lamp light on walls: flat brown rooms;',
        'the board print seen from behind, mirrored); (2) every lamp sat inside its own bulb sphere, so the ray-cast visibility blocked all lamp light (the warm',
        'light in v1 was only the fake rim). Now: quads two-sided, light sources never occlude, hair never shadows the face. Her bob rebuilt (volume, tucked ends,',
        'side fringe clearing the brows); grandfather hair a thin horseshoe (no ear-muffs); skirt cut at the waistband; softer shoulders; family moved so hands meet',
        'the dish; "cup" written in the blank at the hand; the phone at her ear; the window set (ashlar, reveal, sill, shutters, casements, books, plant, lamp, branch).',
        'Times: pose renders are 960x540 (about 4x at 1080p: still under 25 s); pre-light once per set 20-200 s (Python ray casts, not per frame).',
        'Render rule: light once per vertex (ray-cast visibility, AO, warm skin terminator, rim, hair sheen), emission at render, 16 spp, no denoiser.',
        'Weakest: bodies still read as smooth mannequins (no garment silhouette breaks, stiff standing poses in the lineup, mitten-like hands at distance).',
    ]),
]
out = os.path.join(SH.LOOK, 'people-sheet.jpg')
SH.sheet(out, 'Look development: the people, v2 (SDF characters, pre-lit)',
         '2027-01-01. Size test in the warm window, cast lineup, five poses, against concepts KF01 and KF26.', rows)
print(out)
