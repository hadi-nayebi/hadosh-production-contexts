#!/usr/bin/env python3
"""J0098 / P078: build B082a-B082d "steps live in local maps" into the stretch fragment b082a-082d.json.
Follows plans/plan/PLN-P057-b082-visual-story.md (S1-S7). Generator = data only: it writes JSON (fragment nodes,
space, styles, cues, assets) + one muse-polylines/1 data asset + copies the chip/tag images. The player stays generic.
Every key is on a voice cue v-B082a..d (+ offset from the measured Ravi take's word onsets), so P068's retime is 4 numbers.
Seeded data (seed 57), fabricated / illustrative positions (arc doc: honest "nearly parallel", jitter <= 4 deg)."""
import json, math, random, pathlib, shutil, sys
from PIL import Image

JOB = pathlib.Path(__file__).resolve().parent.parent / 'J0098-b082-build'   # J0115 (P078-R) edits; worktree stays J0098's
WT = JOB / 'wt'
import os
PAR = json.loads(os.environ.get('B082PAR') or (pathlib.Path(__file__).resolve().parent / 'params.json').read_text())   # J0115 tuned values
def PV(k, d): return PAR.get(k, d)
SC = WT / 'system/scenes'
FRAG = SC / 'section-zero/b082a-082d.json'
ROOT = SC / 'section-zero-b001-035.final.json'
SRC_AS = pathlib.Path.home() / 'workspace/section-zero/polish/pipeline/jobs/J0079-p057/system/scenes/proto/assets'
ADIR_REL = 'assets/opening/muse/b082a-082d'
ADIR = SC / ADIR_REL
W, H = 1280, 720
SPACE = 's082'

# ---- measured Ravi takes (P064, J0084 wav/B082x_voice.wav; word onsets by faster-whisper base.en, words.json) ----
TAKE = {'B082a': 7.210, 'B082b': 5.328, 'B082c': 4.131, 'B082d': 5.142}
GAP = 0.60
V0 = 557.455   # B082a start in the P066 timeline (P068 rewrites the four v- cues once)
VC = {}
t = V0
for b in ('B082a', 'B082b', 'B082c', 'B082d'):
    VC[b] = round(t, 3); t += TAKE[b] + GAP
END = round(VC['B082d'] + TAKE['B082d'], 3)
A, B, C, D = (f'v-{b}' for b in ('B082a', 'B082b', 'B082c', 'B082d'))
FILM_LAG = 2.133333   # root.clock: after 33.466 s the film (root subtree) runs 2.1333 s behind scene time
def T(cue, off): return ['f' + cue[1:], round(off, 3)]      # node/prim tracks run on the FILM clock -> f- cue aliases
def TV(cue, off): return [cue, round(off, 3)]               # space camera/points run on scene time -> v- cues

# ---------- tiny vector kit (same as gen_p057) ----------
def add(a, b): return [a[i] + b[i] for i in range(3)]
def sub(a, b): return [a[i] - b[i] for i in range(3)]
def mul(a, k): return [x * k for x in a]
def dot(a, b): return sum(a[i] * b[i] for i in range(3))
def cross(a, b): return [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]]
def norm(a): l = math.sqrt(dot(a, a)); return [x / l for x in a]
def rot(v, axis, deg):
    k = norm(axis); c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return add(add(mul(v, c), mul(cross(k, v), s)), mul(k, dot(k, v) * (1 - c)))
def tangent_basis(n):
    n = norm(n); a = [0, 0, 1] if abs(n[2]) < 0.9 else [1, 0, 0]
    e1 = norm(cross(a, n)); e2 = cross(n, e1); return e1, e2
def R3(v): return [round(x, 5) for x in v]
def lerp(a, b, u): return [a[i] + (b[i] - a[i]) * u for i in range(3)]

class Cam:
    def __init__(s, eye, target, fov=40):
        s.eye = eye; s.view = norm(sub(target, eye)); s.right = norm(cross(s.view, [0, 0, 1])); s.up = cross(s.right, s.view)
        s.f = (H / 2) / math.tan(math.radians(fov) / 2)
    def p(s, P):
        v = sub(P, s.eye); d = dot(v, s.view)
        return (W / 2 + s.f * dot(v, s.right) / d, H / 2 - s.f * dot(v, s.up) / d, d)

BR = {'people': norm([0.30, -0.82, 0.48]), 'make': norm([-0.66, -0.70, 0.12]), 'do': norm([0.82, -0.42, -0.30]),
      'nature': norm([-0.35, 0.55, 0.75]), 'qualities': norm([0.45, 0.65, -0.55]), 'time': norm([-0.55, 0.35, -0.75])}
DOT = {'people': '#7d6446', 'make': '#6e5a38', 'do': '#5d6448', 'nature': '#66704c', 'qualities': '#7a6a58', 'time': '#6a6258'}
STEP = {'gender': ('#803a18', '#965a2d'), 'plural': ('#2e5a3a', '#5e8a64'), 'past': ('#2f4a6e', '#5f7aa0')}
HALO = '#ece2cc'

