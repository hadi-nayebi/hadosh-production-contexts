"""Moving boards for the Quadrillion animatic v5 (shot plan revision 8).

Every film time t on the 10 fps grid is drawn by timeline.world_at(t), the one world in time
that every board is a still of, through the plan's camera at t (campath.cam_at). So the camera
is the one continuous move of §3 and every character moves on its own clock; a board change is
only a change of which board's line is being spoken (the schedule below, timed to the plan's
events), never a change of drawing, so no dissolve is needed and none hides anything.

Run:  python3.13 moving_boards.py --fps 10 --part 0 --of 4 [--t0 0 --t1 146]
      python3.13 moving_boards.py --part 0 --of 3 --ranges 17.35-40,42.45-43.75   (redraw only those times)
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
SWITCH_AT = {          # revision 7
    'L01b': 2.30,     # near me? rises beside hamburger
    'L03a': 7.28,     # the line rests and splits on "word"
    'L03b': 8.07,     # "hamburger" cracks on "piece"
    'L05a': 12.50,    # the sink starts after line 4
    'L05d': 13.00,    # the top passes eye level
    'L05c': 13.70,    # the 2024 film, a bright sheet
    'L05e': 13.90,    # revision 8: the held film under the truck (G8 check board)
    'L05b': 14.21,    # it swells on "grew"
    'L07': 22.50,     # the truck brings the headline and the forum post
    'L08c': 25.05,    # the glint starts (revision 7: the whole wall in frame from 0:24.86)
    'L08d': 25.35,    # on "tenth"
    'L08b': 25.90,    # the band of light starts to climb
    'L09b': 28.11,    # the copy lifts on "again"
    'L10b': 33.23,    # row 10 complete
    'L10c': 34.80,    # C4 begins while the truck still moves (revision 7)
    'L14a': 42.70,    # her answer's beads leave the base
    'L14b': 44.20,    # her answer readable
    'L15b': 45.58, 'L15': 46.30, 'L16': 46.90, 'L17a': 49.36,
    'L17c': 50.93,    # his beads on "are read"
    'L17b': 51.45,    # the English forms inside "another"
    'L19b': 55.00,
    'L22a': 61.64,    # "the electron stream"
    'L22b': 63.70,
    'L22c': 64.51,    # "the token stream"
    'L23b': 70.05,    # above the deck top
    'L25f': 75.35,    # the tide drawing back
    'L25b': 75.85,    # "multiplied"
    'L25h': 77.40,
    'L25d': 79.36,    # "cognitive"
    'L25i': 80.30,    # revision 8: honey in the lights, no cloud yet
    'L25g': 80.90,
    'L25j': 81.55,    # revision 8: the cloud forming in place
    'L25c': 81.90,
    'L25e': 82.79,    # "cognitive power"
    'L26a': 83.61,    # the rewind starts after "power"
    'L26c': 84.00,
    'L26': 84.75,     # the film clears
    'L26b': 85.20,    # the one thread left
    'L29e': 93.00,
    'L29a': 93.90,
    'L29c': 95.20,
    'L29b': 96.40,    # the board at recognition size
    'L27c': 88.00,    # revision 8: the room through the opening
    'L30c': 101.56,   # revision 8.1: the erasure, from "language." (R81-6)
    'L30b': 99.13,    # "cup" on "next word"
    'L31c': 103.95,   # the stacks on "a new architecture"
    'L31': 104.79,    # the glint on "around attention"
    'L33c': 113.55,   # revision 8: the pass through the reveal (G8 check board)
    'L33b': 114.10,   # out of the reveal
    'L34c': 117.90,
    'L34b': 119.00,
    'L35b': 122.80,   # the sheet spreads east
    'L35d': 123.10,   # revision 8: the disc from below
    'L35c': 123.45,
    'L36c': 124.45,
    'L36d': 124.95,   # revision 8: the arc arriving at the coast
    'L36': 125.12,
    'L36b': 125.30,   # the swell
    'L38': 135.77,    # "live through it"
    'L40c': 140.80,
    'L40b': 142.20,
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
    ap.add_argument('--ranges', default='', help='redraw only these film-time ranges, e.g. "17.35-40,42.45-43.75" '
                    '(implies --redo inside them; animatic v5 redraws)')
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
    if a.ranges:
        R = [tuple(float(v) for v in r.split('-')) for r in a.ranges.split(',')]
        J = [(fr, t) for (fr, t) in J if any(r0 <= t < r1 for (r0, r1) in R)]
    elif not a.redo:      # share out only the frames still to draw, so a resumed run stays balanced
        J = [(fr, t) for (fr, t) in J if not os.path.exists(os.path.join(OUT, f'f_{fr:05d}.jpg'))]
    J = J[a.part::a.of]
    log, T = [], time.time()
    jl = open(os.path.join(OUT, f'log_part{a.part}_of{a.of}_{int(T)}.jsonl'), 'a')   # one row per frame, kept if cut off
    for k, (fr, t) in enumerate(J):
        path = os.path.join(OUT, f'f_{fr:05d}.jpg')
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
        jl.write(json.dumps(log[-1])+'\n')
        jl.flush()
        print(f'[{a.part}] {k+1}/{len(J)} f{fr} t={t:.2f} {bid} {time.time()-t0:.1f}s', flush=True)
    with open(os.path.join(OUT, f'log_part{a.part}_of{a.of}_{int(T)}.json'), 'w') as fh:
        json.dump(log, fh, indent=0)
    print(f'part {a.part}: {len(log)} frames in {time.time()-T:.0f} s')


if __name__ == '__main__':
    main()
