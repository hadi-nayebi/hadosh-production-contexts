#!/usr/bin/env python3
"""Unit 4 camera-motion audit (read-only prep).

Rules (section_zero_standards): only the camera moves, world fixed;
motion smooth, no jump at landing; framing judged separately
(U4-CAMERA-FRAMING-AUDIT). Locked Unit 3 camera is the reference:
static at one pose through every GEN chunk.

Judge, from the dumps only (no Blender):
- census: every Unit 4 dump key classified camera (type CAMERA) /
  near-miss (camera-synonym name, not a camera) / other; judged =
  camera keys, named unjudged = near-miss + other. Arithmetic
  printed. Segment census: every maximal still/moving camera
  segment judged or named; arithmetic printed.
- segments: maximal runs of steps with speed above STILL (world
  units/frame; still steps in the live dump are exact 0 or under
  the threshold, printed). Per segment: distance, speed max/median,
  accel max |dv|, jerk max |d2v|, forward-angle step max, roll
  range, direction reversals, verdict.
- verdict bounds (audit bounds, basis printed beside live maxima):
  FAIL-JUMP one-frame step over JUMP_VEL or accel over JUMP_ACCEL;
  FAIL-ANG-JUMP forward step over ANG_STEP; FAIL-ROLL-WOBBLE roll
  range over ROLL_RANGE or roll step over ROLL_STEP;
  FAIL-REVERSAL velocity direction change over REVERSAL between
  consecutive moving steps; NONFINITE any non-finite matrix value.
- lens/roll constancy: camera| channels (lens, sensor, shift,
  clip) min/max; roll from camera X axis vs world Z; basis norms.
- holds vs narration beats: beat frames from the voice-placement
  audit table; camera state per beat printed.
Known-bad plants go through classify()+judge() together.
  audit.py --known-bad
  audit.py --u4
"""
import argparse, csv, json, math, os, re
from collections import Counter
import numpy as np

PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
OUT = os.path.dirname(os.path.abspath(__file__))
SYN = re.compile(r"camera|dolly|crane|tripod|lens|viewfinder", re.I)
STILL = 1e-4          # world units/frame; live still max printed
JUMP_VEL = 0.25       # ~2x live rush peak, printed
JUMP_ACCEL = 0.05     # ~15x live accel max, printed
ANG_STEP = 3.0        # deg/frame; live max printed
ROLL_RANGE = 1.0      # deg within a segment
ROLL_STEP = 0.5       # deg/frame
REVERSAL = 90.0       # deg between consecutive moving steps


def classify(name, typ):
    if typ == "CAMERA":
        return "camera"
    if SYN.search(name):
        return "near-miss"
    return "other"


def judge(rec):
    """rec: segment stats dict. One verdict, by name. NaN/wrong
    type refuse, never PASS."""
    keys = ("vel_max", "accel_max", "ang_step_max", "roll_range",
            "roll_step_max", "reversal_max", "nonfinite")
    for k in keys:
        x = rec[k]
        if (isinstance(x, bool) or not isinstance(x, (int, float))
                or not math.isfinite(x)):
            return "NONFINITE"
    if rec["nonfinite"] > 0:
        return "NONFINITE"
    if rec["vel_max"] > JUMP_VEL or rec["accel_max"] > JUMP_ACCEL:
        return "FAIL-JUMP"
    if rec["ang_step_max"] > ANG_STEP:
        return "FAIL-ANG-JUMP"
    if rec["roll_range"] > ROLL_RANGE or rec["roll_step_max"] > ROLL_STEP:
        return "FAIL-ROLL-WOBBLE"
    if rec["reversal_max"] > REVERSAL:
        return "FAIL-REVERSAL"
    return "PASS-MOVE" if rec["vel_max"] > STILL else "PASS-HOLD"


def load_dump(dumpdir, stem):
    meta = json.load(open(os.path.join(dumpdir, stem + ".json")))
    nf, nk = meta["shapes"]["pres.u8"]
    mw = np.memmap(os.path.join(dumpdir, stem + ".mw.f32"), dtype="<f4",
                   mode="r").reshape(nf, nk, 3, 4)
    return meta, mw


def camera_path(meta, mw):
    k = meta["keys"].index(meta["camera_key"])
    return np.asarray(mw[:, k], dtype=np.float64)