def styles():
    def arrow(col, halo):
        return {'strokes': [{'color': halo, 'width': 9, 'cap': 'round', 'opacity': .45, 'blur': 3},
                            {'color': col, 'width': 4.5, 'cap': 'butt'}],
                'head': {'shape': 'triangle', 'length': 17, 'width': 14, 'fill': col, 'stroke': {'color': col, 'width': 1}},
                'widthMode': 'depth', 'kMin': .35, 'kMax': 1.7}
    st = {f'b082-step-{k}': arrow(*v) for k, v in STEP.items()}
    st['b082-axis'] = {'strokes': [{'color': '#585442', 'width': 1.6, 'cap': 'round', 'opacity': .7}], 'widthMode': 'depth', 'kMin': .5, 'kMax': 1.6}
    st['b082-leader'] = {'strokes': [{'color': '#585442', 'width': 1.5, 'dash': '6 4'}]}
    # existing arrow look (SPACE3D.md §6 arrow-direction) for the three boat/houseboat/house arrows at the end
    st['b082-arrow-direction'] = {'strokes': [{'color': '#5f3e16', 'width': 6, 'cap': 'butt'}, {'color': '#a67e4c', 'width': 1.6, 'dy': -0.9}],
                                  'head': {'shape': 'triangle', 'length': 16, 'width': 13, 'fill': '#7a542c', 'stroke': {'color': '#5f3e16', 'width': 1}}}
    return st

def jitter(v, rng, deg):
    ax = norm([rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1)]); return rot(v, ax, rng.uniform(-deg, deg))

def fade(t0, t1, v0=0, v1=1, ease='standard'): return [[t0, v0], [t1, v1, ease]]

