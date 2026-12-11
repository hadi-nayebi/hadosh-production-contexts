#!/usr/bin/env python3
"""Motion census for the Section Zero learning loop (topic 5).

Measures what the live film's JSON actually does about motion, so the
condensed MOTION.md rules can be checked against the film instead of guessed:

1. Ease inventory: every keyframe segment's ease mode across the live
   working tree (root + fragments). Absent mode = "smooth" (player default).
   Also counts track-level interp modes ("spline" = monotone cubic Hermite,
   which keeps speed non-zero through interior keys).
2. Stop-start risk: tracks with >=3 keys using per-segment "smooth"/default
   easing have a zero-velocity stop at EVERY interior key (smoothstep has
   zero slope at both ends) -- the "anything" setting-tool defect
   (DECISIONS.md). Dense per-frame baked tracks (keys <=0.05 s apart,
   e.g. ChatGPT's measured camera poses) are excluded: the sampled curve
   IS the motion there, and a per-frame "stop" is meaningless.
3. Linear segments >0.3 s in non-baked tracks (STANDARDS SS4: never linear
   except continuous mechanical motion).
4. Camera push B009 (cameras.push x/y/scale): duration, total scale change,
   peak scale %/s, peak translation px/frame vs the 6 px/frame ceiling
   (STANDARDS SS5, RED 7-second rule, no motion blur here).
5. B021 tilt-pose track: duration and peak pose-index rate.
6. Bounce nodes (player bounce(): gravity 2400, ratio 0.3, hops 2): count
   and parameters -- the Hadi-approved 1-2 decaying overshoots for words.

Reads the live working tree pipeline/wt only; writes nothing.
Usage: python3 motion_census.py
"""
import json, glob, os, collections, math

BASE = os.path.expanduser("~/workspace/section-zero/polish")
WT = os.path.join(BASE, "pipeline/wt/system/scenes")

docs = {}
for f in sorted(glob.glob(os.path.join(WT, "section-zero", "b*.json"))):
    docs[os.path.basename(f)] = json.load(open(f))
docs["ROOT"] = json.load(open(os.path.join(WT, "section-zero-b001-035.final.json")))

EASES = collections.Counter()
INTERPS = collections.Counter()
SPLINE_TRACKS = []
NAMED_EASE_TRACKS = []
TRACKS = []          # (doc, path, nkeys, span_s, eases, interior_smooth_stops, max_linear_seg_s, dense)
LINEAR_LONG = []     # (doc, path, t0, t1, dur)
BOUNCES = []         # (doc, path, params)

def is_track(v):
    """A key list [[t, value, ease?], ...] with numeric times."""
    return (isinstance(v, list) and len(v) >= 1 and isinstance(v[0], list)
            and len(v[0]) >= 2 and isinstance(v[0][0], (int, float)))

def analyse_track(doc, path, keys):
    # drop cue-relative keys (time is a [cue, offset] list, not a number)
    keys = [k for k in keys if isinstance(k[0], (int, float))]
    n = len(keys)
    if n < 2:
        return
    if ".frames" in path:
        return  # frame-index track for a video-like node, not motion easing
    span = keys[-1][0] - keys[0][0]
    eases = collections.Counter()
    gaps = [keys[i + 1][0] - keys[i][0] for i in range(n - 1)]
    dense = all(g <= 0.05 + 1e-9 for g in gaps)
    interior_stops = 0
    max_linear = 0.0
    for i in range(1, n):
        third = keys[i][2] if len(keys[i]) > 2 else None
        # only a string or a [bezier|trapezoid, ...] array is an ease;
        # a number 3rd element means a vector key [t, x, y, ...], no ease slot
        if isinstance(third, str):
            mode = third
        elif isinstance(third, list) and third and third[0] in ("bezier", "trapezoid"):
            mode = str(third)
        else:
            mode = "smooth(default)" if len(keys[i]) <= 2 else "vector(no ease slot)"
        eases[str(mode)] += 1
        EASES[str(mode)] += 1
        if not dense and i < n - 1 and mode in ("smooth", "smooth(default)"):
            interior_stops += 1
        if mode == "linear" and not dense:
            dur = keys[i][0] - keys[i - 1][0]
            max_linear = max(max_linear, dur)
            if dur > 0.3:
                LINEAR_LONG.append((doc, path, keys[i - 1][0], keys[i][0], round(dur, 3)))
    TRACKS.append((doc, path, n, round(span, 3), dict(eases),
                   interior_stops, round(max_linear, 3), dense))

def walk(o, doc, path):
    if isinstance(o, dict):
        if o.get("type") == "bounce" or "bounce" in str(o.get("type", "")):
            BOUNCES.append((doc, path, {k: o.get(k) for k in
                            ("at", "height", "gravity", "ratio", "hops", "dwell")}))
        if "interp" in o and isinstance(o.get("keys"), list):
            INTERPS[str(o["interp"])] += 1
            if o["interp"] == "spline":
                SPLINE_TRACKS.append((doc, path, len(o["keys"])))
        if "keys" in o and is_track(o["keys"]):
            if o.get("interp") != "spline":
                analyse_track(doc, path + ".keys", o["keys"])
        for k, v in o.items():
            if k == "clock":
                continue  # retime map [[t_parent, t_local]], not motion keys
            if k == "keys":
                continue  # already analysed above; walking in would double-count
            walk(v, doc, path + "." + str(k))
    elif isinstance(o, list):
        if is_track(o):
            analyse_track(doc, path, o)
            return
        for i, v in enumerate(o):
            walk(v, doc, path + f"[{i}]")

for doc, d in docs.items():
    walk(d, doc, "$")