def segments(m, f0):
    """Maximal still/moving segments over steps of matrix series m
    (frames f0..f0+len(m)-1). Returns segment stat dicts."""
    pos = m[:, :, 3]
    step = np.diff(pos, axis=0)
    vel = np.linalg.norm(step, axis=1)
    fwd = -m[:, :, 2] / np.linalg.norm(m[:, :, 2], axis=1,
                                       keepdims=True)
    xax = m[:, :, 0] / np.linalg.norm(m[:, :, 0], axis=1,
                                      keepdims=True)
    roll = np.degrees(np.arcsin(np.clip(xax[:, 2], -1, 1)))
    ang = np.degrees(np.arccos(np.clip(
        np.sum(fwd[:-1] * fwd[1:], axis=1), -1, 1)))
    moving = vel > STILL
    runs, s = [], 0
    for i in range(1, len(moving) + 1):
        if i == len(moving) or moving[i] != moving[s]:
            runs.append((s, i))          # steps s..i-1
            s = i
    out = []
    for a, b in runs:
        v = vel[a:b]
        acc = np.abs(np.diff(vel[max(a - 1, 0):b + 1])) \
            if b - a >= 1 else np.array([0.0])
        jerk = np.abs(np.diff(vel[max(a - 1, 0):b + 1], 2)) \
            if b - a >= 2 else np.array([0.0])
        cos = np.sum(step[a:b - 1] * step[a + 1:b], axis=1) / \
            np.maximum(vel[a:b - 1] * vel[a + 1:b], 1e-12) \
            if b - a >= 2 else np.array([1.0])
        both = (vel[a:b - 1] > STILL) & (vel[a + 1:b] > STILL) \
            if b - a >= 2 else np.array([False])
        rev = np.degrees(np.arccos(np.clip(cos, -1, 1)))
        rec = {
            "f0": f0 + a, "f1": f0 + b, "steps": b - a,
            "kind": "move" if moving[a] else "hold",
            "dist": float(v.sum()),
            "vel_max": float(v.max()) if len(v) else 0.0,
            "vel_med": float(np.median(v)) if len(v) else 0.0,
            "accel_max": float(acc.max()) if len(acc) else 0.0,
            "jerk_max": float(jerk.max()) if len(jerk) else 0.0,
            "ang_step_max": float(ang[a:b].max()) if b > a else 0.0,
            "roll_min": float(roll[a:b + 1].min()),
            "roll_max": float(roll[a:b + 1].max()),
            "roll_range": float(roll[a:b + 1].max()
                                - roll[a:b + 1].min()),
            "roll_step_max": float(np.abs(np.diff(
                roll[a:b + 1])).max()) if b > a else 0.0,
            "reversal_max": float(rev[both].max()) if both.any()
            else 0.0,
            "nonfinite": int((~np.isfinite(m[a:b + 1])).sum()),
        }
        rec["verdict"] = judge(rec)
        out.append(rec)
    return out, vel, roll, ang


def synth_path(pos, roll_deg=None):
    """Matrix series from positions, forward -Y, optional roll."""
    n = len(pos)
    m = np.zeros((n, 3, 4))
    r = np.radians(roll_deg if roll_deg is not None else np.zeros(n))
    m[:, 0, 0], m[:, 2, 0] = np.cos(r), np.sin(r)   # X axis, rolled
    m[:, 1, 1] = 1.0
    m[:, 0, 2], m[:, 2, 2] = -np.sin(r), np.cos(r)  # Z axis
    m[:, :, 3] = pos
    return m


