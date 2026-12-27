#!/usr/bin/env python3
"""U4-PAUSE-RETIME-AUDIT: every Unit 4 narration pause vs researched bounds.

Primary sources, re-derived, nothing copied from a report:
- unit4-ravi-v2/work/audio/u4-v2-voice.wav (65.4 s = 1962 f, voice only)
- unit4-ravi-v2/work/audio/u4-v2.json (beat take onsets, retime edits)
- beat texts: cut17-prep Transcript.md B036-B048 (locked lines)
- reference: locked Unit 3 takes (unit3-build/audio/u3-gen.json take list)
Bounds (section_zero_standards, Hadi Dec 24 12:40): sentence 0.7-0.95 s,
idea/section 1.1-1.5 s, rhetorical question ~1.6 s, never above bound.
Phrase (comma) pauses have no researched bound in the standard: named, unjudged.
"""
import csv, json, os, re, sys, wave
import numpy as np

PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
OUT = os.path.dirname(os.path.abspath(__file__))
BOUNDS = {"sentence": (0.7, 0.95), "idea": (1.1, 1.5), "rhetorical": (None, 1.6)}

BEATS = [  # id, locked text (Transcript.md), chunk
    ("B036", "We need a third number, pointing straight up from the tray.", "C1"),
    ("B037", "Let this grid mark a reference speed. The speedboat points above it. The slower houseboat points below.", "C1"),
    ("B038", "Watch the speedboat rise. Its mark on the tray stays put. Speed changes without touching size or history.", "C1"),
    ("B039", "What would our map look like if we gave every vessel a number for speed?", "C1"),
    ("B040", "Let's keep a picture of this pattern, too.", "C2"),
    ("B041", "Which two arrows still point almost the same way?", "C2"),
    ("B042", "Look at the houseboat and the cutter.", "C2"),
    ("B043", "This cutter patrols the coast. On our map, it comes close to the houseboat in size, history, and speed.", "C2"),
    ("B044", "But the houseboat was designed to be a home. Where does that purpose show up?", "C2"),
    ("B045", "Move it this way, and its size changes. This way changes its history. Lift it, and its speed changes.", "C3"),
    ("B046", "To give purpose a direction of its own, we'd need a fourth number.", "C3"),
    ("B047", "Where could its arrow go? There's no direction left in this room that's perpendicular to all three.", "C3"),
    ("B048", "Let's step inside the computer and look at our map another way.", "C3"),
]
U3_ENDS = {  # prev beat -> ends with question? (Transcript.md B021-B035)
    "B021": ".", "B022": "?", "B023": ".", "B024": "?", "B025": ".",
    "B026": ".", "B027": ".", "B028": "?", "B029": ".", "B030": ".",
    "B031": ".", "B032": ".", "B033": "?", "B034": "?", "B035": ".",
}

def load_mono(path):
    w = wave.open(path)
    sr, ch, sw, n = w.getframerate(), w.getnchannels(), w.getsampwidth(), w.getnframes()
    raw = w.readframes(n)
    if sw == 3:
        a = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 3)
        v = (a[:, 0].astype(np.int32) | (a[:, 1].astype(np.int32) << 8)
             | (a[:, 2].astype(np.int32) << 16))
        v = np.where(v >= 1 << 23, v - (1 << 24), v).astype(np.float64) / (1 << 23)
    elif sw == 2:
        v = np.frombuffer(raw, dtype="<i2").astype(np.float64) / 32768.0
    else:
        raise ValueError(f"{path}: sampwidth {sw} not handled")
    if ch > 1:
        v = v.reshape(-1, ch).mean(axis=1)
    return sr, v

def gaps(path, min_gap=0.20):
    """Silence gaps >= min_gap s between speech, 10 ms RMS hops.
    Threshold 3% of peak hop RMS (clean voice track, no music)."""
    sr, v = load_mono(path)
    hop = sr // 100
    m = len(v) // hop
    rms = np.sqrt((v[:m * hop].reshape(m, hop) ** 2).mean(axis=1))
    speech = rms > rms.max() * 0.03
    out, i = [], 0
    idx = np.flatnonzero(speech)
    first, last = idx[0], idx[-1]
    i = first
    while i <= last:
        if not speech[i]:
            j = i
            while j <= last and not speech[j]:
                j += 1
            if (j - i) / 100 >= min_gap:
                out.append((i / 100, j / 100))
            i = j
        else:
            i += 1
    return out, first / 100, (last + 1) / 100, len(v) / sr

def judge(kind, dur):
    if kind == "phrase":
        return "UNJUDGED-phrase"
    lo, hi = BOUNDS[kind]
    if dur > hi + 0.005:
        return "OVER"
    if lo is not None and dur < lo - 0.005:
        return "UNDER"
    return "OK"

def sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.?!])\s+", text) if s.strip()]

