"""Margin notes, fonts and the build/render harness for the storyboard scenes."""
import math
import os
import time
import numpy as np
import bpy
from gpdraw import Cam, Canvas, Font, setup_scene, FW, FH, MX, MY, W, H
import campath

FONTDIR = '/mnt/skills/examples/canvas-design/canvas-fonts/'
F = dict(
    lora=Font('/home/claude/q4/wt/assets/fonts/Lora-SemiBold.ttf', line_spacing=1.28),
    hand=Font(FONTDIR+'NothingYouCouldDo-Regular.ttf'),
    paper=Font(FONTDIR+'CrimsonPro-Bold.ttf'),
    times=Font('/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf'),
    paper_txt=Font(FONTDIR+'CrimsonPro-Regular.ttf'),
    ui=Font(FONTDIR+'WorkSans-Regular.ttf'),
    uib=Font(FONTDIR+'WorkSans-Bold.ttf'),
)
INK_M = '#2E2A26'      # margin ink
RED = '#B4402F'        # camera-move arrows (production notes)
PAPER = '#F4F1EA'
GREY = '#8C867E'


def mmss(t):
    m = int(t // 60)
    return f'{m}:{t-60*m:04.1f}'


def arrow(cv, pts, col=RED, w=7, head=26):
    pts = [np.array(p, float) for p in pts]
    cv.sline([tuple(p) for p in pts], col, w=w, layer=10, depth=-2)
    a, b = pts[-2], pts[-1]
    d = (b-a)/max(np.linalg.norm(b-a), 1e-6)
    n = np.array([-d[1], d[0]])
    tip = b+d*head*0.6
    cv.spoly([tuple(tip), tuple(b-d*head*0.5+n*head*0.55), tuple(b-d*head*0.5-n*head*0.55)], fill=col, layer=10, depth=-3)


def overlay(cv, b, cam):
    """paper margin, frame line, title-safe ticks, header and camera-move arrows (margin only)"""
    X0, X1, Y0, Y1 = -MX-60, FW+MX+60, -MY-60, FH+MY+60
    # the paper margin as wide strokes, not fills: GP's fill triangulation of the margin quads
    # dropped or misplaced triangles (light wedges over the frame's lower edge)
    for y in np.arange(Y0, 0+1, 30):
        cv.sline([(X0, min(y, -16)), (X1, min(y, -16))], PAPER, w=34, layer=9, depth=-1)
    for y in np.arange(FH+16, Y1+30, 30):
        cv.sline([(X0, y), (X1, y)], PAPER, w=34, layer=9, depth=-1)
    for x in np.arange(X0, 0+1, 30):
        cv.sline([(min(x, -16), -20), (min(x, -16), FH+20)], PAPER, w=34, layer=9, depth=-1)
    for x in np.arange(FW+16, X1+30, 30):
        cv.sline([(x, -20), (x, FH+20)], PAPER, w=34, layer=9, depth=-1)
    cv.sline([(0, 0), (FW, 0), (FW, FH), (0, FH)], INK_M, w=3, layer=10, depth=-1, closed=True)
    # title-safe (90 %) and action-safe (93 %) ticks just outside the frame
    for x in (96, 1824):
        cv.sline([(x, -6), (x, -22)], GREY, w=2, layer=10); cv.sline([(x, FH+6), (x, FH+22)], GREY, w=2, layer=10)
    for y in (54, 1026):
        cv.sline([(-6, y), (-22, y)], GREY, w=2, layer=10); cv.sline([(FW+6, y), (FW+22, y)], GREY, w=2, layer=10)
    cv.sline([(960, -6), (960, -16)], GREY, w=2, layer=10); cv.sline([(960, FH+6), (960, FH+16)], GREY, w=2, layer=10)
    cv.sline([(-6, 540), (-16, 540)], GREY, w=2, layer=10); cv.sline([(FW+6, 540), (FW+16, 540)], GREY, w=2, layer=10)
    # header (top margin)
    p, pitch, yaw, f = cam.pos, cam.pitch, cam.yaw, cam.focal
    cv.stext(b['id'], F['uib'], 0, -86, 64, INK_M, layer=10)
    line = b['line']
    head = f"Line {line}   {mmss(b['t'])}   {campath.segment(b['t'])}" if line not in ('', None) else f"{mmss(b['t'])}   {campath.segment(b['t'])}"
    cv.stext(head, F['uib'], 210 if len(b['id']) <= 3 else 250, -100, 36, INK_M, layer=10)
    cv.stext(b['title'], F['ui'], 210 if len(b['id']) <= 3 else 250, -52, 30, INK_M, layer=10)
    pos = f"x {p[0]/1000:+.3f} km  y {p[1]:+.0f} m  z {p[2]:.0f} m" if p[2] >= 30 else \
          f"x {p[0]:+.1f} m  y {p[1]:+.1f} m  z {p[2]:.2f} m"
    cv.stext(f"{f:.0f} mm   pitch {pitch:+.1f}°   yaw {yaw:.1f}° S of W", F['ui'], FW, -100, 30, INK_M, align='right', layer=10)
    cv.stext(pos, F['ui'], FW, -52, 30, INK_M, align='right', layer=10)
    # footer
    if b.get('foot'):
        cv.stext(b['foot'], F['ui'], 0, FH+70, 28, INK_M, layer=10)
    cv.stext('QUADRILLION  storyboard  (shot plan rev 4)  margin notes are for the production team, not the film',
             F["ui"], FW, FH+128, 22, GREY, align="right", layer=10)
    # camera moves
    for m in b.get('moves', []):
        if m == 'up':
            arrow(cv, [(-96, 700), (-96, 380)]); arrow(cv, [(FW+96, 700), (FW+96, 380)])
        elif m == 'down':
            arrow(cv, [(-96, 380), (-96, 700)]); arrow(cv, [(FW+96, 380), (FW+96, 700)])
        elif m in ('push', 'pull'):
            for (cx, cy, sx, sy) in ((0, 0, -1, -1), (FW, 0, 1, -1), (0, FH, -1, 1), (FW, FH, 1, 1)):
                a = (cx+sx*120, cy+sy*120); b2 = (cx+sx*30, cy+sy*30)
                arrow(cv, [a, b2] if m == 'push' else [b2, a], w=6, head=22)
        elif m in ('right', 'left'):
            s = 1 if m == 'right' else -1
            arrow(cv, [(960-200*s, FH+110), (960+200*s, FH+110)])
        elif m in ('tilt_up', 'tilt_down'):
            s = -1 if m == 'tilt_up' else 1
            pts = [(FW+70+40*math.cos(a), 540+s*160*math.sin(a)) for a in np.linspace(-1.2, 1.2, 12)]
            arrow(cv, pts, w=6, head=22)
        elif m in ('yaw_south', 'yaw_north'):
            s = -1 if m == 'yaw_south' else 1
            pts = [(960+s*260*math.sin(a), -150+30*math.cos(a)) for a in np.linspace(-1.0, 1.0, 12)]
            arrow(cv, pts, w=6, head=22)
        elif m == 'back':   # camera travelling backward (east) while facing west
            arrow(cv, [(FW+96, FH+150), (FW+96, FH+40)], w=6, head=22)
    if b.get('move_text'):
        cv.stext(b['move_text'], F['uib'], 0, FH+120, 30, RED, layer=10)


def frame_px_to_canvas(x, y):
    return x+MX, y+MY


def render_board(b, outdir, write=True, keep=True):
    t0 = time.time()
    p, pitch, yaw, f = b['cam'] if 'cam' in b else campath.cam_at(b['t'])
    cam = Cam(p, pitch, yaw, f, near=b.get('near'))
    sc = setup_scene(b['id'], cam, clip_end=b.get('clip_end'))
    cv = Canvas(cam)
    b['draw'](cv, cam, b)
    overlay(cv, b, cam)
    cv.build(b['id']+'_gp', sc)
    t1 = time.time()
    path = os.path.join(outdir, b['file'])
    sc.render.filepath = path
    if write:
        bpy.ops.render.render(write_still=True, scene=sc.name)
    t2 = time.time()
    n = len(cv.items)
    return dict(id=b['id'], build=t1-t0, render=t2-t1, strokes=n, notes=cv.notes, path=path)