def known_bad():
    cases = []

    def plant(name, typ, m, want):
        fam = classify(name, typ)
        segs, *_ = segments(m, 1)
        got = [s["verdict"] for s in segs]
        ok = want in got
        cases.append(ok)
        print("plant %-24s family %-9s verdicts %s want %s %s"
              % (name, fam, ",".join(got), want,
                 "ok" if ok else "MISMATCH"))

    t = np.arange(60)
    smooth = np.c_[np.zeros(60), -6 + 0.001 * t ** 1.5 / 10,
                   np.full(60, 2.0)]
    plant("Camera | Wide", "CAMERA", synth_path(smooth), "PASS-MOVE")
    plant("Camera | Wide", "CAMERA",
          synth_path(np.tile([0.1, -6.8, 2.26], (60, 1))),
          "PASS-HOLD")
    jump = np.tile([0.1, -6.8, 2.26], (60, 1))
    jump[30:, 1] += 1.0                     # one-frame 1.0 jump
    plant("Camera | Wide", "CAMERA", synth_path(jump), "FAIL-JUMP")
    wob = 5.0 * np.sin(t / 3.0)             # roll wobble +-5 deg
    plant("Camera | Wide", "CAMERA",
          synth_path(np.tile([0.1, -6.8, 2.26], (60, 1)), wob),
          "FAIL-ROLL-WOBBLE")
    rev = np.c_[np.zeros(60),
                np.where(t < 30, -6 + 0.01 * t,
                         -5.7 - 0.01 * (t - 30)),
                np.full(60, 2.0)]          # direction reversal
    plant("Camera | Wide", "CAMERA", synth_path(rev),
          "FAIL-REVERSAL")
    nan = np.tile([0.1, -6.8, 2.26], (60, 1))
    nan[10, 0] = np.nan
    plant("Camera | Wide", "CAMERA", synth_path(nan), "NONFINITE")
    plant("Camera | Second", "CAMERA", synth_path(smooth),
          "PASS-MOVE")                      # extra camera judged
    assert classify("Camera | Second", "CAMERA") == "camera"
    assert classify("Dolly | main", "EMPTY") == "near-miss"
    assert classify("camera | main", "MESH") == "near-miss"
    assert classify("Viewfinder frame", "MESH") == "near-miss"
    assert classify("Fleet | canoe", "MESH") == "other"
    print("classify plants ok: extra camera judged, dolly/camera/"
          "viewfinder near-miss named, boat other")
    # locked Unit 3 reference through the same code path
    ref_segs = ref_steps = 0
    for chunk in ("dump-gen", "dump-gen-c02", "dump-gen-c03",
                  "dump-gen-c04", "dump-gen-c05", "dump-gen-c06"):
        meta, mw = load_dump(os.path.join(PROJ, "unit3-build",
                                          chunk), "gen")
        segs, vel, roll, ang = segments(camera_path(meta, mw),
                                        meta["frames"][0])
        ref_segs += len(segs)
        ref_steps += len(vel)
        print("reference %s frames %d-%d segments %d verdicts %s "
              "vel_max %.4f roll_range %.4f"
              % (chunk, meta["frames"][0], meta["frames"][1],
                 len(segs), ",".join(s["verdict"] for s in segs),
                 vel.max(), roll.max() - roll.min()))
    print("reference u3-gen chunks 6 segments %d steps %d"
          % (ref_segs, ref_steps))
    assert all(cases)
    print("KNOWN-BAD PASS")


