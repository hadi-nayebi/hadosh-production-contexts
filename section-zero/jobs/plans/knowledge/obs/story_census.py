#!/usr/bin/env python3
"""Explainer story-structure census for the Section Zero learning loop (topic 9).

Measures from the live JSON (pipeline/wt/system/scenes/section-zero/*.json,
fragments B001-B040 + root section-zero-b001-035.final.json for units):
  1) segments: each unit's duration vs the Guo/Brame <6 min segment cap;
     beats per unit (one idea per beat lives in ATTENTION.md; here: units).
  2) signposts: orienting words in narration per beat (first/next/now/then/
     so/but/remember/recall/back/again/earlier/later/finally/as we saw/
     before/after) — beats with 0 signposts carry no spoken orientation.
  3) setups/payoffs: content words (len>=5, stoplisted) first-seen in a
     beat, re-seen in a later beat = payoff; never re-seen = unclosed
     setup. Setup->payoff gap in seconds/beats; recaps = first reuse >=5
     beats later; in-window reuses = gap 60-180 s (10-20% of the ~13 min
     video, Cepeda et al. 2008 optimal-gap ratio applied to the film).
  4) motif terms: paid off more than once.
Reads only; writes nothing.
Usage: python3 story_census.py
"""
import glob, json, os, re
from collections import defaultdict

BASE = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
FRAG = os.path.join(BASE, "pipeline/wt", "system", "scenes", "section-zero")
ROOT = os.path.join(BASE, "pipeline/wt", "system", "scenes", "section-zero-b001-035.final.json")

STOP = set("""the a an and or of to in on at for with from by as is are was were be been
being have has had do does did will would can could should may might must
this that these those it its it's he she they we you i me him her us them
his her their our your my mine not no yes if then than so but when while
what which who whom how why where all any some none one two three more
most other another each every both either neither just only also even
still already yet now here there then once about into over under again
further out up down off through between during before after above below
very really much many few little own same such no nor per via""".split())

SIGNPOSTS = ["first", "next", "now", "then", "so", "but", "remember", "recall",
             "back", "again", "earlier", "later", "finally", "as we saw",
             "before", "after", "here is", "here's", "let's", "notice", "watch"]

def sentences(text):
    return [s.strip() for s in re.split(r"[.!?]+", text or "") if s.strip()]

def words(text):
    return re.findall(r"[a-z][a-z\-']{3,}", (text or "").lower())

def main():
    beats = []
    for f in sorted(glob.glob(os.path.join(FRAG, "b*.json"))):
        d = json.load(open(f))
        beats.extend(d.get("beats", []))
    beats.sort(key=lambda b: b["start"])
    print(f"beats: {len(beats)}  film span {beats[0]['start']:.1f}-{beats[-1]['end']:.1f} s")

    root = json.load(open(ROOT))
    print("\nunits (Guo/Brame segment cap <6 min = 360 s):")
    for u in root.get("units", []):
        if u.get("start") is None or u.get("end") is None:
            print(f"  {u['id']} {u.get('name','?')[:52]:52s} UNTIMED (no start/end in root JSON)")
            continue
        dur = u["end"] - u["start"]
        nbeats = sum(1 for b in beats if u["start"] <= b["start"] < u["end"])
        flag = "OVER 6 MIN" if dur > 360 else "ok"
        print(f"  {u['id']} {u['name'][:52]:52s} {u['start']:6.1f}-{u['end']:6.1f}s dur {dur:6.1f}s beats {nbeats:2d} {flag}")

    print("\nsignposts per beat (orienting words in narration; 0 = no spoken orientation):")
    zero = []
    for b in beats:
        narr = (b.get("written", {}) or {}).get("narration", "")
        low = narr.lower()
        hits = [s for s in SIGNPOSTS if s in low]
        if not hits:
            zero.append(b["id"])
        print(f"  {b['id']} {b['start']:7.1f}s sentences={len(sentences(narr)):d} signposts={len(hits)} {hits}")
    print(f"beats with 0 signposts: {len(zero)} {zero}")

    print("\nsetups / payoffs (content words len>=5, first-seen -> re-seen in a later beat):")
    first_seen = {}
    reuse = defaultdict(list)  # word -> [(beat, time)]
    for b in beats:
        for w in set(words((b.get("written", {}) or {}).get("narration", ""))) - STOP:
            if w not in first_seen:
                first_seen[w] = (b["id"], b["start"])
            else:
                reuse[w].append((b["id"], b["start"]))
    planted = set(first_seen)
    paid = {w: r for w, r in reuse.items()}
    unclosed = sorted(planted - set(paid))
    print(f"planted content terms: {len(planted)}  paid off (>=1 later reuse): {len(paid)}  unclosed: {len(unclosed)}")
    print(f"unclosed setups (introduced once, never reused in live beats): {unclosed}")
    gaps = []
    recaps = []
    for w, rs in sorted(paid.items()):
        fb, ft = first_seen[w]
        rb, rt = rs[0]
        gap = rt - ft
        gaps.append(gap)
        nbeats = beats.index(next(b for b in beats if b["id"] == rb)) - beats.index(next(b for b in beats if b["id"] == fb))
        tag = ""
        if nbeats >= 5:
            recaps.append((w, fb, rb, gap))
            tag = "RECAP(>=5 beats)"
        if 60 <= gap <= 180:
            tag += " IN-WINDOW(60-180s)"
        print(f"  {w:16s} {fb}@{ft:6.1f}s -> {rb}@{rt:6.1f}s gap {gap:6.1f}s ({nbeats} beats) reuses={len(rs)} {tag}")
    gaps.sort()
    med = gaps[len(gaps)//2] if gaps else 0
    inwin = sum(1 for g in gaps if 60 <= g <= 180)
    print(f"\nsetup->payoff gap: median {med:.1f}s  in 60-180 s window: {inwin}/{len(gaps)}")
    print(f"spaced recaps (first reuse >=5 beats later): {len(recaps)}")
    for w, fb, rb, gap in recaps:
        print(f"  {w}: {fb} -> {rb} ({gap:.1f}s)")
    motifs = {w: len(rs) for w, rs in paid.items() if len(rs) >= 2}
    print(f"\nmotif terms (paid off >=2 times): {len(motifs)} {sorted(motifs.items(), key=lambda kv: -kv[1])[:12]}")

if __name__ == "__main__":
    main()
