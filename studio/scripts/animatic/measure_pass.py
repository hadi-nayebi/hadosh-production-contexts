"""Measured text of the animatic frames without rendering them: builds the one world
(timeline.world_at) at each sampled time on the 10 fps grid and records every must-read text's
em and box, as the frame logs do. Used by measure_animatic.py for em, reveals and contrast.

python3.13 measure_pass.py [--part P --of N]   -> 03-animatic/logs/measures_v2_P.json
Sampled: every 0.5 s of the film, and every 0.1 s around the reveals (title by "Need" 1:30.53,
"cup" on "next word" 1:39.13, "river" on "turn" 2:19.66) and the hero line's first second.
"""
import os
import sys
import json
import argparse

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, '..', 'boards')))
OUT = '/home/claude/q4/wt/studio/03-animatic/logs'


def times():
    T = set(range(0, 4362, 15))                       # every 0.5 s, film frame numbers
    for a, b in ((0.6, 2.0), (89.9, 91.3), (98.6, 99.9), (139.2, 140.8)):
        T |= set(range(int(round(a*30)), int(round(b*30))+1, 3))
    return sorted(fr - fr % 3 for fr in T)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--part', type=int, default=0)
    ap.add_argument('--of', type=int, default=1)
    a = ap.parse_args()
    import campath
    import timeline as TL
    from gpdraw import Cam, Canvas
    import moving_boards as M
    S = M.schedule()
    out = []
    for fr in sorted(set(times()))[a.part::a.of]:
        t = fr/30
        near, bid = M.near_for(t, S)
        p, pitch, yaw, f = campath.cam_at(t)
        cam = Cam(p, pitch, yaw, f, near=near)
        cv = Canvas(cam)
        try:
            TL.world_at(cv, cam, t)
            out.append(dict(frame=fr, t=round(t, 3), board=bid, ok=True, measures=cv.measures))
        except Exception as ex:
            out.append(dict(frame=fr, t=round(t, 3), board=bid, ok=False, measures=[], err=repr(ex)))
        print(fr, round(t, 2), [(m['name'], m['em']) for m in cv.measures], flush=True)
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, f'measures_v2_{a.part}.json'), 'w') as fh:
        json.dump(out, fh, indent=0)


if __name__ == '__main__':
    main()