# ===================================================================================================
def build():
    rng = random.Random(57)
    P, M, Dd = BR['people'], BR['make'], BR['do']
    pe1, pe2 = tangent_basis(P); me1, me2 = tangent_basis(M); de1, de2 = tangent_basis(Dd)
    sG = mul(norm(add(pe1, mul(pe2, 0.25))), 0.15)
    sP = mul(norm(cross(M, norm(add(me2, mul(me1, 0.6))))), 0.15)   # across the make arm, so the kf2 camera sees it side-on
    sT = mul(norm(add(de1, mul(de2, 0.5))), 0.15)
    pts, prims, fills, labels = {}, [], {}, []   # labels: (id, point, asset, offset, h, opacity track)

    def local_map(mid, c, r, kind, svec, a_off, op_halo, op_items, draw=None, axes=True):
        n = norm(c); e1, e2 = tangent_basis(n)
        a = add(add(c, a_off), mul(n, 0.012)); b = add(a, svec); cc = add(c, mul(n, 0.004)); cd = add(c, mul(n, -0.03))
        pts[f'{mid}-a'] = R3(a); pts[f'{mid}-b'] = R3(b); pts[f'{mid}-c'] = R3(cc)
        fills[mid] = ([R3(add(cd, add(mul(e1, r * math.cos(t)), mul(e2, r * 0.82 * math.sin(t))))) for t in [2 * math.pi * i / 40 for i in range(40)]], op_halo)
        if axes:
            prims.append({'id': f'{mid}-frame', 'kind': 'frame', 'at': f'{mid}-c', 'axes': [R3(e1), R3(e2), R3(n)], 'length': round(r * 0.42, 4),
                          'style': 'b082-axis', 'tracks': {'opacity': scale_track(op_halo, 0.55)}})
        prims.append({'id': f'{mid}-dots', 'kind': 'dots', 'names': [f'{mid}-a', f'{mid}-b'], 'dotPx': 4.2, 'fill': '#3a2a18',
                      'widthMode': 'depth', 'kMin': .5, 'kMax': 1.8, 'tracks': {'opacity': op_items}})
        if draw is not None:
            prims.append({'id': f'{mid}-step', 'kind': 'arrow', 'from': f'{mid}-a', 'to': f'{mid}-b', 'style': f'b082-step-{kind}',
                          'tracks': {'draw': draw, 'opacity': op_items}})
        return a, b

    def scale_track(tr, k): return [[x[0], round(x[1] * k, 3)] + x[2:] for x in tr]

    # ---------------- S1: three tiny flicks on "steps" (plants "a step is an arrow with a colour") ----------------
    for i, (kind, cdir, sv, off) in enumerate((('gender', P, sG, 0.15), ('plural', M, sP, 0.42), ('past', Dd, sT, 0.69))):
        c = mul(norm(add(cdir, mul(tangent_basis(cdir)[0], 0.18))), 1.03)
        pts[f'fl{i}-a'] = R3(sub(c, mul(sv, 0.5))); pts[f'fl{i}-b'] = R3(add(c, mul(sv, 0.5)))
        prims.append({'id': f'fl{i}', 'kind': 'arrow', 'from': f'fl{i}-a', 'to': f'fl{i}-b', 'style': f'b082-step-{kind}',
                      'tracks': {'draw': [[T(A, off), 0], [T(A, off + 0.28), 1, 'decelerate']],
                                 'opacity': [[T(A, off), 1], [T(A, off + 0.55), 1], [T(A, off + 1.05), 0, 'standard']]}})

    # ---------------- S2/S3: people branch, three local maps along the arm ----------------
    arm = norm(add(pe2, mul(pe1, -0.35)))
    cs = [mul(norm(add(P, mul(arm, -0.30 + 0.30 * k))), 1.06) for k in range(3)]
    svs = [sG, jitter(sG, rng, 4), jitter(sG, rng, 4)]
    leave_people = (T(B, 0.15), T(B, 0.95))
    def people_op(t_in, full, after):   # opens, holds, dims while we stay, ghosts when we leave, gone in S6
        return [[T(A, t_in), 0], [T(A, t_in + 0.6), full, 'standard'], [T(A, 4.55), full], [T(A, 4.95), after, 'standard'],
                [leave_people[0], after], [leave_people[1], round(after * 0.5, 3), 'standard'], [T(B, PV('gh0', 3.3)), round(after * 0.5, 3)], [T(B, PV('gh1', 3.9)), 0, 'standard']]
    halo_ops = [people_op(1.75, 0.75, 0.7), [[T(A, 4.15), 0], [T(A, 4.75), 0.75, 'standard'], [leave_people[0], 0.75], [leave_people[1], 0.38, 'standard'], [T(B, PV('gh0', 3.3)), 0.38], [T(B, PV('gh1', 3.9)), 0, 'standard']],
                [[T(A, 5.75), 0], [T(A, 6.3), 0.5, 'standard'], [leave_people[0], 0.5], [leave_people[1], 0.25, 'standard'], [T(B, PV('gh0', 3.3)), 0.25], [T(B, PV('gh1', 3.9)), 0, 'standard']]]
    item_ops = [[[T(A, 2.0), 0], [T(A, 2.4), 1, 'standard'], [T(A, 4.55), 1], [T(A, 4.95), 0.6, 'standard'], [leave_people[0], 0.6], [leave_people[1], 0.35, 'standard'], [T(B, PV('gh0', 3.3)), 0.35], [T(B, PV('gh1', 3.9)), 0, 'standard']],
                [[T(A, 4.3), 0], [T(A, 4.6), 1, 'standard'], [T(A, 6.0), 1], [T(A, 6.4), 0.75, 'standard'], [leave_people[0], 0.75], [leave_people[1], 0.4, 'standard'], [T(B, PV('gh0', 3.3)), 0.4], [T(B, PV('gh1', 3.9)), 0, 'standard']],
                [[T(A, 5.95), 0], [T(A, 6.3), 0.85, 'standard'], [leave_people[0], 0.85], [leave_people[1], 0.4, 'standard'], [T(B, PV('gh0', 3.3)), 0.4], [T(B, PV('gh1', 3.9)), 0, 'standard']]]
    ab = []
    for k in range(3):
        ab.append(local_map(f'pm{k}', cs[k], 0.135, 'gender', svs[k], add(mul(svs[k], -0.5), mul(arm, 0.035)), halo_ops[k], item_ops[k],
                            draw=[[T(A, 3.15), 0], [T(A, 3.62), 1, 'decelerate']] if k == 0 else None))
    # S3: the SAME amber arrow lifts off map 1 and glides, keeping its orientation, onto brother->sister, then a copy onto king->queen
    pts['cp1-a'] = [[TV(A, 4.25), R3(ab[0][0])], [TV(A, 5.05), R3(ab[1][0]), 'standard']]
    pts['cp1-b'] = [[TV(A, 4.25), R3(ab[0][1])], [TV(A, 5.05), R3(ab[1][1]), 'standard']]
    pts['cp2-a'] = [[TV(A, 5.9), R3(ab[1][0])], [TV(A, 6.68), R3(ab[2][0]), 'standard']]
    pts['cp2-b'] = [[TV(A, 5.9), R3(ab[1][1])], [TV(A, 6.68), R3(ab[2][1]), 'standard']]
    prims.append({'id': 'cp1', 'kind': 'arrow', 'from': 'cp1-a', 'to': 'cp1-b', 'style': 'b082-step-gender',
                  'tracks': {'opacity': [[T(A, 4.2), 0], [T(A, 4.35), 1, 'standard'], [T(A, 6.0), 1], [T(A, 6.4), 0.85, 'standard']] + item_ops[1][4:]}})
    prims.append({'id': 'cp2', 'kind': 'arrow', 'from': 'cp2-a', 'to': 'cp2-b', 'style': 'b082-step-gender',
                  'tracks': {'opacity': [[T(A, 5.85), 0], [T(A, 6.0), 0.85, 'standard']] + item_ops[2][2:]}})
    chip = lambda w: f'J0098-chip-{w}'
    for k, (wa, wb, ta, tb, h) in enumerate((('man', 'woman', 2.95, 3.45, 66), ('brother', 'sister', 4.45, 4.95, 66), ('king', 'queen', 6.05, 6.55, 64))):
        op = item_ops[k]
        mid = op[2:[i for i, x in enumerate(op) if x[0] == leave_people[0]][0] + 1]   # J0115: keys up to the leave only (later ghost keys broke order)
        hold = mid[-1][1]
        tail = [[leave_people[1], 0, 'standard']]
        oa = [[T(A, ta), 0], [T(A, ta + 0.3), op[1][1], 'standard']] + mid + tail
        ob = [[T(A, tb), 0], [T(A, tb + 0.3), op[1][1], 'standard']] + mid + tail
        labels.append((f'lab-{wa}', f'pm{k}-a', chip(wa), (-92, 46), h, oa))
        labels.append((f'lab-{wb}', f'pm{k}-b', chip(wb), (96, -44), h, ob))
    pts['tag-people'] = R3(mul(add(cs[0], mul(arm, -0.13)), 1.06))
    tag_people_op = [[T(A, 1.7), 0], [T(A, 2.1), 0.95, 'standard'], [T(A, PV('tp0', 4.45)), 0.95], [T(A, PV('tp1', 4.85)), 0, 'standard']]   # J0115: out before the camera leaves it (was B+0.95)

    # ---------------- S4: things people make, boat -> boats (+ ghost house -> houses) ----------------
    marm = norm(add(me2, mul(me1, 0.6)))
    cB = mul(M, 1.06); cH = mul(norm(add(M, mul(marm, 0.32))), 1.06)
    leave_make = (T(B, 3.35), T(B, 4.0))
    mk_halo = [[T(B, 1.15), 0], [T(B, 1.7), 0.75, 'standard'], [leave_make[0], 0.75], [leave_make[1], 0.4, 'standard'], [T(B, PV('gm0', 4.05)), 0.4], [T(B, PV('gm1', 4.45)), 0, 'standard']]
    mk_item = [[T(B, 1.3), 0], [T(B, 1.7), 1, 'standard'], [leave_make[0], 1], [leave_make[1], 0.45, 'standard'], [T(B, PV('gm0', 4.05)), 0.45], [T(B, PV('gm1', 4.45)), 0, 'standard']]
    mk1_halo = [[T(B, 2.85), 0], [T(B, 3.3), 0.45, 'standard'], [leave_make[0], 0.45], [leave_make[1], 0.3, 'standard'], [T(B, PV('gm0', 4.05)), 0.3], [T(B, PV('gm1', 4.45)), 0, 'standard']]
    mk1_item = [[T(B, 2.95), 0], [T(B, 3.35), 0.8, 'standard'], [leave_make[0], 0.8], [leave_make[1], 0.4, 'standard'], [T(B, PV('gm0', 4.05)), 0.4], [T(B, PV('gm1', 4.45)), 0, 'standard']]
    local_map('mk0', cB, 0.14, 'plural', sP, add(mul(sP, -0.5), mul(marm, -0.02)), mk_halo, mk_item, draw=[[T(B, 2.25), 0], [T(B, 2.7), 1, 'decelerate']])
    local_map('mk1', cH, 0.12, 'plural', jitter(sP, rng, 4), mul(sP, -0.5), mk1_halo, mk1_item, draw=[[T(B, 2.95), 0], [T(B, 3.35), 1, 'decelerate']])
    labels.append(('lab-boat', 'mk0-a', chip('boat'), (-92, 50), 66, [[T(B, 2.05), 0], [T(B, 2.35), 1, 'standard']] + mk_item[2:3] + [[T(B, PV('mkc1', 3.6)), 0, 'standard']]))
    labels.append(('lab-boats', 'mk0-b', chip('boats'), (96, -48), 66, [[T(B, 2.5), 0], [T(B, 2.8), 1, 'standard']] + mk_item[2:3] + [[T(B, PV('mkc1', 3.6)), 0, 'standard']]))
    if PV('ghostchips', 0): labels.append(('lab-house', 'mk1-a', chip('house'), (-80, 42), 64, [[T(B, 2.95), 0], [T(B, 3.25), 0.8, 'standard']] + mk1_item[2:3] + [[leave_make[1], 0, 'standard']]))
    if PV('ghostchips', 0): labels.append(('lab-houses', 'mk1-b', chip('houses'), (84, -40), 64, [[T(B, 3.05), 0], [T(B, 3.35), 0.8, 'standard']] + mk1_item[2:3] + [[leave_make[1], 0, 'standard']]))
    pts['tag-make'] = R3(mul(add(cB, mul(marm, -0.17)), 1.05))
    tag_make_op = [[T(B, PV('tm0', 1.1)), 0], [T(B, PV('tm0', 1.1) + 0.4), 0.95, 'standard'], [leave_make[0], 0.95], [T(B, PV('mkc1', 3.6)), 0, 'standard']]

    # ---------------- S5: things people do, sail -> sailed (+ ghost row -> rowed) ----------------
    darm = norm(add(de2, mul(de1, 0.6)))
    cS = mul(Dd, 1.06); cR = mul(norm(add(Dd, mul(darm, 0.32))), 1.06)
    do_halo = [[T(B, 3.35), 0], [T(B, 3.9), 0.75, 'standard'], [T(C, 0.1), 0.75], [T(C, 0.7), 0, 'standard']]
    do_item = [[T(B, 3.5), 0], [T(B, 3.9), 1, 'standard'], [T(C, 0.1), 1], [T(C, 0.6), 0, 'standard']]
    do1_halo = [[T(B, 4.9), 0], [T(B, 5.3), 0.45, 'standard'], [T(C, 0.1), 0.45], [T(C, 0.7), 0, 'standard']]
    do1_item = [[T(B, 5.0), 0], [T(B, 5.35), 0.8, 'standard'], [T(C, 0.1), 0.8], [T(C, 0.6), 0, 'standard']]
    local_map('do0', cS, 0.14, 'past', sT, add(mul(sT, -0.5), mul(darm, -0.02)), do_halo, do_item, draw=[[T(B, 4.45), 0], [T(B, 4.9), 1, 'decelerate']])
    local_map('do1', cR, 0.12, 'past', jitter(sT, rng, 4), mul(sT, -0.5), do1_halo, do1_item, draw=[[T(B, 5.05), 0], [T(B, 5.45), 1, 'decelerate']])
    labels.append(('lab-sail', 'do0-a', chip('sail'), (-90, 50), 66, [[T(B, 4.3), 0], [T(B, 4.6), 1, 'standard']] + do_item[2:3] + [[T(C, 0.45), 0, 'standard']]))
    labels.append(('lab-sailed', 'do0-b', chip('sailed'), (98, -48), 66, [[T(B, 4.72), 0], [T(B, 5.02), 1, 'standard']] + do_item[2:3] + [[T(C, 0.45), 0, 'standard']]))
    if PV('ghostchips', 0): labels.append(('lab-row', 'do1-a', chip('row'), (-78, 42), 64, [[T(B, 5.0), 0], [T(B, 5.3), 0.8, 'standard']] + do1_item[2:3] + [[T(C, 0.45), 0, 'standard']]))
    if PV('ghostchips', 0): labels.append(('lab-rowed', 'do1-b', chip('rowed'), (84, -40), 64, [[T(B, 5.1), 0], [T(B, 5.4), 0.8, 'standard']] + do1_item[2:3] + [[T(C, 0.45), 0, 'standard']]))
    pts['tag-do'] = R3(mul(add(cS, mul(darm, -0.17)), 1.05))
    tag_do_op = [[T(B, PV('td0', 3.3)), 0], [T(B, PV('td0', 3.3) + 0.4), 0.95, 'standard'], [T(C, 0.05), 0.95], [T(C, 0.5), 0, 'standard']]

    # ---------------- S6: pull back, a dozen local maps; arrows draw in three colour waves on "one direction" ----------------
    s6_halo = [[T(C, 0.1), 0], [T(C, 0.6), 0.7, 'standard'], [T(D, 0.3), 0.7], [T(D, 0.8), 0, 'standard']]
    s6_item = [[T(C, 0.1), 0], [T(C, 0.6), 1, 'standard'], [T(D, 0.3), 1], [T(D, 0.8), 0, 'standard']]
    groups = [('people', P, sG, 'gender', 0.64), ('make', M, sP, 'plural', 0.89), ('do', Dd, sT, 'past', 1.14)]
    for gi, (gname, cdir, sv0, kind, w0) in enumerate(groups):
        e1, e2 = tangent_basis(cdir); spread = 0.38 if gname == 'do' else 0.30
        for j in range(4):
            ang = 2 * math.pi * j / 4 + gi
            c = mul(norm(add(cdir, add(mul(e1, spread * math.cos(ang)), mul(e2, spread * math.sin(ang))))), 1.05)
            local_map(f'g{gi}{j}', c, 0.10, kind, jitter(sv0, rng, 4), mul(sv0, -0.5), s6_halo, s6_item,
                      draw=[[T(C, w0 + 0.03 * j), 0], [T(C, w0 + 0.03 * j + 0.3), 1, 'decelerate']], axes=False)
        pts[f'tag6-{gname}'] = R3(mul(cdir, 1.42))
    tag6_op = [[T(C, PV('t6', 0.3)), 0], [T(C, PV('t6', 0.3) + 0.5), 0.95, 'standard'], [T(D, 0.3), 0.95], [T(D, 0.8), 0, 'standard']]

    # ---------------- S7: thin it out -> spokes -> reduce -> boat / houseboat / house ----------------
    fams = [{'count': 120, 'seed': 100 + i, 'color': DOT[k], 'around': R3(v)} for i, (k, v) in enumerate(BR.items())]
    fams.append({'count': 260, 'seed': 99, 'color': '#8a7a62'})
    NDOTS = 980
    ball = {'id': 'ball', 'kind': 'sphereDots', 'center': [0, 0, 0], 'radius': 1, 'families': fams, 'spread': 0.62, 'dotPx': 2.4,
            'tracks': {'opacity': [[T(A, -0.45), 0], [T(A, 0.05), 0.85, 'standard'], [T(D, 3.0), 0.85], [T(D, 3.6), 0.35, 'standard']],
                       'lift': [[T(D, 1.1), 0], [T(D, 1.95), 1, 'standard'], [T(D, 2.6), 1], [T(D, 3.4), 0, 'standard']],
                       'reduce': [[T(D, 2.5), NDOTS], [T(D, 3.4), 60, 'standard']]}}
    prims.insert(0, ball)
    hb = mul(norm(add(M, mul(marm, 0.20))), 1.0); bo = mul(norm(add(M, mul(marm, -0.05))), 1.0); ho = mul(norm(add(M, mul(marm, 0.48))), 1.0)
    pts.update({'end-boat': R3(bo), 'end-houseboat': R3(hb), 'end-house': R3(ho), 'end-o': [0, 0, 0]})
    for nm, t0 in (('boat', 3.25), ('houseboat', 3.5), ('house', 3.75)):
        prims.append({'id': f'end-{nm}-arrow', 'kind': 'arrow', 'from': 'end-o', 'to': f'end-{nm}', 'style': 'b082-arrow-direction',
                      'tracks': {'draw': [[T(D, t0), 0], [T(D, t0 + 0.5), 1, 'decelerate']]}})
    for nm, t0, off in (('boat', 3.62, tuple(PV('off_eb', (-96, 40)))), ('houseboat', 4.05, tuple(PV('off_ehb', (0, -58)))), ('house', 4.6, tuple(PV('off_eh', (96, 40))))):
        asset = 'chip-houseboat' if nm == 'houseboat' else chip(nm)
        labels.append((f'lab-end-{nm}', f'end-{nm}', asset, off, 66, [[T(D, t0), 0], [T(D, t0 + 0.3), 1, 'standard']]))

    # ---------------- halos: one polylineSet, every fill its own opacity track (arrows drawn in front by depth) ----------------
    poly = {'format': 'muse-polylines/1', 'sets': {'halos': []}, 'fills': {'halos': {k: v[0] for k, v in fills.items()}}}
    ADIR.mkdir(parents=True, exist_ok=True)
    (ADIR / 'J0098-b082-halos.json').write_text(json.dumps(poly))
    halo = {'id': 'halos', 'kind': 'polylineSet', 'asset': 'b082-halos', 'set': 'halos',
            'fills': {k: {'color': HALO, 'glow': 22, 'tracks': {'opacity': v[1]}} for k, v in fills.items()}}
    prims.insert(1, halo)

    # ---------------- camera: one continuous move, never stops (non-uniform Catmull-Rom through shot poses, sampled at 8 Hz) ----------------
    def pose_close(c_list, a_dir, back=1.05, en=0.75, side_k=-0.85, along=-0.55):
        n1 = norm(c_list[1]); a1 = norm(sub(c_list[2], c_list[0])); side = norm(cross(n1, a1))
        tgt = add(c_list[1], add(mul(a1, 0.03), mul(side, 0.03)))
        eye = add(c_list[1], add(mul(n1, en), add(mul(side, side_k), mul(a1, along))))
        return add(tgt, mul(sub(eye, tgt), back)), tgt
    def pose_pair(c0, c1, back=1.05):
        cm = mul(add(c0, c1), 0.5); n2 = norm(cm); a2 = norm(sub(c1, c0)); side2 = norm(cross(n2, a2))
        eye = add(cm, add(mul(n2, 0.42), add(mul(side2, -0.45), mul(a2, -0.42)))); tgt = add(cm, mul(a2, -0.1))
        return add(tgt, mul(sub(eye, tgt), back)), tgt
    e_kf1, t_kf1 = pose_close(cs, arm, back=1.10)
    # S2: a little earlier along the arm, centred between map 1 and map 2
    e_s2 = add(e_kf1, mul(sub(cs[0], cs[1]), 0.45)); t_s2 = add(t_kf1, mul(sub(cs[0], cs[1]), 0.45))
    e_s3b = add(e_kf1, mul(sub(cs[2], cs[1]), 0.45)); t_s3b = add(t_kf1, mul(sub(cs[2], cs[1]), 0.45))
    e_s3b = add(t_s3b, mul(sub(e_s3b, t_s3b), 1.12))   # kf1 fix: dolly back so the lowest halo + chip stay in frame
    e_kf2, t_kf2 = pose_pair(cB, cH, PV('back_pair', 1.05)); e_do, t_do = pose_pair(cS, cR, PV('back_pair', 1.05))
    wide_eye = [0.15, -3.55, 0.55]; wide_tgt = [0.05, 0, -0.02]
    e_kf3 = rot(wide_eye, [0, 0, 1], 25); t_kf3 = rot(wide_tgt, [0, 0, 1], 25)      # turn the ball ~25 deg so "do" faces us (P057 §7)
    e_kf3b = rot(e_kf3, [0, 0, 1], 8)
    e_start = mul(norm(add(norm(rot(wide_eye, [0, 0, 1], -10)), mul(P, 0.25))), 3.7); t_start = [0.0, 0.0, 0.0]
    e_s1 = mul(norm(add(norm(e_start), mul(norm(e_s2), 1.2))), 2.4); t_s1 = mul(P, 0.6)
    def over(e, k=1.25):   # great-circle bridge between arms: lift the eye outward so the path never cuts through the ball
        return mul(norm(e), max(k * 1.0, math.sqrt(dot(e, e))))
    e_b1 = over(lerp(e_s3b, e_kf2, 0.5), 2.2); t_b1 = lerp(t_s3b, t_kf2, 0.5)
    e_b2 = over(lerp(e_kf2, e_do, 0.5), 2.1); t_b2 = lerp(t_kf2, t_do, 0.5)
    e_end0 = mul(norm(add(norm(e_kf3b), mul(M, 0.6))), 3.1); t_end0 = mul(M, 0.25)
    mid_end = mul(add(add(bo, hb), ho), 1 / 3)
    nM = norm(mid_end); sideM = norm(cross(nM, [0, 0, 1]))
    e_end = add(mul(nM, PV('end_n', 2.45)), add(mul(sideM, PV('end_s', 0.9)), [0, 0, 0.35])); t_end = mul(nM, 0.48)
    e_end2 = rot(e_end, [0, 0, 1], 4); t_end2 = t_end
    abs_t = lambda cue, off: VC[cue.replace('v-', '')] + off
    keys = [(abs_t(A, -0.5), e_start, t_start), (abs_t(A, 1.5), e_s1, t_s1), (abs_t(A, 3.3), e_s2, t_s2), (abs_t(A, 5.3), e_kf1, t_kf1),
            (abs_t(A, 7.0), e_s3b, t_s3b), (abs_t(B, 1.0), e_b1, t_b1), (abs_t(B, PV('k_kf2', 2.5)), e_kf2, t_kf2), (abs_t(B, PV('k_b2', 3.55)), e_b2, t_b2),
            (abs_t(B, PV('k_do', 4.9)), e_do, t_do), (abs_t(C, PV('k_kf3', 1.0)), e_kf3, t_kf3), (abs_t(C, 4.2), e_kf3b, t_kf3), (abs_t(D, 2.2), e_end0, t_end0),
            (abs_t(D, 4.4), e_end, t_end), (END + 0.6, e_end2, t_end2)]
    def cr(i, comp):   # non-uniform Catmull-Rom tangent (finite differences in time)
        if i == 0 or i == len(keys) - 1:
            j0, j1 = (0, 1) if i == 0 else (i - 1, i)
            return mul(sub(keys[j1][comp], keys[j0][comp]), 0.35 / (keys[j1][0] - keys[j0][0]))   # keep moving at the ends (no stop)
        return mul(sub(keys[i + 1][comp], keys[i - 1][comp]), 1 / (keys[i + 1][0] - keys[i - 1][0]))
    eye_k, tgt_k = [], []
    t0s = keys[0][0]; t1s = keys[-1][0]
    n = int((t1s - t0s) * 8) + 1
    for s in range(n + 1):
        tt = t0s + (t1s - t0s) * s / n
        i = max(k for k in range(len(keys) - 1) if keys[k][0] <= tt + 1e-9) if tt < t1s else len(keys) - 2
        ta, tb = keys[i][0], keys[i + 1][0]; h = tb - ta; u = (tt - ta) / h
        h00, h10, h01, h11 = 2*u**3 - 3*u**2 + 1, u**3 - 2*u**2 + u, -2*u**3 + 3*u**2, u**3 - u**2
        vals = []
        for comp in (1, 2):
            p0, p1 = keys[i][comp], keys[i + 1][comp]; m0, m1 = cr(i, comp), cr(i + 1, comp)
            vals.append([h00 * p0[d] + h10 * h * m0[d] + h01 * p1[d] + h11 * h * m1[d] for d in range(3)])
        e, tg = vals
        if math.sqrt(dot(e, e)) < 1.5: e = mul(norm(e), 1.5)     # never inside / grazing the ball
        eye_k.append([round(tt, 4), R3(e), 'linear']); tgt_k.append([round(tt, 4), R3(tg), 'linear'])
    camera = {'mode': 'lookat', 'fovY': 40, 'tracks': {'eye': eye_k, 'target': tgt_k}}

    # ---------------- nodes ----------------
    lab_nodes, lprims = [], []
    assets = {'b082-halos': {'src': f'{ADIR_REL}/J0098-b082-halos.json', 'why': 'halo outlines of the local maps (seeded data, J0098)'}}
    def add_img(asset_key):
        if asset_key == 'chip-houseboat' or asset_key in assets: return
        srcname = asset_key.replace('J0098-', '')
        shutil.copyfile(SRC_AS / f'{srcname}.webp', ADIR / f'{asset_key}.webp')
        assets[asset_key] = {'src': f'{ADIR_REL}/{asset_key}.webp', 'why': f'P057 chip/tag look (B031 chips), made by J0079, used by B082a-d'}
    def img_size(asset_key):
        if asset_key == 'chip-houseboat': return Image.open(SC / 'assets/opening/muse/final/chip-houseboat.webp').size
        return Image.open(ADIR / f'{asset_key}.webp').size
    for lid, pt, asset, (ox, oy), h, op in labels:
        add_img(asset); w0, h0 = img_size(asset); w = round(w0 * h / h0, 1)
        nid = f'b082-{lid}'
        lab_nodes.append({'id': nid, 'type': 'image', 'asset': asset, 'box': [0, 0, w, h], 'origin': [0.5, 0.5],
                          'anchor': {'space': SPACE, 'point': pt, 'offset': [ox, oy]}, 'tracks': {'opacity': op},
                          'why': 'word chip on a dashed leader beside its dot (labels attach to tips, P035 critique)'})
        fx = 0.5 - 0.5 * math.copysign(1, ox) * (abs(ox) > abs(oy)); fy = 0.5 - 0.5 * math.copysign(1, oy) * (abs(oy) >= abs(ox))
        lprims.append({'id': f'{nid}-ld', 'kind': 'leader', 'from': pt, 'to': {'node': nid, 'attach': [fx, fy]}, 'style': 'b082-leader',
                       'tracks': {'opacity': op}})
    for tname, pt, op, off in (('people', 'tag-people', tag_people_op, [0, 0]), ('things-people-make', 'tag-make', tag_make_op, PV('off_tm', [0, 70])),
                               ('things-people-do', 'tag-do', tag_do_op, PV('off_td', [0, 0])), ('people', 'tag6-people', tag6_op, PV('off_6p', [0, 0])),
                               ('things-people-make', 'tag6-make', tag6_op, PV('off_6m', [70, -40])), ('things-people-do', 'tag6-do', tag6_op, PV('off_6d', [40, 0]))):
        ak = f'J0098-tag-{tname}'; add_img(ak); w0, h0 = img_size(ak); h = 56
        lab_nodes.append({'id': f'b082-{pt}', 'type': 'image', 'asset': ak, 'box': [0, 0, round(w0 * h / h0, 1), h], 'origin': [0.5, 0.5],
                          'anchor': {'space': SPACE, 'point': pt, 'offset': off}, 'tracks': {'opacity': op},
                          'why': 'category caption in ink, no plate: says which local map we are in'})
    t_in, t_out = round(VC['B082a'] - 0.5, 3), round(END + 0.6, 3)
    film = {'id': 'b082-film', 'type': 'group', 'time': ['b082-in', 'b082-out'],
            'why': 'B082a-d: shared steps drawn inside local maps (PLN-P057 S1-S7), one space3d layer + anchored chips; rough pass (P078)',
            'children': [{'id': 'b082-bg', 'type': 'path', 'box': [0, 0, W, H],
                          'path': {'d': f'M0 0H{W}V{H}H0Z', 'fill': {'color': '#bcaf9b'}, 'strokes': []},
                          'tracks': {'opacity': [[T(A, -0.5), 0], [T(A, 0.0), 1, 'standard']]},
                          'why': 'the language-space stage (beige, as in the space3d look): the ball scene dissolves in over the previous picture'},
                         {'id': 'b082-world', 'type': 'space3d', 'space': SPACE, 'box': [0, 0, W, H], 'prims': prims + lprims,
                          'why': 'ball, local maps, step arrows, leaders; arrows sit 0.012 in front of the map plane, halos 0.03 behind'}] + lab_nodes}
    cues = {'b082-in': round(t_in - FILM_LAG, 4), 'b082-out': round(t_out - FILM_LAG, 4)}   # film-clock times (node time window)
    for b in VC: cues[f'v-{b}'] = VC[b]; cues[f'f-{b}'] = [f'v-{b}', -FILM_LAG]
    return film, {SPACE: {'camera': camera, 'points': pts}}, styles(), assets, cues

