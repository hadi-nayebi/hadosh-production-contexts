#!/usr/bin/env python3
"""Reviewer plants for REV-U4-CARD-CLEARANCE-AUDIT (read-only)."""
import json, os, re, sys
import numpy as np
PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
sys.path.insert(0, os.path.join(PROJ, "unit3-build"))
sys.path.insert(0, os.path.join(PROJ, "kit"))
import gate_u3_gen as G
import spec_eval as E

meta = json.load(open(os.path.join(PROJ, "unit4-build/dump/v3.json")))
keys, types = meta["keys"], meta.get("types") or {}
def names(pat, ks=keys):
    return {m.group(1) for k in ks for m in [re.match(pat, k)] if m}
head = names(r"^Head \| ([^|]+)$"); rim = names(r"^Rim \| ([^|]+)$")
print("census outside claimed sets:")
for pat, label in [(r"^Clear plate \| Rim \| ([^|]+)$", "Clear plate Rim"),
                   (r"^Clear plate \| Glaze \| ([^|]+)$", "Clear plate Glaze"),
                   (r"^Glaze \| ([^|]+)$", "Glaze")]:
    s = names(pat); print(" ", label, len(s), sorted(s), "missing vs boats", sorted(head - s))
print("  bare 'Rim' in keys:", "Rim" in keys, "type", types.get("Rim"))

m, mw, pres, col, ch = G.load_dump(os.path.join(PROJ, "unit4-build/dump"), "v3")
d = G.Dump(m, mw, pres, col, ch)
def drawn_info(n):
    dr = d.drawn(n); idx = np.where(dr)[0]
    a = col[:, d.idx[n], 3] if col is not None else np.array([])
    print("  %-28s type %-6s drawn %4d frames %s alpha[min,max]=[%.3f,%.3f]"
          % (n, types.get(n), len(idx),
             ("f%d-%d" % (idx[0] + d.f0, idx[-1] + d.f0)) if len(idx) else "never",
             a.min() if len(a) else -1, a.max() if len(a) else -1))
for n in ["Rim", "B004 | Prompt card", "Rim | slip", "Glaze | yacht",
          "Clear plate | Rim | yacht", "Clear plate | Glaze | yacht",
          "Clear plate | Rim | cutter", "Word | yacht"]:
    if n in d.idx: drawn_info(n)

blend = os.path.join(PROJ, "unit4-ravi-v2/work/project/opening/Picture-04-Ravi-v3.blend")
want = []
for b in sorted(head):
    want += ["Rim | " + b, "Glaze | " + b]
    if "Clear plate | Rim | " + b in keys: want += ["Clear plate | Rim | " + b, "Clear plate | Glaze | " + b]
bb = G.bboxes_from_blends([blend], want)
print("bbox XY extents vs Rim (local):")
for b in sorted(head):
    r = bb.get("Rim | " + b)
    if not r: print(" ", b, "no Rim bbox"); continue
    line = "  %-10s Rim x[%.3f,%.3f] y[%.3f,%.3f]" % (b, r[0][0], r[1][0], r[0][1], r[1][1])
    for kind in ("Glaze | ", "Clear plate | Rim | ", "Clear plate | Glaze | "):
        g = bb.get(kind + b)
        if g:
            inside = g[0][0] >= r[0][0] - 1e-6 and g[1][0] <= r[1][0] + 1e-6 and \
                     g[0][1] >= r[0][1] - 1e-6 and g[1][1] <= r[1][1] + 1e-6
            line += " | %s inside=%s x[%.3f,%.3f] y[%.3f,%.3f]" % (kind.strip(), inside, g[0][0], g[1][0], g[0][1], g[1][1])
    print(line)

# point-behind-camera: drawn pin/head frames where project() is None
cam_name = meta.get("camera_key_exact"); chans = list(meta.get("channels") or [])
cam = np.asarray(mw[:, d.idx[cam_name]], dtype=np.float64)
lens = np.asarray(ch[:, chans.index("camera|lens")], dtype=np.float64)
sensor = np.asarray(ch[:, chans.index("camera|sensor_width")], dtype=np.float64)
tot = 0
for b in sorted(head):
    for pn in ("Map pin | " + b, "Head | " + b):
        dr, org = d.drawn(pn), d.origins(pn)
        behind = [i + d.f0 for i in np.where(dr)[0]
                  if E.project(np.vstack([cam[i], [0, 0, 0, 1]]), org[i], lens[i], sensor[i]) is None]
        tot += len(behind)
        if behind: print("point behind camera:", pn, len(behind), "f%d-%d" % (behind[0], behind[-1]))
print("point-behind drawn frames total:", tot)

# unseen-spelling plants on the census patterns
synth = keys + ["Rim | yacht#2", "Head | yacht.001", "Map pin | yacht#2", "rim | yacht"]
h2 = names(r"^Head \| ([^|]+)$", synth); p2 = names(r"^Map pin \| ([^|]+)$", synth)
w2 = names(r"^Word \| ([^|]+)$", synth); r2 = names(r"^Rim \| ([^|]+)$", synth)
print("plant Rim|yacht#2 -> Rim extras:", sorted(r2 - h2), "(named extra, no refusal in audit.py)")
print("plant Head|yacht.001 -> sets equal:", h2 == p2 == w2, "(audit refuses by name)")
print("plant Map pin|yacht#2 in pin set:", "yacht#2" in p2, "-> set mismatch refuses")
print("plant lowercase rim|yacht matched:", "yacht" in names(r"^rim \| ([^|]+)$", synth),
      "but census Rim pattern does not see it:", sorted(r2 - rim))

# reference pair identity: gate-classification.json vs known-bad.log
ref = json.load(open(os.path.join(PROJ, "draft/u3/c04/gate-classification.json")))
refpairs = {(p["card"], p["point"], p["class"]) for p in ref["pairs"]}
log = open(os.path.join(PROJ, "work/u4-card-clearance-audit/known-bad.log")).read()
logpairs = set()
for line in log.splitlines():
    mm = re.match(r"^([ABC]) (Rim \| \w+) vs ((?:Map pin|Head) \| \w+) ", line)
    if mm: logpairs.add((mm.group(2), mm.group(3), mm.group(1)))
print("reference pairs", len(refpairs), "known-bad log pairs", len(logpairs),
      "identical:", refpairs == logpairs)
if refpairs != logpairs:
    print(" only ref:", sorted(refpairs - logpairs)); print(" only log:", sorted(logpairs - refpairs))
