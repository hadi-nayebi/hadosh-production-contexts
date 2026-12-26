"""Moving boards for the Quadrillion animatic (shot plan revision 4).

Each film time t is drawn by the board that owns t (see schedule()), with that
board's draw function called at time t (b['t'] = t, so every time-driven element
of the board moves: the hero line's rise, the deck's swell, the fill front, the
river word...) and the plan's real camera at t (campath.cam_at). The production
margin is not drawn; the render is the film frame only.

Run:  python3.13 moving_boards.py --fps 6 --part 0 --of 3 [--t0 0 --t1 146]
      python3.13 moving_boards.py --schedule        (print the schedule)
Frames go to studio/03-animatic/frames/f_XXXXX.jpg, numbered by film frame (30 fps).
Overlap frames for the dissolves at board changes go to frames/x_<board>_XXXXX.jpg.
"""
import os
import sys
import json
import time
import argparse

HERE = os.path.dirname(os.path.abspath(__file__))
BOARDS = os.path.join(HERE, '..', 'boards')
sys.path.insert(0, os.path.abspath(BOARDS))
sys.path.insert(0, '/home/claude/q4/wt/studio/scripts/plan_checks')

OUT = '/home/claude/q4/wt/studio/03-animatic/frames'
FILM_FRAMES = 4362
FPS = 30
LEAD = 0.20          # a line's picture arrives this far before its first word (at most half the gap)
XFADE = 0.20         # half-length of the dissolve at a board change (s)

# switch times inside a line, where the midpoint between two boards would not land on the
# word that the second board is about (word onsets on the film clock, v8_times --words)
SWITCH_AT = {
    'L03a': 7.25,     # the line comes to rest and splits on "word" (7.283); until then L02 keeps it rising
    'L03b': 8.05,     # "hamburger" cracks on "piece" (8.067)
    'L04': 9.30,      # the six beads hang to about 9.3 before line 4's wide takes over
    'L05b': 14.21,    # the film starts to swell on "grew" (14.21); L05a holds the shrink to the 2024 film
    'L14b': 44.95,    # room 1's answer forms 0:45.0-0:45.3 (plan, line 14)
    'L15': 46.85,     # "Running late." forms 0:46.7-0:47.0, read 0:47.0-0:48.2 (reading budget)
    'L16': 48.35,     # the summary forms on "summary" (48.46)
    'L17a': 49.85,    # the Spanish line lifts off the card at 0:50.0
    'L17b': 52.14,    # no own time: the English forms at 0:52.4-0:52.7, inside line 18 (L18 draws it)
    'L19': 54.30,     # the camera clears the dormer ridge (22.5 m) at 54.3; the city set has no dormer row (notes)
    'L22b': 64.60,    # on "the token stream" (64.67) the honey rain joins the grid
    'L25b': 78.90,    # decks re-form on "the start of a cognitive revolution" (78.92)
    'L25c': 82.30,    # from 1:22.3 the deck over this coast thins (time runs back)
    'L33b': 115.25,   # the camera is in the window's 0.3 m reveal 1:54.5-1:55.5 (C12)
}


def _draw_overrides():
    """animatic-only: boards whose drawing is a still of a timed action get the timed version"""
    from boards_lines import d_L10a
    return {
        'L09': d_L10a,    # line 9's first copy rises from 0:28.2 (rows_at), as line 10's board draws it
    }


def schedule():
    """[(t_start, t_end, board)] covering 0 .. film end, in order."""
    import v8_times
    import make_boards as MB
    from boards_lines import LINES
    L = v8_times.lines()
    onset = {str(n): s for (n, s, e, _) in L}
    end = {str(n): e for (n, s, e, _) in L}
    seq = [b for b in MB.KEYS if b['id'] == 'K01'] + list(LINES)
    ov = _draw_overrides()
    seq = [dict(b, draw=ov[b['id']]) if b['id'] in ov else b for b in seq]
    starts = []
    prev = None
    for b in seq:
        ln = b['line']
        if b['id'] in SWITCH_AT:
            s = SWITCH_AT[b['id']]
        elif ln == 'pre':
            s = 0.0
        elif prev is None or prev['line'] != ln:
            n = int(ln)
            gap = onset[ln]-(end[str(n-1)] if n > 1 else 0.0)
            s = onset[ln]-min(LEAD, gap/2)
        else:
            s = 0.5*(prev['t']+b['t'])
        starts.append(s)
        prev = b
    out = []
    for i, b in enumerate(seq):
        t1 = starts[i+1] if i+1 < len(seq) else FILM_FRAMES/FPS
        out.append((starts[i], t1, b))
    return out


