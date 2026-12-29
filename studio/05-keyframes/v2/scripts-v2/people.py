"""Rough layout figures: big enough to act at 30-45 % of frame height. A figure faces +x in its own frame.

Cast colours follow the style team's figure design (04-style/scripts/sfpeople.py), copied, not imported.
"""
import math
import numpy as np
from kfw import lin, Geo

CAST = {
    'her':    dict(h=1.64, skin='#B58D72', hair='#3A2C26', style='bun', top='#7C8A70', bottom='#4A4A55'),
    'phone':  dict(h=1.70, skin='#8E644E', hair='#2A2220', style='curls', top='#A66E5E', bottom='#3E4250'),
    'lease':  dict(h=1.78, skin='#D2A68A', hair='#6B4A34', style='short', top='#6E7A8E', bottom='#4A4440'),
    'older':  dict(h=1.72, skin='#C49A7E', hair='#B8B4AE', style='fringe', top='#8A7A5E', bottom='#4E4A46'),
    'mother': dict(h=1.62, skin='#A9785C', hair='#3C2A22', style='bob', top='#B08A5A', bottom='#4C4652'),
    'father': dict(h=1.80, skin='#A9785C', hair='#2E2622', style='short', top='#5E7068', bottom='#45403E'),
    'son':    dict(h=1.50, skin='#B08262', hair='#2E2622', style='short', top='#C9A15A', bottom='#4A5262'),
    # the 2017 team
    'A':      dict(h=1.76, skin='#C9A088', hair='#4A3428', style='short', top='#5A6A80', bottom='#3E3C44'),
    'B':      dict(h=1.68, skin='#9A6E56', hair='#22201E', style='bun', top='#9A5A4A', bottom='#3A3A46'),
    'Cc':     dict(h=1.82, skin='#D8B49A', hair='#8A6A4A', style='curls', top='#7A8A6A', bottom='#46423E'),
}

SEATED = dict(pelvis=(0.0, 0.0, 0.52), chest=(0.03, 0.0, 0.84), neck=(0.05, 0.0, 1.00), head=(0.07, 0.0, 1.12),
              hip_l=(0.0, 0.09, 0.50), hip_r=(0.0, -0.09, 0.50), knee_l=(0.42, 0.10, 0.52), knee_r=(0.42, -0.10, 0.52),
              ankle_l=(0.45, 0.10, 0.08), ankle_r=(0.45, -0.10, 0.08), sh_l=(0.03, 0.19, 0.95), sh_r=(0.03, -0.19, 0.95))
STAND = dict(pelvis=(0.0, 0.0, 0.94), chest=(0.0, 0.0, 1.25), neck=(0.0, 0.0, 1.42), head=(0.01, 0.0, 1.54),
             hip_l=(0.0, 0.09, 0.92), hip_r=(0.0, -0.09, 0.92), knee_l=(0.02, 0.10, 0.50), knee_r=(0.02, -0.10, 0.50),
             ankle_l=(0.0, 0.10, 0.08), ankle_r=(0.0, -0.10, 0.08), sh_l=(0.0, 0.19, 1.37), sh_r=(0.0, -0.19, 1.37))
ARMS = {
    'rest':      dict(el_l=(0.02, 0.23, 1.10), wr_l=(0.06, 0.22, 0.86), el_r=(0.02, -0.23, 1.10), wr_r=(0.06, -0.22, 0.86)),
    'typing':    dict(el_l=(0.15, 0.22, 0.74), wr_l=(0.42, 0.12, 0.78), el_r=(0.15, -0.22, 0.74), wr_r=(0.42, -0.12, 0.78)),
    'phone_ear': dict(el_l=(0.10, 0.24, 0.74), wr_l=(0.30, 0.16, 0.78), el_r=(0.18, -0.26, 0.90), wr_r=(0.10, -0.12, 1.12)),
    'phone_ear_st': dict(el_l=(0.10, 0.24, 1.08), wr_l=(0.22, 0.12, 0.98), el_r=(0.16, -0.28, 1.28), wr_r=(0.08, -0.13, 1.55)),
    'postcard':  dict(el_l=(0.20, 0.24, 0.78), wr_l=(0.40, 0.18, 0.86), el_r=(0.24, -0.30, 0.80), wr_r=(0.50, -0.30, 0.95)),
    'paper':     dict(el_l=(0.18, 0.24, 0.76), wr_l=(0.40, 0.17, 0.92), el_r=(0.18, -0.24, 0.76), wr_r=(0.40, -0.17, 0.92)),
    'dish':      dict(el_l=(0.25, 0.22, 0.86), wr_l=(0.55, 0.10, 0.90), el_r=(0.25, -0.22, 0.86), wr_r=(0.55, -0.06, 0.92)),
    'phone_hold': dict(el_l=(0.16, 0.22, 0.72), wr_l=(0.36, 0.06, 0.84), el_r=(0.16, -0.22, 0.72), wr_r=(0.36, -0.04, 0.84)),
    'marker':    dict(el_l=(0.05, 0.24, 1.10), wr_l=(0.12, 0.20, 0.90), el_r=(0.26, -0.36, 1.24), wr_r=(0.50, -0.46, 1.36)),
    'marker_l':  dict(el_l=(0.26, 0.36, 1.24), wr_l=(0.50, 0.46, 1.36), el_r=(0.05, -0.24, 1.10), wr_r=(0.12, -0.20, 0.90)),
    'point':     dict(el_l=(0.05, 0.24, 1.10), wr_l=(0.10, 0.22, 0.88), el_r=(0.26, -0.22, 1.22), wr_r=(0.55, -0.20, 1.34)),
    'arms_crossed': dict(el_l=(0.12, 0.22, 1.08), wr_l=(0.16, -0.10, 1.14), el_r=(0.12, -0.22, 1.08), wr_r=(0.16, 0.10, 1.12)),
    'laptop':    dict(el_l=(0.15, 0.22, 0.74), wr_l=(0.40, 0.12, 0.79), el_r=(0.15, -0.22, 0.74), wr_r=(0.40, -0.12, 0.79)),
    'card_up':   dict(el_l=(0.20, 0.24, 0.80), wr_l=(0.36, 0.14, 0.88), el_r=(0.26, -0.30, 0.92), wr_r=(0.44, -0.30, 1.06)),
    'chin':      dict(el_l=(0.22, 0.20, 0.80), wr_l=(0.30, 0.06, 1.05), el_r=(0.18, -0.22, 0.74), wr_r=(0.40, -0.12, 0.78)),
}