def run():
    meta, mw = load_dump(os.path.join(PROJ, "unit4-build", "dump"),
                         "v3")
    fams = Counter(classify(n, meta["types"][n])
                   for n in meta["keys"])
    near = [n for n in meta["keys"]
            if classify(n, meta["types"][n]) == "near-miss"]
    judged = fams["camera"]
    named = fams["near-miss"] + fams["other"]
    print("census keys %d judged %d named_unjudged %d sum %d "
          "difference %d" % (len(meta["keys"]), judged, named,
                             judged + named,
                             len(meta["keys"]) - judged - named))
    print("families " + " ".join("%s %d" % kv
                                 for kv in sorted(fams.items())))
    print("near-miss %d named: %s" % (len(near), "; ".join(near)))
    m = camera_path(meta, mw)
    segs, vel, roll, ang = segments(m, meta["frames"][0])
    print("segment_census segments %d judged %d named_unjudged 0 "
          "difference 0" % (len(segs), len(segs)))
    print("steps %d moving %d still %d still_vel_max %.6f "
          "exact_zero %d" % (len(vel), int((vel > STILL).sum()),
                             int((vel <= STILL).sum()),
                             vel[vel <= STILL].max(),
                             int((vel == 0).sum())))
    for i, s in enumerate(segs):
        print("segment %d %s f%d-%d steps %d dist %.4f vel_max %.4f "
              "vel_med %.4f accel_max %.4f jerk_max %.5f "
              "ang_step_max %.3f roll %.3f..%.3f reversal_max %.2f "
              "verdict %s"
              % (i, s["kind"], s["f0"], s["f1"], s["steps"],
                 s["dist"], s["vel_max"], s["vel_med"],
                 s["accel_max"], s["jerk_max"], s["ang_step_max"],
                 s["roll_min"], s["roll_max"], s["reversal_max"],
                 s["verdict"]))
    print("bounds jump_vel %.2f jump_accel %.2f ang_step %.1f "
          "roll_range %.1f roll_step %.1f reversal %.0f still %.0e"
          % (JUMP_VEL, JUMP_ACCEL, ANG_STEP, ROLL_RANGE, ROLL_STEP,
             REVERSAL, STILL))
    print("path vel_max %.4f at f%d accel_max %.4f jerk_max %.5f "
          "ang_step_max %.3f at f%d roll_min %.3f roll_max %.3f"
          % (vel.max(), vel.argmax() + 2,
             np.abs(np.diff(vel)).max(),
             np.abs(np.diff(vel, 2)).max(), ang.max(),
             ang.argmax() + 2, roll.min(), roll.max()))
    basis = np.linalg.norm(m[:, :, :3], axis=1)
    print("basis min %.4f max %.4f nonfinite %d"
          % (basis.min(), basis.max(), int((~np.isfinite(m)).sum())))
    fwd = -m[:, :, 2] / np.linalg.norm(m[:, :, 2], axis=1,
                                       keepdims=True)
    pitch = np.degrees(np.arcsin(np.clip(fwd[:, 2], -1, 1)))
    yaw = np.degrees(np.arctan2(fwd[:, 0], fwd[:, 1]))
    for f in (1, 97, 1843, 1962):
        print("pose f%d pos %.4f %.4f %.4f pitch %.2f yaw %.2f"
              % (f, *m[f - 1, :, 3], pitch[f - 1], yaw[f - 1]))
    # camera channels
    nf = meta["shapes"]["ch.f32"][0]
    nch = meta["shapes"]["ch.f32"][1]
    chm = np.memmap(os.path.join(PROJ, "unit4-build/dump/v3.ch.f32"),
                    dtype="<f4", mode="r").reshape(nf, nch)
    cam_ch = [c for c in meta["channels"] if c.startswith("camera|")]
    print("channels %d camera_channels %d named_unjudged %d"
          % (nch, len(cam_ch), nch - len(cam_ch)))
    for c in cam_ch:
        v = np.asarray(chm[:, meta["channels"].index(c)],
                       dtype=np.float64)
        print("channel %s min %.4f max %.4f nonfinite %d"
              % (c, v.min(), v.max(), int((~np.isfinite(v)).sum())))
    # holds vs narration beats (voice-placement table)
    beats = []
    with open(os.path.join(PROJ, "work/u4-voice-placement-audit",
                           "placement.csv")) as fh:
        for row in csv.DictReader(fh):
            if row["role"] == "voice-beat":
                beats.append((row["id"], int(row["beat_f"]),
                              int(row["next_f"])))
    print("beats %d" % len(beats))
    for bid, bf, nf_ in beats:
        seg = vel[bf - 1:nf_ - 1]
        state = "move" if (seg > STILL).any() else "hold"
        print("beat %s f%d-%d camera %s moving_steps %d "
              "vel_max %.4f" % (bid, bf, nf_ - 1, state,
                                int((seg > STILL).sum()),
                                seg.max() if len(seg) else 0.0))
    print("derived settle_gap_f %d rush_lead_f %d end_vel %.4f "
          "opening_dist %.4f rush_dist %.4f"
          % (beats[1][1] - segs[1]["f1"], beats[-1][1] - segs[3]["f0"],
             vel[-1], segs[1]["dist"], segs[3]["dist"]))
    with open(os.path.join(OUT, "segments.csv"), "w",
              newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["segment", "kind", "f0", "f1", "steps", "dist",
                    "vel_max", "vel_med", "accel_max", "jerk_max",
                    "ang_step_max", "roll_min", "roll_max",
                    "reversal_max", "verdict"])
        for i, s in enumerate(segs):
            w.writerow([i, s["kind"], s["f0"], s["f1"], s["steps"],
                        "%.4f" % s["dist"], "%.4f" % s["vel_max"],
                        "%.4f" % s["vel_med"],
                        "%.4f" % s["accel_max"],
                        "%.5f" % s["jerk_max"],
                        "%.3f" % s["ang_step_max"],
                        "%.3f" % s["roll_min"], "%.3f" % s["roll_max"],
                        "%.2f" % s["reversal_max"], s["verdict"]])
    print("RUN DONE")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--known-bad", action="store_true")
    ap.add_argument("--u4", action="store_true")
    a = ap.parse_args()
    if a.known_bad:
        known_bad()
    if a.u4:
        run()