print("== EASE INVENTORY (segments, absent mode = smooth default) ==")
for k, v in EASES.most_common():
    print(f"  {k:22s} {v}")
print("== TRACK INTERP modes ==")
for k, v in INTERPS.most_common():
    print(f"  {k:22s} {v}")
print(f"== TRACKS: {len(TRACKS)} (dense baked <=0.05 s gaps: "
      f"{sum(1 for t in TRACKS if t[7])}) ==")
stops = [t for t in TRACKS if t[5] > 0 and not t[7]]
print(f"STOP-START RISK: {len(stops)} non-baked tracks with interior smooth stops, "
      f"{sum(t[5] for t in stops)} interior stops total")
for t in sorted(stops, key=lambda t: -t[5])[:15]:
    print(f"  {t[0]:16s} {t[1][:70]:70s} keys={t[2]} span={t[3]}s stops={t[5]} eases={t[4]}")
print(f"LINEAR >0.3 s (non-baked): {len(LINEAR_LONG)}")
for row in LINEAR_LONG[:15]:
    print(f"  {row[0]:16s} {row[1][:70]:70s} {row[2]}->{row[3]} ({row[4]}s)")
print(f"BOUNCE nodes: {len(BOUNCES)}")
for b in BOUNCES[:15]:
    print(f"  {b[0]:16s} {b[1][:70]:70s} {b[2]}")
print(f"SPLINE-interp tracks: {len(SPLINE_TRACKS)}")
for s in SPLINE_TRACKS:
    print(f"  {s[0]:16s} {s[1][:90]:90s} keys={s[2]}")
print("LINEAR >0.3 s by track kind:")
kinds = collections.Counter()
for row in LINEAR_LONG:
    name = row[1].split(".")[-1]
    kinds[name] += 1
for k, v in kinds.most_common():
    print(f"  {k:16s} {v}")
print("LINEAR >0.3 s on POSITION tracks (x/y/scale/angle, non-baked):")
for row in LINEAR_LONG:
    name = row[1].split(".")[-1]
    if name in ("x", "y", "scale", "angle", "stretchX", "stretchY"):
        print(f"  {row[0]:16s} {row[1][:80]:80s} {row[2]}->{row[3]} ({row[4]}s)")

# ---- camera push B009 ----
root = docs["ROOT"]
push = root["cameras"]["push"]
print("\n== CAMERA PUSH B009 (cameras.push) ==")
for ch in ("x", "y", "scale"):
    ks = push["tracks"][ch]
    ts = [k[0] for k in ks]; vs = [k[1] for k in ks]
    dur = ts[-1] - ts[0]
    diffs = [abs(vs[i + 1] - vs[i]) for i in range(len(vs) - 1)]
    peak = max(diffs) if diffs else 0
    total = abs(vs[-1] - vs[0])
    if ch == "scale":
        print(f"  scale: dur={dur:.3f}s start={vs[0]} end={vs[-1]} "
              f"total={total * 100:.1f}% peak={peak * 100:.2f}%/frame "
              f"= {peak * 100 * 30:.1f}%/s")
        # speed profile: mean |d| over first 5 / middle 5 / last 5 frames
        for label, sl in (("first5", diffs[:5]), ("mid5", diffs[len(diffs)//2 - 2:len(diffs)//2 + 3]),
                          ("last5", diffs[-5:])):
            print(f"    scale {label}: mean {sum(sl)/len(sl)*100:.2f}%/frame")
    else:
        print(f"  {ch}: dur={dur:.3f}s total={total:.1f}px peak={peak:.2f}px/frame "
              f"({peak * 30:.0f}px/s)")

# combined screen-space speed of the push centre + ease-out check
xs = push["tracks"]["x"]; ys = push["tracks"]["y"]
n = min(len(xs), len(ys))
spd = [math.hypot(xs[i + 1][1] - xs[i][1], ys[i + 1][1] - ys[i][1])
       for i in range(n - 1)]
peak2 = max(spd)
print(f"  combined peak translation: {peak2:.2f}px/frame "
      f"(ceiling 6 px/frame, STANDARDS SS5)")
for label, sl in (("first5", spd[:5]), ("mid5", spd[len(spd)//2 - 2:len(spd)//2 + 3]),
                  ("last5", spd[-5:])):
    print(f"    translation {label}: mean {sum(sl)/len(sl):.2f}px/frame")
print(f"  push span: {xs[0][0]:.3f} -> {xs[-1][0]:.3f} "
      f"({xs[-1][0] - xs[0][0]:.3f}s); next beat B010 starts 46.112, "
      f"so {46.112 - xs[-1][0]:.2f}s of held frame after the push lands")

# ---- B021 tilt-pose ----
tilt = root["tracks"]["tilt-pose"]
ts = [k[0] for k in tilt]; vs = [k[1] for k in tilt]
diffs = [abs(vs[i + 1] - vs[i]) for i in range(len(vs) - 1)]
print("\n== B021 TILT-POSE (root tracks.tilt-pose) ==")
print(f"  keys={len(tilt)} span={ts[0]:.3f}->{ts[-1]:.3f} ({ts[-1]-ts[0]:.3f}s) "
      f"pose {vs[0]}->{vs[-1]} peak={max(diffs):.2f} poses/frame "
      f"({max(diffs)*30:.1f} poses/s) eases="
      f"{collections.Counter(str(k[2]) if len(k) > 2 else 'smooth(default)' for k in tilt[1:])}")

# ---- trapezoid / named-ease use ----
print("\n== NAMED EASES (standard/decelerate/accelerate/emphasized/trapezoid/bezier) ==")
for k, v in EASES.most_common():
    if k not in ("linear", "hold", "smooth", "smooth(default)"):
        print(f"  {k}: {v}")