def figure(g, who, pos, yaw, pose='seated', arms='rest', head_turn=0.0, head_tilt=0.0, scale=1.0, skin_lit=0.0):
    """add one figure to Geo g. pos = floor point under the pelvis; yaw = facing direction (rad, 0 = +x)"""
    c = CAST[who]
    s = c['h'] / 1.65 * scale
    J = dict(SEATED if pose == 'seated' else STAND)
    a = ARMS[arms]
    SEATED_ARMS = ('typing', 'laptop', 'paper', 'postcard', 'dish', 'phone_hold', 'phone_ear', 'chin', 'card_up')
    if pose != 'seated' and arms in SEATED_ARMS:
        a = {k: (v[0], v[1], v[2] + 0.42) for k, v in a.items()}
    if pose == 'seated' and arms not in SEATED_ARMS:
        a = {k: (v[0] + 0.03, v[1], v[2] - 0.42) for k, v in a.items()}
    J.update(a)
    cy, sy = math.cos(yaw), math.sin(yaw)
    W = lambda p: (pos[0] + (p[0] * cy - p[1] * sy) * s, pos[1] + (p[0] * sy + p[1] * cy) * s, pos[2] + p[2] * s)
    skin = lin(c['skin']); top = lin(c['top']); bot = lin(c['bottom']); hair = lin(c['hair'])
    if skin_lit:
        skin = tuple(min(1, v * (1 + skin_lit)) for v in skin[:3]) + (1,)
    # legs
    for side in 'lr':
        g.rod(W(J['hip_' + side]), W(J['knee_' + side]), 0.085 * s, 0.07 * s, bot, n=6)
        g.rod(W(J['knee_' + side]), W(J['ankle_' + side]), 0.065 * s, 0.055 * s, bot, n=6)
        an = J['ankle_' + side]
        g.rod(W(an), W((an[0] + 0.16, an[1], an[2] - 0.04)), 0.055 * s, 0.05 * s, lin('#2E2A2A'), n=5)
    # torso: from pelvis to neck, wider at the shoulders
    g.rod(W(J['pelvis']), W(J['chest']), 0.155 * s, 0.175 * s, top, n=8)
    g.rod(W(J['chest']), W((J['neck'][0], J['neck'][1], J['neck'][2] - 0.04)), 0.175 * s, 0.11 * s, top, n=8)
    g.rod(W((J['sh_l'][0], J['sh_l'][1], J['sh_l'][2])), W((J['sh_r'][0], J['sh_r'][1], J['sh_r'][2])), 0.075 * s, 0.075 * s, top, n=6)
    g.rod(W(J['neck']), W((J['head'][0], J['head'][1], J['head'][2] - 0.08)), 0.05 * s, 0.05 * s, skin, n=6)
    # arms
    for side in 'lr':
        g.rod(W(J['sh_' + side]), W(J['el_' + side]), 0.062 * s, 0.055 * s, top, n=6)
        g.rod(W(J['el_' + side]), W(J['wr_' + side]), 0.05 * s, 0.042 * s, skin if pose == 'seated' and False else top, n=6)
        g.sphere(W(J['wr_' + side]), 0.052 * s, skin, nu=6, nv=4)
    # head (turned and tilted toward what it looks at), face side a touch lighter
    hx, hy, hz = J['head']
    ht = head_turn
    hc = W((hx, hy, hz))
    g.sphere(hc, 0.115 * s, skin, nu=12, nv=8, sz=1.12)
    # nose / face direction marker so the head reads as facing somewhere
    fd = (math.cos(yaw + ht) * math.cos(head_tilt), math.sin(yaw + ht) * math.cos(head_tilt), math.sin(head_tilt))
    g.sphere((hc[0] + fd[0] * 0.10 * s, hc[1] + fd[1] * 0.10 * s, hc[2] - 0.01 * s + fd[2] * 0.1 * s), 0.035 * s, skin, nu=6, nv=4)
    # eyes: two dark dots
    side = (-math.sin(yaw + ht), math.cos(yaw + ht))
    for sgn in (-1, 1):
        e = (hc[0] + fd[0] * 0.105 * s + side[0] * 0.042 * s * sgn, hc[1] + fd[1] * 0.105 * s + side[1] * 0.042 * s * sgn, hc[2] + 0.025 * s + fd[2] * 0.1 * s)
        g.sphere(e, 0.016 * s, lin('#2A2220'), nu=6, nv=4)
    # hair: a mass behind and on top; style adds a bun, curls or a fringe
    back = (-fd[0], -fd[1])
    g.sphere((hc[0] + back[0] * 0.03 * s, hc[1] + back[1] * 0.03 * s, hc[2] + 0.035 * s), 0.122 * s, hair, nu=12, nv=8, sz=1.0,
             flat_bottom=-0.02 * s)
    if c['style'] == 'bun':
        g.sphere((hc[0] + back[0] * 0.12 * s, hc[1] + back[1] * 0.12 * s, hc[2] + 0.09 * s), 0.06 * s, hair, nu=8, nv=5)
    if c['style'] == 'curls':
        for k in range(6):
            an = 2 * math.pi * k / 6
            g.sphere((hc[0] + math.cos(an) * 0.1 * s, hc[1] + math.sin(an) * 0.1 * s, hc[2] + 0.06 * s), 0.055 * s, hair, nu=6, nv=4)
    if c['style'] == 'bob':
        g.sphere((hc[0] + back[0] * 0.04 * s, hc[1] + back[1] * 0.04 * s, hc[2] - 0.03 * s), 0.13 * s, hair, nu=10, nv=6, sz=0.9)
    return W


