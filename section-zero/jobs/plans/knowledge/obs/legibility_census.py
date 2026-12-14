#!/usr/bin/env python3
"""Legibility census for the Section Zero learning loop (topic 6).

What the live JSON can measure, per beat B001-B040 (pipeline/wt):
  caption CPS  = narration chars / voice-clip seconds in the beat
                 (review captions split the narration over the beat's voice
                 clips by word length; clips come from audio_runs, times in
                 JSON; speech span approximated by clip span)
  label words  = max words in any on_screen_text item of the beat
  label chars  = longest on_screen_text item, chars
  label persist= seconds from the first beat a label string appears to the
                 end of the last beat containing it (labels stay up across
                 beats unless the JSON says otherwise)
  caption size = review overlay: 3.3 cqh -> 30 px at 412x915; max-width
                 80 cqw; max 2 lines (review-overlay.js)
  caption contrast worst case: white #fff on rgba(0,0,0,.55) over a white
                 frame -> effective bg #737373; best case over black -> 21:1
Reads pipeline/wt by default; SZ_TREE=<tree root holding system/scenes>
measures a staging snapshot instead (Learning 2026-12-12, row 7026: the
census silently omitted B040 because live wt has no b040-045 fragment).
Also prints rendered-cue CPS and longest cue: cues replicate live.js
captions() exactly (split at >80 chars / sentence end / >0.6 s pause,
+0.25 s hold, min-hold end = min(max(end, start+1, start+chars/17),
next cue start) — row 7027). Compartment trees (no beat start/end in
fragments) are materialised via the tree's own scene_include.load(). Treating a whole beat as one cue
invented caption_time BREACHes on B023/B025 (7.23/7.37 s claimed,
longest real cue 4.65/4.44 s; Learning 2026-12-12 rows 8740/8741).
A requested beat absent from the tree exits 2, never a silent empty table.
Usage: [SZ_TREE=<tree>] python3 legibility_census.py [BEAT ...]
"""
import json, glob, os, sys, statistics

BASE = os.path.expanduser("~/workspace/section-zero/polish")
WT = os.path.join(os.environ.get("SZ_TREE", os.path.join(BASE, "pipeline/wt")), "system/scenes")

def wcag_ratio(l1, l2):
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)

