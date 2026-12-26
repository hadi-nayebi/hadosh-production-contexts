"""Moving boards for the Quadrillion animatic v2 (shot plan revision 5).

Every film time t on the 10 fps grid is drawn by timeline.world_at(t), the one world in time
that every board is a still of, through the plan's camera at t (campath.cam_at). So the camera
is the one continuous move of §3 and every character moves on its own clock; a board change is
only a change of which board's line is being spoken (the schedule below, timed to the plan's
events), never a change of drawing, so no dissolve is needed and none hides anything.

Run:  python3.13 moving_boards.py --fps 10 --part 0 --of 4 [--t0 0 --t1 146]
      python3.13 moving_boards.py --schedule
Frames go to studio/03-animatic/frames/f_XXXXX.jpg (film frame numbers at 30 fps); each frame's
measured text (em, box) goes into the part's log.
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

# board changes inside a line, on the plan's events (film clock)
SWITCH_AT = {
    'L01b': 2.30,     # near me? rises beside hamburger
    'L03a': 7.28,     # the line rests and splits on "word"
    'L03b': 8.07,     # "hamburger" cracks on "piece"
    'L05a': 12.65,    # the shrink starts after line 4
    'L05c': 13.55,    # the 2024 film stands alone
    'L05b': 14.21,    # it swells on "grew"
    'L08b': 25.90,    # the band of light starts to climb
    'L09b': 28.11,    # the copy lifts on "again"
    'L10b': 33.23,    # row 10 complete
    'L14a': 42.70,    # her answer's beads leave the base
    'L14b': 44.20,    # her answer readable
    'L15': 45.58, 'L16': 47.15, 'L17a': 49.36,
    'L17b': 51.95,    # the English forms 0.1 s after line 17
    'L19b': 55.00,    # the threads land on the ringing roofs
    'L22a': 61.64,    # "the electron stream"
    'L22b': 63.70,
    'L22c': 64.67,    # "the token stream"
    'L23b': 70.05,    # above the deck top
    'L25b': 75.85,    # "multiplied"
    'L25d': 79.36,    # "cognitive"
    'L25c': 81.60,
    'L26a': 83.61,    # the rewind starts after "power"
    'L26': 84.61,     # the film clears
    'L26b': 85.00,    # the one thread left
    'L29c': 94.06,    # the dictionaries in the frame centre
    'L29b': 95.40,    # the board enters on "language"
    'L30b': 99.13,    # "cup" on "next word"
    'L33b': 113.50,   # into the reveal
    'L34b': 117.80,
    'L36b': 125.30,   # the swell
    'L40b': 141.00,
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
    starts, prev = [], None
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


def render_frame(t, path, near=None):
    import bpy
    import campath
    import timeline as TL
    from gpdraw import Cam, Canvas, setup_scene
    p, pitch, yaw, f = campath.cam_at(t)
    cam = Cam(p, pitch, yaw, f, near=near)
    sc = setup_scene('anim', cam)
    sc.render.resolution_x, sc.render.resolution_y = 1536, 960     # the 1920x1080 frame lands at 1280x720
    sc.render.image_settings.quality = 92
    sc.display.render_aa = '5'
    cv = Canvas(cam)
    TL.world_at(cv, cam, t)
    cv.build('anim_gp', sc)
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True, scene=sc.name)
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


def near_for(t, S):
    for (a, e, b) in S:
        if a <= t < e:
            return b.get('near'), b['id']
    return None, S[-1][2]['id']


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--fps', type=int, default=10)
    ap.add_argument('--part', type=int, default=0)
    ap.add_argument('--of', type=int, default=1)
    ap.add_argument('--t0', type=float, default=0.0)
    ap.add_argument('--t1', type=float, default=999.0)
    ap.add_argument('--schedule', action='store_true')
    ap.add_argument('--redo', action='store_true')
    a = ap.parse_args()
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    S = schedule()
    if a.schedule:
        print(json.dumps([dict(id=b['id'], line=b['line'], board_t=b['t'], start=round(s, 3), end=round(e, 3))
                          for (s, e, b) in S], indent=0))
        return
    os.makedirs(OUT, exist_ok=True)
    step = FPS//a.fps
    J = [(fr, fr/FPS) for fr in range(0, FILM_FRAMES, step) if a.t0 <= fr/FPS < a.t1]
    J = J[a.part::a.of]
    log, T = [], time.time()
    for k, (fr, t) in enumerate(J):
        path = os.path.join(OUT, f'f_{fr:05d}.jpg')
        if os.path.exists(path) and not a.redo:
            continue
        near, bid = near_for(t, S)
        t0 = time.time()
        try:
            cv = render_frame(t, path, near=near)
            ok, ms, nt = True, cv.measures, cv.notes
        except Exception as ex:
            ok, ms, nt = False, [], [repr(ex)]
            print(f'FAIL t={t:.2f}: {ex!r}', flush=True)
        log.append(dict(frame=fr, t=round(t, 3), board=bid, sec=round(time.time()-t0, 2), ok=ok, measures=ms,
                        notes=[n for n in nt if 'rain threads' in n]))
        print(f'[{a.part}] {k+1}/{len(J)} f{fr} t={t:.2f} {bid} {time.time()-t0:.1f}s', flush=True)
    with open(os.path.join(OUT, f'log_part{a.part}_of{a.of}_{int(T)}.json'), 'w') as fh:
        json.dump(log, fh, indent=0)
    print(f'part {a.part}: {len(log)} frames in {time.time()-T:.0f} s')


if __name__ == '__main__':
    main()
