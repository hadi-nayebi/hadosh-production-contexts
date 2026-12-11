#!/usr/bin/env python3
"""Measurement tool (local): registration data for a `views` layer.

For consecutive stills of one full-frame views pass (e.g. the room seen along a camera path), fit
the screen-space homography that carries still i onto still i+1 (SIFT + RANSAC), and the mean
on-screen travel of a point grid. Output JSON:
  {"H": [[9 numbers] per step], "step_px": [...], "arc": cumulative travel (0..1) per view}
The H list goes into the views entries (6th element) so the player can warp between stills;
"arc" turns an even-speed progress curve into a pose curve.

  python measure_views.py SCENE.json VIEWS_NODE_ID OUT.json
"""
import sys, json, pathlib, numpy as np, cv2

scene, node_id, out = sys.argv[1], sys.argv[2], sys.argv[3]
sys.path.insert(0,'system/capture'); import scene_include; d = scene_include.load(scene); base = pathlib.Path(scene).parent


def find(n):
    if n.get('id') == node_id:
        return n
    for c in n.get('children', []):
        r = find(c)
        if r:
            return r


node = find(d['root'])
sift = cv2.SIFT_create(4000); bf = cv2.BFMatcher(); cl = cv2.createCLAHE(3, (8, 8))
gx, gy = np.meshgrid(np.linspace(100, 1180, 12), np.linspace(80, 640, 8))
grid = np.float32(np.c_[gx.ravel(), gy.ravel()]).reshape(-1, 1, 2)


def load(v):
    im = cv2.imread(str(base / d['assets'][v[0]]['src']), cv2.IMREAD_COLOR)
    x, y, w, h = v[1:5]
    canvas = np.zeros((720, 1280, 3), np.uint8)
    im = cv2.resize(im, (int(round(w)), int(round(h))), interpolation=cv2.INTER_AREA)
    x0, y0 = int(round(x)), int(round(y))
    ys, xs = slice(max(0, y0), min(720, y0 + im.shape[0])), slice(max(0, x0), min(1280, x0 + im.shape[1]))
    canvas[ys, xs] = im[ys.start - y0:ys.stop - y0, xs.start - x0:xs.stop - x0]
    return sift.detectAndCompute(cl.apply(cv2.cvtColor(canvas, cv2.COLOR_BGR2GRAY)), None)


F = [load(v) for v in node['views']]
Hs, step = [], []
for i in range(len(F) - 1):
    m = bf.knnMatch(F[i][1], F[i + 1][1], k=2)
    good = [a for a, b in m if a.distance < 0.75 * b.distance]
    A = np.float32([F[i][0][a.queryIdx].pt for a in good]); B = np.float32([F[i + 1][0][a.trainIdx].pt for a in good])
    h, _ = cv2.findHomography(A, B, cv2.RANSAC, 2.0)
    h = h / h[2, 2]
    Hs.append([round(float(x), 9) for x in h.ravel()])
    step.append(float(np.mean(np.linalg.norm(cv2.perspectiveTransform(grid, h) - grid, axis=2))))
arc = np.concatenate([[0], np.cumsum(step)]); arc = arc / arc[-1]
json.dump({'node': node_id, 'H': Hs, 'step_px': [round(s, 3) for s in step], 'arc': [round(float(a), 6) for a in arc]}, open(out, 'w'), indent=1)
print('steps px', [round(s, 1) for s in step])