def hand_pos(who, pos, yaw, side='r', pose='seated', arms='rest', scale=1.0):
    c = CAST[who]; s = c['h'] / 1.65 * scale
    a = ARMS[arms]['wr_' + side]
    if pose != 'seated' and arms in ('typing', 'laptop', 'paper', 'postcard', 'dish', 'phone_hold', 'phone_ear', 'chin', 'card_up'):
        a = (a[0], a[1], a[2] + 0.42)
    cy, sy = math.cos(yaw), math.sin(yaw)
    return (pos[0] + (a[0] * cy - a[1] * sy) * s, pos[1] + (a[0] * sy + a[1] * cy) * s, pos[2] + a[2] * s)


def head_pos(who, pos, yaw, pose='seated', scale=1.0):
    c = CAST[who]; s = c['h'] / 1.65 * scale
    a = (SEATED if pose == 'seated' else STAND)['head']
    cy, sy = math.cos(yaw), math.sin(yaw)
    return (pos[0] + (a[0] * cy - a[1] * sy) * s, pos[1] + (a[0] * sy + a[1] * cy) * s, pos[2] + a[2] * s)


def reach(who, pos, yaw, target, side='r', pose='standing', tip=0.10, scale=1.0):
    """an arms preset whose wrist on 'side' puts a held marker's tip (tip m beyond the wrist, along the facing) at target"""
    c = CAST[who]; sc = c['h'] / 1.65 * scale
    cy, sy = math.cos(yaw), math.sin(yaw)
    w = (target[0] - tip * cy - pos[0], target[1] - tip * sy - pos[1], target[2] - pos[2])
    bx = (w[0] * cy + w[1] * sy) / sc; by = (-w[0] * sy + w[1] * cy) / sc; bz = w[2] / sc
    J = SEATED if pose == 'seated' else STAND
    sh = J['sh_' + side]
    el = ((sh[0] + bx) / 2 + 0.06, (sh[1] + by) / 2 + (0.08 if side == 'l' else -0.08), (sh[2] + bz) / 2 - 0.12)
    other = 'l' if side == 'r' else 'r'
    rest = ARMS['rest']
    a = {'el_' + side: el, 'wr_' + side: (bx, by, bz), 'el_' + other: rest['el_' + other], 'wr_' + other: rest['wr_' + other]}
    if pose == 'seated':
        a = {k: (v[0] - 0.03, v[1], v[2] + 0.42) if k.endswith(other) else v for k, v in a.items()}
    name = 'dyn_%s_%s' % (who, side)
    ARMS[name] = a
    return name
