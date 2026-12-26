"""U1-LETTER-PROOF — pick the desk-letter proof frames and dry-check the render plan (plain Python, no Blender).

What Hadi saw (FRAME-AUDIT Group F, screenshots #1-3): holes in WORDS and "1, 2, 3..." (Fraunces overlapping
contours; fixed by FA-J23 merged font) and the cream wedge in ENGLISH's N, also present in NUMBERS (curve offset
fill spill; fixed by FA-J27 offset->bevel). Both fixes are in FIX1 and the GEN desk-word library, never rendered.

Frame choice is derived from the spec, not remembered: for each word, the frames where its scale is settled at
1.0 (no grow/bounce/pulse) and its location is at rest, then the frame inside that window where the word is
largest on screen (projected bbox of its letter-layer origins + camera rig). One frame per screenshot subject:
  P1 NUMBERS (+ WORDS)   P2 ENGLISH (+ WORDS) ~f300   P3 "1, 2, 3..." (+ WORDS)
Output: frames.json (frames, reasons, crop boxes for the contact sheet) + a dry check of every path.
"""
import hashlib, json, os, sys
import numpy as np

ROOT = os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import spec_eval as E  # noqa: E402

SPEC = os.path.join(ROOT, 'unit1-build', 'spec')
OUT = os.path.join(ROOT, 'unit1-build', 'proof', 'letters')
GEN = os.path.join(ROOT, 'unit1-final', 'Atelier-Ravi-GEN.blend')
FIX1 = os.path.join(ROOT, 'unit1-final', 'Atelier-Ravi-FIX1.blend')
OLD_MP4 = os.path.join(ROOT, 'unit1-final', 'Unit-01-Ravi-FINAL.mp4')   # what Hadi watched (pre-fix)
FIX1_SHA = 'e05a19d5a8e38df839c4c9251bd9b22fd865178642b93e2d11fdf72c44125a39'
W, H = 1280, 720

WORDS = {'WORDS': 'B001 | Words', 'NUMBERS': 'B001 | Numbers', 'ENGLISH': 'B002 | English',
         '1, 2, 3': 'B003 | First numbers'}
BODY = {'WORDS': 'WORDS', 'NUMBERS': 'NUMBERS', 'ENGLISH': 'ENGLISH', '1, 2, 3': '1, 2, 3\u2026'}
SUBJECTS = [('P1', 'NUMBERS', 'screenshot #2 class: NUMBERS shares the ENGLISH offset wedge (FA-J27)'),
            ('P2', 'ENGLISH', 'screenshot #2: cream wedge in the N of ENGLISH (FA-J27)'),
            ('P3', '1, 2, 3', 'screenshots #1/#3: holes in WORDS and "1, 2, 3..." (FA-J23)')]


def load(n):
    return json.load(open(os.path.join(SPEC, n)))


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def main():
    layout, anim, cam = load('layout.json'), load('anim.json'), load('camera.json')
    lens, sensor = cam.get('lens', 35.0), cam.get('sensor', 36.0)
    chans = {}
    for c in anim['channels']:
        if c['owner_kind'] == 'OBJECT':
            chans.setdefault(c['owner'], []).append(c)

    def settled(obj, f):
        """scale == 1 on all axes and location/scale not changing (f-1..f+1)."""
        for c in chans.get(obj, []):
            if c['path'] == 'scale' and abs(E.ch_value(c, f) - 1.0) > 1e-4:
                return False
            if c['path'] in ('location', 'scale'):
                if abs(E.ch_value(c, f + 1) - E.ch_value(c, f - 1)) > 1e-5:
                    return False
        return True

    layers = {k: [v + ' | enamel'] for k, v in WORDS.items()}
    for k, v in layers.items():
        assert v[0] in layout['objects'], v

    def screen_box(word, f):
        names = layers[word]
        Wm = E.world_matrices(layout, anim, f, names)
        C = E.camera_rig_matrix(cam, f)
        pts = []
        for n in names:
            # text extents: centred body, size 1.0, ~0.62 em per glyph, cap height ~0.72 em (approximate,
            # used only to choose the largest frame and to crop; the crops are padded 40%)
            w = 0.62 * len(BODY[word]) / 2
            corners = [np.array(c, float) for c in ((-w, -0.05, 0), (w, -0.05, 0), (-w, 0.75, 0), (w, 0.75, 0))]
            for c in corners:
                p = E.project(C, (Wm[n] @ np.append(c, 1.0))[:3], lens, sensor, W, H)
                if p is not None:
                    pts.append(p)
        if not pts:
            return None
        a = np.array(pts)
        return [float(a[:, 0].min()), float(a[:, 1].min()), float(a[:, 0].max()), float(a[:, 1].max())]

    windows = {w: [f for f in range(2, 1356) if settled(WORDS[w], f)] for w in WORDS}
    plan = []
    for pid, word, why in SUBJECTS:
        cand = windows[word]
        assert cand, f'{word}: never settled at full size in spec'
        # prefer frames where WORDS is also settled (it shares every screenshot)
        both = [f for f in cand if f in set(windows['WORDS'])] or cand
        def size(f):
            b = screen_box(word, f)
            return -1 if b is None else (b[2] - b[0]) * (b[3] - b[1])
        # sample every 2nd frame, take the largest on-screen
        sizes = {f: size(f) for f in both[::2]}
        top = max(sizes.values())
        near = [f for f in sorted(sizes) if sizes[f] >= 0.99 * top]   # ties (static camera): take the middle,
        best = near[len(near) // 2]                                     # away from landing/leaving edges
        boxes = {w: screen_box(w, best) for w in WORDS if best in set(windows[w])}
        plan.append(dict(id=pid, frame=best, subject=word, why=why, window=[cand[0], cand[-1]],
                         also_settled=[w for w in boxes if w != word], screen_boxes=boxes))

    # ---- dry check: paths, hashes, frame list, output dir (no Blender)
    os.makedirs(OUT, exist_ok=True)
    probe = os.path.join(OUT, '.write-probe'); open(probe, 'w').write('ok'); os.remove(probe)
    checks = {
        'gen_exists': os.path.isfile(GEN), 'fix1_exists': os.path.isfile(FIX1),
        'old_mp4_exists': os.path.isfile(OLD_MP4),
        'fix1_sha_ok': sha(FIX1) == FIX1_SHA,
        'frames_in_range': all(1 <= p['frame'] <= 1356 for p in plan),
        'frames_unique': len({p['frame'] for p in plan}) == len(plan),
        'out_dir_writable': True,
        'outputs_not_reference': all(not x.endswith(('FINAL.blend', 'FIX1.blend')) for x in (OUT,)),
    }
    res = dict(job='U1-LETTER-PROOF', gen=GEN, gen_sha=sha(GEN), fix1=FIX1, fix1_sha=FIX1_SHA, old_mp4=OLD_MP4,
               frames=[p['frame'] for p in plan], plan=plan, settled_windows={w: [v[0], v[-1]] if v else None
                                                                             for w, v in windows.items()},
               checks=checks, ok=all(checks.values()))
    json.dump(res, open(os.path.join(OUT, 'frames.json'), 'w'), indent=1)
    print(json.dumps({k: res[k] for k in ('frames', 'settled_windows', 'checks', 'ok')}, indent=1))
    for p in plan:
        print(p['id'], p['frame'], p['subject'], 'window', p['window'], 'also', p['also_settled'], p['screen_boxes'].get(p['subject']))
    sys.exit(0 if res['ok'] else 1)


if __name__ == '__main__':
    main()