def audit_u4():
    meta = json.load(open(f"{PROJ}/unit4-ravi-v2/work/audio/u4-v2.json"))
    onsets = {t["id"]: t["v2_frame"] / 30 for t in meta["takes"]}
    gs, first, last, total = gaps(f"{PROJ}/unit4-ravi-v2/work/audio/u4-v2-voice.wav")
    rows = []
    for gi, (a, b) in enumerate(gs):
        # beat containing gap start (last onset <= a+0.05)
        beat = max((bid for bid, _, _ in BEATS if onsets[bid] <= a + 0.05),
                   key=lambda bid: onsets[bid])
        bi = [x[0] for x in BEATS].index(beat)
        nxt = BEATS[bi + 1][0] if bi + 1 < len(BEATS) else None
        inter = nxt is not None and b >= onsets[nxt] - 0.05
        text = BEATS[bi][1]
        if inter:
            if text.rstrip().endswith("?"):
                kind = "rhetorical"
            elif BEATS[bi + 1][2] != BEATS[bi][2]:
                kind = "idea"
            else:
                kind = "idea"  # beat boundary = idea break (U3 reference)
            where = f"{beat} -> {nxt}"
            words = f"...{text[-40:]} | {BEATS[bi+1][1][:40]}..."
        else:
            # intra-beat: k-th gap in this beat -> k-th boundary if counts allow
            prior = [r for r in rows if r["beat"] == beat and r["scope"] == "intra"]
            sents = sentences(text)
            k = len(prior)
            if k < len(sents) - 1 and (b - a) >= 0.40:
                kind = "rhetorical" if sents[k].endswith("?") else "sentence"
                words = f"...{sents[k][-40:]} | {sents[k+1][:40]}..."
            else:
                kind = "phrase"
                words = text[:70]
            where = beat
        rows.append(dict(n=gi + 1, beat=beat, scope="inter" if inter else "intra",
                         where=where, start_s=round(a, 2), end_s=round(b, 2),
                         dur_s=round(b - a, 2), frame_start=round(a * 30),
                         kind=kind, verdict=judge(kind, b - a), words=words))
    return rows, first, last, total, meta

def audit_u3_reference():
    """Inter-take pauses of the locked Unit 3 take set (intra-take not in set)."""
    meta = json.load(open(f"{PROJ}/unit3-build/audio/u3-gen.json"))
    rows, prev_end, prev_id = [], None, None
    for t in meta["takes"]:
        bid = os.path.basename(t["take"])[:-4]
        _, first, last, _ = gaps(t["take"], min_gap=10)  # span only
        start = t["new"] / 30
        if prev_end is not None and prev_id in U3_ENDS:
            dur = (start + first) - prev_end
            kind = "rhetorical" if U3_ENDS[prev_id] == "?" else "idea"
            rows.append(dict(where=f"{prev_id} -> {bid}", dur_s=round(dur, 2),
                             kind=kind, verdict=judge(kind, dur)))
        prev_end, prev_id = start + last, bid
    return rows

def known_bad():
    """Planted 2.0 s sentence pause must flag OVER; in-bound controls pass."""
    cases = [("sentence", 2.0, "OVER"), ("sentence", 0.85, "OK"),
             ("idea", 1.3, "OK"), ("idea", 1.9, "OVER"),
             ("rhetorical", 1.6, "OK"), ("rhetorical", 2.2, "OVER")]
    ok = all(judge(k, d) == want for k, d, want in cases)
    for k, d, want in cases:
        print(f"KNOWN-BAD plant {k} {d:.2f}s -> {judge(k, d)} (want {want})")
    print("KNOWN-BAD", "PASS" if ok else "FAIL")
    return ok

if __name__ == "__main__":
    if "--known-bad" in sys.argv:
        sys.exit(0 if known_bad() else 1)
    rows, first, last, total, meta = audit_u4()
    with open(f"{OUT}/pauses.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)
    print(f"voice span {first:.2f}-{last:.2f}s of {total:.2f}s "
          f"({round(total*30)}f); gaps>=0.20s: {len(rows)}")
    for r in rows:
        print(f"{r['n']:2d} {r['where']:12s} {r['scope']:5s} f{r['frame_start']:4d} "
              f"{r['dur_s']:.2f}s {r['kind']:10s} {r['verdict']:14s} {r['words']}")
    from collections import Counter
    print("verdicts", dict(Counter(r["verdict"] for r in rows)))
    print("kinds", dict(Counter(r["kind"] for r in rows)))
    print("retime edits", meta["pauses_original_numbering"], meta["new_pauses"])
    ref = audit_u3_reference()
    for r in ref:
        print(f"U3-REF {r['where']:14s} {r['dur_s']:.2f}s {r['kind']:10s} {r['verdict']}")
    print("U3-REF verdicts", dict(Counter(r["verdict"] for r in ref)))