def render_frame(b, t, path, mb_mods):
    import bpy
    import campath
    from gpdraw import Cam, Canvas, setup_scene
    p, pitch, yaw, f = campath.cam_at(t)
    cam = Cam(p, pitch, yaw, f, near=b.get('near'))
    bb = dict(b); bb['t'] = t
    sc = setup_scene('anim', cam, clip_end=b.get('clip_end'))
    sc.render.resolution_x, sc.render.resolution_y = 1536, 960     # the 1920x1080 frame lands at 1280x720
    sc.render.image_settings.quality = 92
    sc.display.render_aa = '5'
    cv = Canvas(cam)
    b['draw'](cv, cam, bb)
    cv.build('anim_gp', sc)
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True, scene=sc.name)
    # free everything this frame made
    for ob in list(sc.objects):
        data = ob.data
        bpy.data.objects.remove(ob, do_unlink=True)
        if data is not None:
            if isinstance(data, bpy.types.GreasePencil):
                bpy.data.grease_pencils.remove(data)
            elif isinstance(data, bpy.types.Camera):
                bpy.data.cameras.remove(data)
    w = sc.world
    bpy.data.scenes.remove(sc)
    if w:
        bpy.data.worlds.remove(w)
    for m in list(bpy.data.materials):
        if m.users == 0:
            bpy.data.materials.remove(m)
    return cv


def jobs(fps, t0=0.0, t1=999.0):
    """(film frame, t, board, path): the frame grid at fps, plus dissolve overlap frames."""
    S = schedule()
    step = FPS//fps
    out = []
    for fr in range(0, FILM_FRAMES, step):
        t = (fr+0.5)/FPS if False else fr/FPS
        if not (t0 <= t < t1):
            continue
        for (a, e, b) in S:
            if a <= t < e:
                out.append((fr, t, b, os.path.join(OUT, f'f_{fr:05d}.jpg')))
                break
    # overlap frames: the outgoing board drawn on past its end, the incoming before its start
    for i in range(1, len(S)):
        ts = S[i][0]
        prevb, nextb = S[i-1][2], S[i][2]
        for fr in range(0, FILM_FRAMES, step):
            t = fr/FPS
            if not (t0 <= t < t1):
                continue
            if ts <= t < ts+XFADE+1/fps:
                out.append((fr, t, prevb, os.path.join(OUT, f'x_{prevb["id"]}_{fr:05d}.jpg')))
            if ts-XFADE-1/fps <= t < ts:
                out.append((fr, t, nextb, os.path.join(OUT, f'x_{nextb["id"]}_{fr:05d}.jpg')))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--fps', type=int, default=6)
    ap.add_argument('--part', type=int, default=0)
    ap.add_argument('--of', type=int, default=1)
    ap.add_argument('--t0', type=float, default=0.0)
    ap.add_argument('--t1', type=float, default=999.0)
    ap.add_argument('--schedule', action='store_true')
    ap.add_argument('--redo', action='store_true')
    ap.add_argument('--only', default=None, help='comma list of board ids')
    ap.add_argument('--redo-boards', default=None, help='comma list of board ids whose frames are re-drawn')
    a = ap.parse_args()
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if a.schedule:
        S = schedule()
        print(json.dumps([dict(id=b['id'], line=b['line'], board_t=b['t'], start=round(s, 3), end=round(e, 3))
                          for (s, e, b) in S], indent=0))
        return
    os.makedirs(OUT, exist_ok=True)
    J = jobs(a.fps, a.t0, a.t1)
    if a.only:
        keep = set(a.only.split(','))
        J = [j for j in J if j[2]['id'] in keep]
    # frames already on disk are kept only if the board that drew them is the board that owns them now
    import glob as _g
    drawn = {}
    for lf in sorted(_g.glob(os.path.join(OUT, 'log_part*.json'))):
        for r in json.load(open(lf)):
            if r.get('ok'):
                drawn[r['path']] = r['board']
    redo_b = set(a.redo_boards.split(',')) if a.redo_boards else set()
    for (fr, t, b, path) in J:
        bn = os.path.basename(path)
        if os.path.exists(path) and (b['id'] in redo_b or drawn.get(bn, b['id']) != b['id']):
            try:
                os.remove(path)
            except FileNotFoundError:
                pass
    J = J[a.part::a.of]
    log = []
    T = time.time()
    for k, (fr, t, b, path) in enumerate(J):
        if os.path.exists(path) and not a.redo:
            continue
        t0 = time.time()
        try:
            render_frame(b, t, path, None)
            ok = True
        except Exception as ex:      # a board's draw function that fails away from its own time
            ok = False
            print(f'FAIL {b["id"]} t={t:.2f}: {ex!r}', flush=True)
        dt = time.time()-t0
        log.append(dict(frame=fr, t=round(t, 3), board=b['id'], sec=round(dt, 2), ok=ok, path=os.path.basename(path)))
        print(f'[{a.part}] {k+1}/{len(J)} f{fr} t={t:.2f} {b["id"]} {dt:.1f}s', flush=True)
    with open(os.path.join(OUT, f'log_part{a.part}_of{a.of}_{int(T)}.json'), 'w') as fh:
        json.dump(log, fh, indent=0)
    print(f'part {a.part}: {len(log)} frames in {time.time()-T:.0f} s')


if __name__ == '__main__':
    main()