def rel_lum(rgb):
    def f(c):
        c /= 255.0
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (f(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b

beats, clips = {}, []
_tree = os.path.dirname(os.path.dirname(WT))
_root_scene = os.path.join(WT, "section-zero-b001-035.final.json")
if os.path.exists(_root_scene) and os.path.exists(os.path.join(_tree, "system/capture/scene_include.py")):
    sys.path.insert(0, os.path.join(_tree, "system/capture"))
    import scene_include
    _spec = scene_include.load(_root_scene)
    for b in _spec.get("beats", []):
        if "start" in b and "end" in b:
            beats.setdefault(b["id"], b)
    clips = [c for c in _spec.get("audio", [])
             if str(c.get("id", "")).startswith("voice") and "time" in c]
for f in sorted(glob.glob(os.path.join(WT, "section-zero", "b*.json"))) if not beats else []:
    d = json.load(open(f))
    for b in d.get("beats", []):
        beats.setdefault(b["id"], b)
    # voice clip spans
    for runs in (d.get("audio_runs") or {}).values():
        pass
# clip spans per beat: audio_runs live on fragments; collect (beat-ish) by time
for f in sorted(glob.glob(os.path.join(WT, "section-zero", "b*.json"))) if not clips else []:
    d = json.load(open(f))
    for v in (d.get("audio_runs") or {}).values():
        if isinstance(v, list):
            for c in v:
                if isinstance(c, dict) and "time" in c:
                    cid = str(c.get("id")) + " " + str(c.get("asset"))
                    if any(k in cid for k in ("voice", "take-", "ravi-", "line-")):
                        clips.append(c)

blist = sorted(beats.values(), key=lambda b: b["start"])
want = set(sys.argv[1:]) or None
if want:
    missing = sorted(want - set(beats))
    if missing:
        print(f"ERROR: beat(s) {missing} not in tree {WT} "
              f"(have {min(beats)}..{max(beats)}); set SZ_TREE to a staging tree",
              file=sys.stderr)
        sys.exit(2)

# label persistence: first/last beat per label string
first, last = {}, {}
for b in blist:
    for t in b.get("written", {}).get("on_screen_text", []) or []:
        if t.startswith("("):
            continue
        first.setdefault(t, b["start"])
        last[t] = b["end"]

print("caption size: 3.3 cqh = 30 px font at 412x915; max-width 80 cqw; max 2 lines")
lum_white = rel_lum((255, 255, 255))
lum_worst_bg = rel_lum((115, 115, 115))  # rgba(0,0,0,.55) over white
print(f"caption contrast: worst-case (white frame behind) {wcag_ratio(lum_white, lum_worst_bg):.1f}:1; "
      f"best-case (black frame) {wcag_ratio(lum_white, 0.0):.1f}:1; WCAG AA needs 4.5:1")
print()
print(f"{'beat':6} {'dur':>5} {'narr':>4} {'cps':>5} {'rcps':>5} {'cue_s':>5} {'labels':>6} {'maxwds':>6} {'maxch':>5} {'worst_label_persist':>19}")
worst_cps, worst_label = [], []
for b in blist:
    if want and b["id"] not in want:
        continue
    dur = b["end"] - b["start"]
    narr = (b.get("written", {}).get("narration") or "")
    nch = len(narr)
    # clip seconds inside this beat
    csec = 0.0
    for c in clips:
        t0, t1 = c["time"]
        lo, hi = max(t0, b["start"]), min(t1, b["end"])
        if hi > lo:
            csec += hi - lo
    cps = nch / csec if csec > 0 else float("nan")
    # rendered cues, live.js captions() replicated: voice spans whose
    # midpoint is in the beat, words shared out by length, split at
    # >80 chars / sentence end / >0.6 s pause, +0.25 s hold, clamp to
    # the next cue (next voice clip start for the beat's last cue).
    spans = [c["time"] for c in clips
             if b["start"] <= (c["time"][0] + c["time"][1]) / 2 < b["end"]]
    if not spans:
        spans = [[b["start"], b["end"]]]
    words = narr.split()
    total = sum(e - s for s, e in spans)
    chars = sum(len(w) + 1 for w in words) or 1
    def at(u):
        for s, e in spans:
            if u <= e - s: return s + u
            u -= e - s
        return spans[-1][1]
    timed, acc = [], 0
    for w in words:
        timed.append((w, at(acc / chars * total),
                      at((acc + len(w) + 1) / chars * total)))
        acc += len(w) + 1
    cues, cur = [], []
    def flush():
        if cur:
            cues.append((cur[0][1], cur[-1][2] + 0.25,
                         len(" ".join(x[0] for x in cur))))
            cur.clear()
    for wd in timed:
        if cur and (wd[1] - cur[-1][2] > 0.6 or
                    len(" ".join(x[0] for x in cur + [wd])) > 80):
            flush()
        cur.append(wd)
        if wd[0][-1:] in ".?!":
            flush()
    flush()
    nxt = min((c["time"][0] for c in clips
               if cues and c["time"][0] > cues[-1][0]), default=None)
    cue_durs = []
    for i, (c0, c1, cn) in enumerate(cues):
        end = max(c1, c0 + 1, c0 + cn / 17)  # min-hold, row 7027
        bound = cues[i + 1][0] if i + 1 < len(cues) else nxt
        if bound is not None:
            end = min(end, bound)
        cue_durs.append((end - c0, cn))
    cue_span = max((d for d, _ in cue_durs), default=0.0)
    rcps = max((cn / d for d, cn in cue_durs if d > 0), default=float("nan"))
    texts = [t for t in (b.get("written", {}).get("on_screen_text", []) or []) if not t.startswith("(")]
    maxw = max((len(t.split()) for t in texts), default=0)
    maxch = max((len(t) for t in texts), default=0)
    # shortest persistence among this beat's labels
    pers = [last[t] - first[t] for t in texts] if texts else []
    print(f"{b['id']:6} {dur:5.2f} {nch:4d} {cps:5.1f} {rcps:5.1f} {cue_span:5.2f} {len(texts):6d} {maxw:6d} {maxch:5d} "
          f"{(min(pers) if pers else 0):19.2f}")
    if csec > 0:
        worst_cps.append((cps, b["id"], nch, round(csec, 2)))
    for t in texts:
        worst_label.append((last[t] - first[t], t, b["id"]))

print()
print("highest caption CPS (Netflix cap 20, BBC ~14-16):")
for cps, bid, nch, cs in sorted(worst_cps, reverse=True)[:8]:
    print(f"  {bid}: {cps:.1f} cps ({nch} chars / {cs} s)")
print("median CPS:", round(statistics.median(c for c, _, _, _ in worst_cps), 1) if worst_cps else None)
print("shortest label persistence (Netflix min cue 0.83 s):")
for p, t, bid in sorted(worst_label)[:8]:
    print(f"  {p:5.2f} s  {t!r} (first in {bid})")
print("longest labels (BBC 37 chars broadcast / Netflix 42 per line):")
seen = {}
for b in blist:
    for t in (b.get("written", {}).get("on_screen_text", []) or []):
        if not t.startswith("("):
            seen[t] = max(seen.get(t, 0), len(t))
for t, n in sorted(seen.items(), key=lambda kv: -kv[1])[:8]:
    print(f"  {n:2d} chars  {t!r}")
