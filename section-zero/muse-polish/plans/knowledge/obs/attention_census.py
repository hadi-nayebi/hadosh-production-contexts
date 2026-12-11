#!/usr/bin/env python3
"""Attention-explanation + end-screen/card census for the Section Zero learning loop (topic 8, HQ-asked).

Measures from the live JSON (pipeline/wt/system/scenes/section-zero/*.json, B001-B040):
  1) one idea per beat: narration sentences per beat + new on-screen labels
     introduced per beat (proxy for distinct ideas carried by one beat)
  2) depth shown visually: beats whose narration names a mechanism with
     layers/passes/depth (attention, layers, deeper) — how many exist yet
  3) end-screen zone: the final 20 s of the live film — beats overlapping it,
     their narration and labels, and whether any clean plate exists
  4) card moments: beats whose narration names another video / a previous
     episode / a paper (callback-card candidates)
Reads only; writes nothing.
Usage: python3 attention_census.py
"""
import glob, json, os, re

BASE = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
FRAG = os.path.join(BASE, "pipeline/wt/system/scenes/section-zero")

def sentences(text):
    return [s.strip() for s in re.split(r"[.!?]+", text or "") if s.strip()]

def labels_of(beat):
    w = beat.get("written", {}) or {}
    t = w.get("on_screen_text", []) or []
    return [str(x).strip() for x in t if str(x).strip()]

def main():
    beats = []
    for f in sorted(glob.glob(os.path.join(FRAG, "b*.json"))):
        d = json.load(open(f))
        beats.extend(d.get("beats", []))
    beats.sort(key=lambda b: b["start"])
    print(f"beats: {len(beats)}  film span {beats[0]['start']:.1f}-{beats[-1]['end']:.1f} s")
    seen_labels = set()
    multi = []
    for b in beats:
        narr = (b.get("written", {}) or {}).get("narration", "")
        ns = len(sentences(narr))
        labs = labels_of(b)
        new = [x for x in labs if x not in seen_labels]
        seen_labels.update(labs)
        flag = "MULTI-IDEA?" if (ns >= 3 and len(new) >= 2) else ""
        if flag:
            multi.append((b["id"], ns, len(new)))
        print(f"{b['id']} {b['start']:7.1f}-{b['end']:7.1f}s  sentences={ns} words={len(narr.split())} labels={len(labs)} new_labels={len(new)} {flag}")
    print(f"\nmulti-idea beats (>=3 sentences + >=2 new labels): {len(multi)} {multi}")
    sents = [len(sentences((b.get('written', {}) or {}).get('narration', ''))) for b in beats]
    print(f"sentences/beat: median {sorted(sents)[len(sents)//2]}, max {max(sents)}")

    print("\ndepth/mechanism beats (narration names layers/passes/deeper/attention):")
    for b in beats:
        narr = (b.get("written", {}) or {}).get("narration", "")
        if re.search(r"layer|pass|deeper|attention|depth", narr, re.I):
            print(f"  {b['id']}: {narr[:120]}")
    print("  (none found)" if not any(re.search(r"layer|pass|deeper|attention|depth", (b.get('written', {}) or {}).get('narration', ''), re.I) for b in beats) else "")

    end = beats[-1]["end"]
    print(f"\nend-screen zone: final 20 s = {end-20:.1f}-{end:.1f} s")
    clean = True
    for b in beats:
        if b["end"] > end - 20:
            narr = (b.get("written", {}) or {}).get("narration", "")
            labs = labels_of(b)
            if labs:
                clean = False
            print(f"  {b['id']} {b['start']:.1f}-{b['end']:.1f}s narr={narr[:100]!r} labels={labs}")
    print(f"clean plate in final 20 s: {'YES' if clean else 'NO — labels/visuals run to the end, no end-screen plate'}")

    print("\ncard moments (narration names another video / previous episode / a paper):")
    found = False
    for b in beats:
        narr = (b.get("written", {}) or {}).get("narration", "")
        if re.search(r"previous video|last video|quadrillion|Google|2017|paper|researchers", narr, re.I):
            found = True
            print(f"  {b['id']} {b['start']:.1f}s: {narr[:140]}")
    if not found:
        print("  none in live beats B001-B040")

if __name__ == "__main__":
    main()
