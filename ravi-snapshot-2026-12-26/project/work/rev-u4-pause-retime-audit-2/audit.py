#!/usr/bin/env python3
"""U4-PAUSE-RETIME-AUDIT-2: redo of U4-PAUSE-RETIME-AUDIT.

Review shortcut (REV-U4-PAUSE-RETIME-AUDIT, Dec 26 2026): round 1
classified intra-beat gaps with a 0.40 s duration floor, so short
sentence pauses (0.37-0.39 s, beats with no comma) were labelled
phrase/unjudged and the census + consumer counts were wrong.

Redo: classify_intra() maps each intra-beat gap to a punctuation
boundary of the locked beat text by ORDER and POSITION (monotonic
assignment minimising |gap-mid fraction of the beat speech span -
boundary char fraction|). Phrase only at a comma/clause boundary, or
an unmatched hesitation gap with no boundary left (named as such).
Duration never decides the kind. Known-bad plants go through
classify+judge together, including a planted 0.37 s sentence pause
in a no-comma beat.

Primary sources, re-derived, nothing copied from a report:
- unit4-ravi-v2/work/audio/u4-v2-voice.wav (65.4 s = 1962 f, voice only)
- unit4-ravi-v2/work/audio/u4-v2.json (beat take onsets, retime edits)
- beat texts: cut17-prep Transcript.md B036-B048 (locked lines)
- reference: locked Unit 3 takes (unit3-build/audio/u3-gen.json take list)
Bounds (section_zero_standards, Hadi Dec 24 12:40): sentence 0.7-0.95 s,
idea/section 1.1-1.5 s, rhetorical question ~1.6 s, never above bound.
Phrase (comma/clause) pauses have no researched bound in the standard:
named, unjudged.
"""
import csv, json, os, re, sys, wave
from collections import Counter
import numpy as np

PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
OUT = os.path.dirname(os.path.abspath(__file__))
BOUNDS = {"sentence": (0.7, 0.95), "idea": (1.1, 1.5), "rhetorical": (None, 1.6)}
KINDS = ("sentence", "idea", "rhetorical", "phrase")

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

def gaps(path, min_gap=0.20, threshold=0.03):
    """Silence gaps >= min_gap s between speech, 10 ms RMS hops.
    Threshold is a fraction of peak hop RMS (clean voice, no music)."""
    sr, v = load_mono(path)
    hop = sr // 100
    m = len(v) // hop
    rms = np.sqrt((v[:m * hop].reshape(m, hop) ** 2).mean(axis=1))
    speech = rms > rms.max() * threshold
    out = []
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
    if kind not in KINDS:
        raise ValueError(f"unknown pause kind {kind!r}: expected one of {KINDS}")
    if kind == "phrase":
        return "UNJUDGED-phrase"
    lo, hi = BOUNDS[kind]
    if dur > hi + 0.005:
        return "OVER"
    if lo is not None and dur < lo - 0.005:
        return "UNDER"
    return "OK"

def boundaries(text):
    """Internal punctuation boundaries of a beat text, in order.
    (char_index, char, kind): ',' ';' ':' -> phrase, '?' -> rhetorical,
    '.' '!' -> sentence. The final terminator is the beat boundary,
    not an intra-beat boundary."""
    out = []
    for m in re.finditer(r"[,;:?!.]", text):
        if m.start() >= len(text) - 1:
            continue
        ch = m.group()
        kind = ("phrase" if ch in ",;:" else
                "rhetorical" if ch == "?" else "sentence")
        out.append((m.start(), ch, kind))
    return out