def main():
    film, spaces, st, assets, cues = build()
    frag = json.loads(FRAG.read_text())
    fs = json.loads((pathlib.Path.home() / 'workspace/section-zero/polish/plans/jobs/P062-full-video/final_script.json').read_text())
    rows = {r['id']: r for r in (fs if isinstance(fs, list) else fs.get('beats', fs.get('rows')))}
    vis = {'B082a': 'S1 three step flicks; S2 people local map opens, amber man->woman; S3 same arrow glides to brother->sister, copy to king->queen.',
           'B082b': 'S4 things-people-make map: green boat->boats (+ ghost house->houses); S5 things-people-do map: blue sail->sailed (+ ghost row->rowed).',
           'B082c': 'S6 pull back: a dozen local maps on three branches; arrows draw in three colour waves on "one direction".',
           'B082d': 'S7 halos close; dots lift into spokes on "hundreds of thousands of arrows"; reduce to a handful; boat / houseboat / house arrows + chips.'}
    ost = {'B082a': ['people', 'man', 'woman', 'brother', 'sister', 'king', 'queen'], 'B082b': ['things people make', 'boat', 'boats', 'house', 'houses', 'things people do', 'sail', 'sailed', 'row', 'rowed'],
           'B082c': ['people', 'things people make', 'things people do'], 'B082d': ['boat', 'houseboat', 'house']}
    for bt in frag['beats']:
        b = bt['id']; bt['written']['narration'] = rows[b]['text']
        bt['written']['on_screen_text'] = ost[b]; bt['written']['on_screen_text_note'] = 'chips/tags (images) anchored to space points (J0098)'
        bt['visual']['notes'] = vis[b] + ' Rough pass (P078/J0098), plan PLN-P057.'
        bt['visual']['layers'] = [{'layer': 'b082-film', 'why': vis[b]}]
        # beat windows stay P066's contiguous estimates (P068 owns the beat clock). The measured takes (21.81 s speech) do not
        # fit the 21.40 s estimate, so the v- cues currently run 2.2 s past B083's estimated start until P068 relays the timeline.
        bt['timing'] = f'measured Ravi take {TAKE[b]:.3f} s (P064 J0084); visuals keyed to cue v-{b} (now {VC[b]}); P068 sets the four v- cues to the placed clip starts'
    frag['nodes'] = {'in-film-b082a': [film]}
    frag['spaces'] = spaces; frag['styles'] = st; frag['assets'] = assets; frag['cues'] = cues
    frag['stretch']['build'] = 'J0098 (P078) rough pass + J0115 (P078-R) JSON-audit fixes: gen at plans/jobs/J0115-p078r/gen_b082.py (params.json), audit plans/jobs/J0115-p078r/audit.py'
    FRAG.write_text(json.dumps(frag, indent=1, ensure_ascii=False) + '\n')
    # root: three include slots for this fragment only (other stretches add theirs; generic slots for all = P066 follow-up)
    root = json.loads(ROOT.read_text())
    ch = root['root']['children']; inc = {'$include': 'section-zero/b082a-082d.json#/nodes/in-film-b082a'}
    if inc not in ch: ch.append(inc)
    for key in ('spaces', 'styles'):
        sec = root.setdefault(key, {}); lst = sec.setdefault('$include', [])
        ref = f'section-zero/b082a-082d.json#/{key}'
        if ref not in lst: lst.append(ref)
    ROOT.write_text(json.dumps(root, indent=1, ensure_ascii=False) + '\n')
    print(json.dumps({'cues': cues, 'end': END, 'prims': len(film['children'][1]['prims']), 'labels': len(film['children']) - 2}))

if __name__ == '__main__':
    main()
