#!/usr/bin/env python3
"""Transitions census for the Section Zero learning loop (topic 8).

Reads the live JSON only (pipeline/wt/system/scenes/section-zero/*.json,
B001-B040); writes nothing. Measures what our film actually does:
  1. beat durations (the film's shot lengths) vs ASL bands
  2. opacity ramps in node tracks (fade-in / fade-out / dissolve-like
     appearances): ramp durations, and any ramp straddling a beat boundary
     (= a dissolve between beats, as opposed to a hard cut)
  3. holds at beat boundaries: settle = last keyframe before the boundary
     to the boundary; entry = boundary to first keyframe after it
Usage: python3 plans/knowledge/obs/transitions_census.py [BEAT]
"""
import json, glob, os, statistics, sys

BASE = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
FRAG = os.path.join(BASE, "pipeline/wt", "system", "scenes", "section-zero")


def walk(node, out):
    if isinstance(node, dict):
        tr = node.get("tracks") or {}
        for name, keys in tr.items():
            if isinstance(keys, list) and keys and isinstance(keys[0], (list, tuple)):
                out.append((node.get("id", "?"), name, keys))
        for v in node.values():
            walk(v, out)
    elif isinstance(node, list):
        for v in node:
            walk(v, out)


def main():
    only = sys.argv[1].upper() if len(sys.argv) > 1 else None
    beats = []
    keyframes = []  # (node_id, track, t, value)
    for f in sorted(glob.glob(os.path.join(FRAG, "b*.json"))):
        d = json.load(open(f))
        for b in d.get("beats", []):
            beats.append((b["id"], float(b["start"]), float(b["end"])))
        trs = []
        walk(d.get("nodes", {}), trs)
        for nid, name, keys in trs:
            for k in keys:
                try:
                    keyframes.append((nid, name, float(k[0]), float(k[1])))
                except (TypeError, ValueError):
                    pass
    beats.sort(key=lambda x: x[1])
    if only:
        beats = [b for b in beats if b[0] == only]
    print(f"beats: {len(beats)}  keyframes: {len(keyframes)}")
    durs = [e - s for _, s, e in beats]
    print(f"beat duration: median {statistics.median(durs):.2f} s  "
          f"min {min(durs):.2f} ({beats[durs.index(min(durs))][0]})  "
          f"max {max(durs):.2f} ({beats[durs.index(max(durs))][0]})")
    print(f"  <2 s: {sum(1 for x in durs if x < 2)}  2-6 s: "
          f"{sum(1 for x in durs if 2 <= x <= 6)}  >6 s: {sum(1 for x in durs if x > 6)}")
    for bid, s, e in beats:
        print(f"  {bid}: {s:.2f}-{e:.2f} ({e - s:.2f} s)")

    # opacity ramps: consecutive keyframes on the same (node, track) where
    # value moves 0<->1 (or 0<->x) — a fade in/out
    from collections import defaultdict
    series = defaultdict(list)
    for nid, name, t, v in keyframes:
        series[(nid, name)].append((t, v))
    ramps = []  # (start, end, from, to, node, track)
    for (nid, name), ks in series.items():
        ks.sort()
        for (t0, v0), (t1, v1) in zip(ks, ks[1:]):
            if abs(v1 - v0) >= 0.5 and t1 > t0:
                ramps.append((t0, t1, v0, v1, nid, name))
    op = [r for r in ramps if "opacity" in r[5].lower()]
    print(f"\nopacity ramps (>=0.5 swing): {len(op)}")
    if op:
        ds = [r[1] - r[0] for r in op]
        print(f"  duration: median {statistics.median(ds):.3f} s  "
              f"min {min(ds):.3f}  max {max(ds):.3f}")
        print(f"  pop-like <0.33 s (<8f @24fps, reads as a cut or a mistake): "
              f"{sum(1 for x in ds if x < 0.33)}")
        print(f"  soft-cut 0.33-0.5 s: {sum(1 for x in ds if 0.33 <= x < 0.5)}  "
              f"standard dissolve 0.5-2 s: "
              f"{sum(1 for x in ds if 0.5 <= x <= 2.0)}  "
              f"slow fade >2 s: {sum(1 for x in ds if x > 2)}")
        for r in sorted(op, key=lambda r: r[1] - r[0], reverse=True)[:8]:
            print(f"  {r[4]} {r[5]}: {r[0]:.2f}-{r[1]:.2f} "
                  f"({r[1]-r[0]:.2f} s) {r[2]}->{r[3]}")
    # ramps straddling a beat boundary = dissolve between beats.
    # Ramps >3 s are slow element drifts, not beat transitions: exclude them.
    bounds = [s for _, s, _ in beats[1:]]
    strad = [r for r in op if r[1] - r[0] <= 3.0
             and any(r[0] < b < r[1] for b in bounds)]
    print(f"\nramps <=3 s straddling a beat boundary (dissolve between beats): "
          f"{len(strad)}")
    for r in strad:
        b = [x for x in bounds if r[0] < x < r[1]][0]
        print(f"  {r[4]} {r[5]}: {r[0]:.2f}-{r[1]:.2f} ({r[1]-r[0]:.2f} s) "
              f"{r[2]}->{r[3]} across boundary {b:.2f}")
    slow_strad = [r for r in op if r[1] - r[0] > 3.0
                  and any(r[0] < b < r[1] for b in bounds)]
    print(f"slow drifts >3 s straddling boundaries (element fade-outs, "
          f"not beat dissolves): {len(slow_strad)}")
    print(f"beat boundaries (hard cuts): {len(bounds)}")

    # holds at boundaries: settle + entry from keyframe times
    times = sorted(set(t for _, _, t, _ in keyframes))
    print("\nholds at beat boundaries (settle = last key before -> boundary; "
          "entry = boundary -> first key after):")
    settles, entries = [], []
    for bid, s, _ in beats[1:]:
        prev = [t for t in times if t < s]
        nxt = [t for t in times if t >= s]
        st = s - prev[-1] if prev else None
        en = nxt[0] - s if nxt else None
        if st is not None:
            settles.append(st)
        if en is not None:
            entries.append(en)
        print(f"  {bid} @{s:.2f}: settle "
              f"{st:.2f} s" if st is not None else "  settle n/a",
              f" entry {en:.2f} s" if en is not None else " entry n/a")
    if settles:
        print(f"settle: median {statistics.median(settles):.2f} s  "
              f"min {min(settles):.2f}  max {max(settles):.2f}  "
              f"<0.5 s: {sum(1 for x in settles if x < 0.5)}")
    if entries:
        print(f"entry: median {statistics.median(entries):.2f} s  "
              f"min {min(entries):.2f}  max {max(entries):.2f}  "
              f"<0.5 s: {sum(1 for x in entries if x < 0.5)}")

    # Cue-based holds: root cues are NAMED events (B001-B020 only in the
    # root JSON; later beats keep events in fragment signals). A boundary
    # with a cue <0.5 s on BOTH sides gives the viewer no re-orientation
    # breath. This is the rule's measurement; the keyframe numbers above
    # are a floor (sampled tracks compress them toward 0).
    root = json.load(open(os.path.join(BASE, "pipeline/wt", "system",
                                       "scenes",
                                       "section-zero-b001-035.final.json")))
    cues = root.get("cues", {})
    ct = sorted(float(v) for v in cues.values() if isinstance(v, (int, float)))
    print(f"\ncue-based holds (root cues only, {len(ct)} cues, "
          f"covering up to {max(ct):.1f} s):")
    both = []
    for bid, s, _ in beats[1:]:
        prev = [t for t in ct if t < s]
        nxt = [t for t in ct if t >= s]
        if not prev or not nxt:
            continue
        st, en = s - prev[-1], nxt[0] - s
        mark = " <-- BOTH <0.5 s" if st < 0.5 and en < 0.5 else ""
        if mark:
            both.append(bid)
        print(f"  {bid} @{s:.2f}: settle {st:.2f} s  entry {en:.2f} s{mark}")
    print(f"boundaries with BOTH settle and entry <0.5 s (cue-based): "
          f"{len(both)}: {', '.join(both) if both else 'none'}")


if __name__ == "__main__":
    main()