def classify_intra(text, beat_gaps, span):
    """Classify intra-beat gaps by boundary order/position, never duration.

    beat_gaps: [(start_s, end_s)] in time order; span: (speech_start_s,
    speech_end_s) of the beat. Returns [(kind, basis)] per gap.
    Monotonic assignment of gaps to boundaries minimising total
    |gap-mid fraction - boundary char fraction|; a gap left unmatched
    (more gaps than boundaries, or none) is a hesitation phrase, named.
    """
    bounds = boundaries(text)
    s0, s1 = span
    if s1 <= s0:
        raise ValueError(f"beat span {span} is empty")
    frac = [((a + b) / 2 - s0) / (s1 - s0) for a, b in beat_gaps]
    bfrac = [i / len(text) for i, _, _ in bounds]
    # DP: assign each gap either to the next boundary in order or leave
    # it unmatched (hesitation), minimising total position distance.
    # Unmatched penalty 1.0 > any single match distance, so a boundary
    # is used whenever one remains in order.
    n, m = len(beat_gaps), len(bounds)
    INF = float("inf")
    # full DP over (gaps done, boundaries considered), three moves:
    # skip a boundary, leave a gap unmatched, match gap to boundary.
    dp = [[INF] * (m + 1) for _ in range(n + 1)]
    dp[0][0] = 0.0
    choice = {}
    for i in range(n + 1):
        for j in range(m + 1):
            if dp[i][j] == INF:
                continue
            if j < m and dp[i][j] < dp[i][j + 1]:  # boundary j unused
                dp[i][j + 1] = dp[i][j]
                choice[(i, j + 1)] = (i, j, "skip")
            if i < n:
                if dp[i][j] + 1.0 < dp[i + 1][j]:  # gap i unmatched
                    dp[i + 1][j] = dp[i][j] + 1.0
                    choice[(i + 1, j)] = (i, j, None)
                if j < m:
                    cost = dp[i][j] + abs(frac[i] - bfrac[j])
                    if cost < dp[i + 1][j + 1]:
                        dp[i + 1][j + 1] = cost
                        choice[(i + 1, j + 1)] = (i, j, j)
    assign = [None] * n
    i, j = n, m
    while (i, j) != (0, 0):
        pi, pj, act = choice[(i, j)]
        if isinstance(act, int):
            assign[pi] = act
        i, j = pi, pj
    out = []
    for gi, bj in enumerate(assign):
        if bj is None:
            out.append(("phrase",
                        f"unmatched hesitation gap at span frac {frac[gi]:.3f}, "
                        f"no punctuation boundary left"))
        else:
            ci, ch, kind = bounds[bj]
            out.append((kind,
                        f"boundary {ch!r} char {ci}/{len(text)} frac {bfrac[bj]:.3f}, "
                        f"gap mid frac {frac[gi]:.3f}"))
    return out

def classify_inter(text):
    """Beat-boundary pause: rhetorical after a question, else idea break."""
    return "rhetorical" if text.rstrip().endswith("?") else "idea"

def audit_u4():
    meta = json.load(open(f"{PROJ}/unit4-ravi-v2/work/audio/u4-v2.json"))
    onsets = {t["id"]: t["v2_frame"] / 30 for t in meta["takes"]}
    gs, first, last, total = gaps(f"{PROJ}/unit4-ravi-v2/work/audio/u4-v2-voice.wav")
    # pass 1: scope of each gap (inter = runs into the next beat onset)
    scoped = []
    for a, b in gs:
        beat = max((bid for bid, _, _ in BEATS if onsets[bid] <= a + 0.05),
                   key=lambda bid: onsets[bid])
        bi = [x[0] for x in BEATS].index(beat)
        nxt = BEATS[bi + 1][0] if bi + 1 < len(BEATS) else None
        inter = nxt is not None and b >= onsets[nxt] - 0.05
        scoped.append((a, b, beat, bi, nxt, inter))
    # beat speech spans: prev inter gap end (or first speech) to its
    # inter gap start (or last speech)
    span = {}
    for bid, _, _ in BEATS:
        starts = [b for a, b, bt, bi, nxt, inter in scoped
                  if inter and nxt == bid]
        ends = [a for a, b, bt, bi, nxt, inter in scoped
                if inter and bt == bid]
        span[bid] = (starts[0] if starts else first,
                     ends[0] if ends else last)
    # pass 2: classify intra gaps per beat together (order/position)
    intra_kind = {}
    for bid, text, _ in BEATS:
        bg = [(a, b) for a, b, bt, bi, nxt, inter in scoped
              if bt == bid and not inter]
        if bg:
            for (a, b), kb in zip(bg, classify_intra(text, bg, span[bid])):
                intra_kind[(a, b)] = kb
    rows = []
    for gi, (a, b, beat, bi, nxt, inter) in enumerate(scoped):
        text = BEATS[bi][1]
        if inter:
            kind = classify_inter(text)
            basis = f"beat boundary after {beat} ending {text.rstrip()[-1]!r}"
            where = f"{beat} -> {nxt}"
            words = f"...{text[-40:]} | {BEATS[bi + 1][1][:40]}..."
        else:
            kind, basis = intra_kind[(a, b)]
            where = beat
            words = text[:70]
        rows.append(dict(n=gi + 1, beat=beat, scope="inter" if inter else "intra",
                         where=where, start_s=round(a, 2), end_s=round(b, 2),
                         dur_s=round(b - a, 2), frame_start=round(a * 30),
                         kind=kind, verdict=judge(kind, b - a),
                         basis=basis, words=words))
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
    """Plants through classify+judge together (never judge with kind preset).

    Each case: (name, text, gaps, span, expected [(kind, verdict)]).
    Gaps are (start, end) seconds inside the beat span."""
    B = {bid: text for bid, text, _ in BEATS}
    cases = [
        # the round-1 miss: short sentence pauses, no-comma beat
        ("no-comma 3-sentence beat, gaps 0.46/0.37 (B037 live shape)",
         B["B037"], [(1.77, 2.23), (3.56, 3.93)], (0.0, 5.63),
         [("sentence", "UNDER"), ("sentence", "UNDER")]),
        ("planted sentence pause 2.00 s, no-comma beat",
         "First thing is said. Second thing follows.", [(1.0, 3.0)], (0.0, 4.0),
         [("sentence", "OVER")]),
        ("sentence pause 0.85 s control, no-comma beat",
         "First thing is said. Second thing follows.", [(1.0, 1.85)], (0.0, 3.0),
         [("sentence", "OK")]),
        # commas present but gaps sit at the sentence boundaries (B045 shape)
        ("comma+sentence beat, gaps at sentences 0.42/0.39 (B045 live shape)",
         B["B045"], [(1.85, 2.27), (3.52, 3.91)], (0.0, 5.38),
         [("sentence", "UNDER"), ("sentence", "UNDER")]),
        # sentence boundary then comma boundary, both gapped (B043 shape)
        ("sentence then comma boundaries, gaps 0.37/0.30",
         B["B043"], [(1.0, 1.37), (1.9, 2.2)], (0.0, 5.0),
         [("sentence", "UNDER"), ("phrase", "UNJUDGED-phrase")]),
        ("comma-only beat, gap 0.64 (B036 live shape)",
         B["B036"], [(0.88, 1.52)], (0.0, 2.64),
         [("phrase", "UNJUDGED-phrase")]),
        ("no-boundary beat, hesitation gap 0.31 (B048 live shape)",
         B["B048"], [(1.45, 1.76)], (0.0, 3.01),
         [("phrase", "UNJUDGED-phrase")]),
        ("question inside beat, gap 1.62 (B047 live shape)",
         B["B047"], [(1.06, 2.68)], (0.0, 5.67),
         [("rhetorical", "OVER")]),
        # extra gap beyond the boundaries: matched comma + hesitation
        ("one comma, two gaps: comma gap + extra hesitation",
         B["B036"], [(0.88, 1.52), (2.0, 2.3)], (0.0, 2.64),
         [("phrase", "UNJUDGED-phrase"), ("phrase", "UNJUDGED-phrase")]),
    ]
    ok = True
    for name, text, bg, span, want in cases:
        got = [(kind, judge(kind, b - a))
               for (kind, basis), (a, b) in zip(classify_intra(text, bg, span), bg)]
        good = got == want
        ok &= good
        print(f"KNOWN-BAD {name}: got {got} want {want} "
              f"{'ok' if good else 'MISMATCH'}")
    # inter-beat plants through classify_inter+judge
    for name, text, dur, want in [
            ("inter after question 2.20", B["B039"], 2.2, ("rhetorical", "OVER")),
            ("inter after question 1.60", B["B039"], 1.6, ("rhetorical", "OK")),
            ("inter idea 1.90", B["B036"], 1.9, ("idea", "OVER")),
            ("inter idea 1.30", B["B036"], 1.3, ("idea", "OK"))]:
        kind = classify_inter(text)
        got = (kind, judge(kind, dur))
        good = got == want
        ok &= good
        print(f"KNOWN-BAD {name}: got {got} want {want} "
              f"{'ok' if good else 'MISMATCH'}")
    # unseen kind spelling refused by name, not a KeyError crash
    try:
        judge("Sentence", 0.5)
        print("KNOWN-BAD unseen kind 'Sentence': accepted MISMATCH")
        ok = False
    except ValueError as e:
        print(f"KNOWN-BAD unseen kind 'Sentence': refused by name ({e}) ok")
    print("KNOWN-BAD", "PASS" if ok else "FAIL")
    return ok

if __name__ == "__main__":
    if "--known-bad" in sys.argv:
        sys.exit(0 if known_bad() else 1)
    if "--sensitivity" in sys.argv:
        for th in (0.015, 0.03, 0.06):
            gs, *_ = gaps(f"{PROJ}/unit4-ravi-v2/work/audio/u4-v2-voice.wav",
                          threshold=th)
            print(f"threshold {th}: gaps {len(gs)} durations "
                  f"{[round(b - a, 2) for a, b in gs]}")
        sys.exit(0)
    rows, first, last, total, meta = audit_u4()
    with open(f"{OUT}/pauses.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)
    print(f"voice span {first:.2f}-{last:.2f}s of {total:.2f}s "
          f"({round(total * 30)}f); gaps >= 0.20 s: {len(rows)}")
    for r in rows:
        print(f"{r['n']:2d} {r['where']:12s} {r['scope']:5s} f{r['frame_start']:4d} "
              f"{r['dur_s']:.2f}s {r['kind']:10s} {r['verdict']:14s} {r['basis']}")
    print("verdicts", dict(Counter(r["verdict"] for r in rows)))
    print("kinds", dict(Counter(r["kind"] for r in rows)))
    print("bounds sentence 0.7-0.95 idea 1.1-1.5 rhetorical 1.6")
    judged = [r for r in rows if r["verdict"] != "UNJUDGED-phrase"]
    print(f"judged {len(judged)} of {len(rows)}")
    intra_s = [r["dur_s"] for r in rows
               if r["scope"] == "intra" and r["kind"] == "sentence"]
    print(f"intra sentence durations {intra_s} min {min(intra_s)} "
          f"max {max(intra_s)} count {len(intra_s)}")
    inter_u = [r["dur_s"] for r in rows
               if r["scope"] == "inter" and r["verdict"] == "UNDER"]
    print(f"inter UNDER durations {inter_u} min {min(inter_u)} "
          f"max {max(inter_u)} count {len(inter_u)}")
    print("retime edits", meta["pauses_original_numbering"], meta["new_pauses"])
    ref = audit_u3_reference()
    for r in ref:
        print(f"U3-REF {r['where']:14s} {r['dur_s']:.2f}s {r['kind']:10s} {r['verdict']}")
    print("U3-REF verdicts", dict(Counter(r["verdict"] for r in ref)))
    print(f"U3-REF rows {len(ref)}")
