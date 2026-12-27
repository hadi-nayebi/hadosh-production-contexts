#!/usr/bin/env python3
"""U4-BEAT-TIMING-AUDIT (Dec 26 2026). Read-only prep.

Per beat B036-B048: frames allotted vs narration speech length, beat
share of the unit, and every timed visual event (entrance = drawn-state
off->on, exit = on->off, camera move segment) assigned to its beat and
to speech or pause. Named entrances are timed against the word that
names them: first drawn frame and settle frame (first frame basis
>= 95% of the drawn-span 95th-percentile basis) vs the naming word's
retime-mapped onset and end (next word onset). Verdicts are landing
classes, not invented bounds: LANDS-ON-WORD (settle inside the word),
LANDS-BEFORE-WORD, LATE-FINISH (settle after the word ends),
NONFINITE. Pause lengths themselves are out of scope (pause audit);
story-order earliness is the story audit's verdict, this audit prints
the offsets the GEN build must land or declare.

Sources, re-derived: unit4-ravi-v2/work/audio/u4-v2.json (beat frames,
retime edits), u4-v2-voice.wav (speech hops, 10 ms RMS > 3% of peak,
same basis as the voice-placement audit), Guide/Words.csv + Cues.csv
(word onsets, beat rows), unit4-build/dump v3 (drawn = pres>0, finite
basis > 1e-3; camera matrices). Reference: locked Unit 3 GEN beats
(unit3-build/audio/u3-gen.json + take wavs) through the same beat
judge; named-event judge reference scope is the synthetic control in
--known-bad (no Unit 3 named-object table is re-derived here).
"""
import csv, json, math, os, re, sys, wave
from collections import Counter
import numpy as np

PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
OUT = os.path.dirname(os.path.abspath(__file__))
FPS = 30
EXPECTED = [f"B{36+i:03d}" for i in range(13)]
BEAT_RE = re.compile(r"^B0(3[6-9]|4[0-8])$")
LOOSE = re.compile(r"beat|cue|entrance|exit|event|camera|move", re.I)

# Named entrances: (object, beat, naming word). Object names exact;
# a missing/renamed object refuses by name in run_u4, never skipped.
NAMED = [
    ("B036 | Speed axis", "B036", "pointing"),
    ("B037 | Parallel to size", "B037", "grid"),
    ("B037 | Lift houseboat", "B037", "houseboat"),
    ("Photo | rim", "B040", "picture"),
    ("Fleet | Cutter", "B043", "cutter"),
    ("B045 | Highlight", "B045", "size"),
    ("B045 | Highlight.001", "B045", "history"),
    ("B045 | Highlight.002", "B045", "speed"),
    ("B046 | FOURTH underline", "B046", "fourth"),
    ("Trial | Segment.006", "B047", "arrow"),
    ("B048 | Phosphor", "B048", "computer"),
]

def classify(name, unit=4):
    """Exact beat ids in Unit 4 and exact event kinds judged; loose
    spellings near-miss named, never silently judged."""
    if isinstance(name, str) and BEAT_RE.match(name) and unit == 4:
        return "beat"
    if name in ("entrance", "exit", "camera-segment"):
        return "event"
    if isinstance(name, str) and (LOOSE.search(name)
                                 or re.match(r"(?i)b0\d\d(\.1)?$", name)):
        return "near-miss"
    return "other"

def judge_beat(allotted, onset_off, end_margin, words):
    for x in (allotted, onset_off, end_margin, words):
        if x is None or isinstance(x, bool) or not math.isfinite(x):
            return "NONFINITE"
    if words <= 0 or allotted <= 0:
        return "NO-SPEECH"
    if onset_off < 0 or end_margin < 0:
        return "SPEECH-OVERRUN"
    return "PASS"

def judge_named(first, settle, word_onset, word_end):
    for x in (first, settle, word_onset, word_end):
        if x is None or isinstance(x, bool) or not math.isfinite(x):
            return "NONFINITE"
    if settle < first or word_end <= word_onset:
        return "NONFINITE"
    if settle > word_end:
        return "LATE-FINISH"
    if settle < word_onset:
        return "LANDS-BEFORE-WORD"
    return "LANDS-ON-WORD"

def load_mono(path):
    w = wave.open(path)
    sr, ch, sw, n = w.getframerate(), w.getnchannels(), w.getsampwidth(), w.getnframes()
    raw = w.readframes(n)
    if sw == 2:
        v = np.frombuffer(raw, dtype="<i2").astype(np.float64).reshape(-1, ch) / 32768.0
    elif sw == 4:
        v = np.frombuffer(raw, dtype="<f4").astype(np.float64).reshape(-1, ch)
    elif sw == 3:
        a = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 3 * ch)
        v = np.zeros((len(a), ch))
        for c in range(ch):
            x = (a[:, 3*c].astype(np.int32) | (a[:, 3*c+1].astype(np.int32) << 8)
                 | (a[:, 3*c+2].astype(np.int32) << 16))
            v[:, c] = np.where(x >= 1 << 23, x - (1 << 24), x)
        v = v / (1 << 23)
    else:
        raise ValueError(f"{path}: sampwidth {sw} not handled")
    return sr, v.mean(axis=1)

def speech_hops(path, threshold=0.03):
    sr, v = load_mono(path)
    hop = sr // 100
    m = len(v) // hop
    rms = np.sqrt((v[:m * hop].reshape(m, hop) ** 2).mean(axis=1))
    return rms > rms.max() * threshold

def beat_rows_u4():
    meta = json.load(open(f"{PROJ}/unit4-ravi-v2/work/audio/u4-v2.json"))
    speech = speech_hops(f"{PROJ}/unit4-ravi-v2/work/audio/u4-v2-voice.wav")
    words_rows = [r for r in csv.DictReader(open(
        f"{PROJ}/unit4-ravi-v2/work/project/Guide/Words.csv",
        encoding="utf-8-sig")) if r["Unit"] == "4"]
    wcount = Counter(r["Cue"] for r in words_rows)
    rows = []
    takes = meta["takes"]
    for i, t in enumerate(takes):
        beat_f = t["v2_frame"]
        next_f = takes[i + 1]["v2_frame"] if i + 1 < len(takes) else meta["frames"] + 1
        a = int(round((beat_f - 1) / FPS * 100))
        b = int(round((next_f - 1) / FPS * 100))
        idx = np.flatnonzero(speech[a:b])
        onset_f = 1 + (a + idx[0]) / 100 * FPS if len(idx) else float(beat_f)
        end_f = 1 + (a + idx[-1] + 1) / 100 * FPS if len(idx) else float(beat_f)
        allotted = next_f - beat_f
        speech_f = end_f - onset_f
        rows.append(dict(
            beat=t["id"], role=classify(t["id"]), beat_f=beat_f, next_f=next_f,
            allotted=allotted, words=wcount[t["id"]],
            onset_f=round(onset_f, 2), end_f=round(end_f, 2),
            onset_off=round(onset_f - beat_f, 2),
            end_margin=round(next_f - end_f, 2),
            speech_f=round(speech_f, 2),
            pause_f=round(allotted - speech_f, 2),
            share_pct=round(100.0 * allotted / meta["frames"], 2),
            verdict=judge_beat(allotted, onset_f - beat_f,
                               next_f - end_f, wcount[t["id"]])))
    return rows, meta

def load_dump():
    m = json.load(open(f"{PROJ}/unit4-build/dump/v3.json"))
    nf, nk = m["shapes"]["pres.u8"]
    mw = np.memmap(f"{PROJ}/unit4-build/dump/v3.mw.f32", dtype="<f4",
                   mode="r").reshape(nf, nk, 3, 4)
    pres = np.memmap(f"{PROJ}/unit4-build/dump/v3.pres.u8", dtype="u1",
                     mode="r").reshape(nf, nk)
    basis = np.linalg.norm(np.asarray(mw[:, :, :, :3], dtype=np.float64),
                           axis=3).max(axis=2)
    drawn = (pres > 0) & (basis > 1e-3) & np.isfinite(basis)
    return m, mw, basis, drawn

def events_u4(beats):
    m, mw, basis, drawn = load_dump()
    keys = m["keys"]
    spans = [(r["beat"], r["beat_f"], r["next_f"], r["onset_f"], r["end_f"])
             for r in beats]
    def place(frame):
        for bid, bf, nf_, on, en in spans:
            if bf <= frame < nf_:
                return bid, ("speech" if on <= frame < en else "pause")
        return "outside", "outside"
    events = []
    ent = np.argwhere((~drawn[:-1]) & drawn[1:])
    for f, k in ent:
        frame = int(f + 2)  # first drawn frame (1-based)
        bid, when = place(frame)
        events.append(dict(kind="entrance", role=classify("entrance"),
                           object=keys[k], frame=frame, beat=bid, when=when))
    ex = np.argwhere(drawn[:-1] & (~drawn[1:]))
    for f, k in ex:
        frame = int(f + 1)  # last drawn frame
        bid, when = place(frame)
        events.append(dict(kind="exit", role=classify("exit"),
                           object=keys[k], frame=frame, beat=bid, when=when))
    ck = keys.index(m["camera_key"])
    pos = np.asarray(mw[:, ck, :, 3], dtype=np.float64)
    vel = np.linalg.norm(np.diff(pos, axis=0), axis=1)
    moving = vel > 1e-4
    i = 0
    while i < len(moving):
        if moving[i]:
            j = i
            while j + 1 < len(moving) and moving[j + 1]:
                j += 1
            frame = i + 2
            bid, when = place(frame)
            events.append(dict(kind="camera-segment",
                               role=classify("camera-segment"),
                               object=m["camera_key"], frame=frame,
                               end_frame=j + 2, beat=bid, when=when))
            i = j + 1
        else:
            i += 1
    events.sort(key=lambda e: (e["frame"], e["kind"], e["object"]))
    return events, m, basis, drawn

def named_rows(basis, drawn, keys):
    meta = json.load(open(f"{PROJ}/unit4-ravi-v2/work/audio/u4-v2.json"))
    edits = [tuple(x) for x in meta["pauses_original_numbering"]]
    def newf(f):
        return f + sum(d for ef, d in edits if ef < f)
    words = [r for r in csv.DictReader(open(
        f"{PROJ}/unit4-ravi-v2/work/project/Guide/Words.csv",
        encoding="utf-8-sig")) if r["Unit"] == "4"]
    rows = []
    for obj, beat, word in NAMED:
        if obj not in keys:
            raise SystemExit(f"named object missing from dump: {obj}")
        wi = [i for i, r in enumerate(words)
              if r["Cue"] == beat
              and r["Word"].lower().strip(".,?") == word]
        if len(wi) != 1:
            raise SystemExit(f"naming word {beat}/{word} occurrences {len(wi)}")
        i = wi[0]
        onset = newf(int(words[i]["Local frame"]))
        end = newf(int(words[i + 1]["Local frame"])) if i + 1 < len(words) else onset + 1
        k = keys.index(obj)
        d = np.flatnonzero(drawn[:, k])
        if not len(d):
            raise SystemExit(f"named object never drawn: {obj}")
        settled = float(np.percentile(basis[d, k], 95))
        grow = [int(f + 1) for f in d if basis[f, k] >= 0.95 * settled]
        first, settle = int(d[0] + 1), grow[0]
        rows.append(dict(object=obj, beat=beat, word=word, first=first,
                         settle=settle, word_onset=onset, word_end=end,
                         first_off=first - onset, settle_off=settle - onset,
                         verdict=judge_named(first, settle, onset, end)))
    return rows

def reference_u3():
    meta = json.load(open(f"{PROJ}/unit3-build/audio/u3-gen.json"))
    rows = []
    for i, t in enumerate(meta["takes"]):
        bid = os.path.basename(t["take"])[:-4]
        speech = speech_hops(t["take"])
        idx = np.flatnonzero(speech)
        onset_f = t["new"] + idx[0] / 100 * FPS
        end_f = t["new"] + (idx[-1] + 1) / 100 * FPS
        next_f = (meta["takes"][i + 1]["new"] if i + 1 < len(meta["takes"])
                  else meta["frames"] + 1)
        rows.append(dict(beat=bid, allotted=next_f - t["new"],
                         onset_off=round(onset_f - t["new"], 2),
                         end_margin=round(next_f - end_f, 2),
                         verdict=judge_beat(next_f - t["new"],
                                            onset_f - t["new"],
                                            next_f - end_f, 1)))
    return rows

def known_bad():
    cases = [
        # (name, member, judge args, want)
        ("entrance finishes after naming word", "entrance",
         ("named", 700, 730, 708, 717), "LATE-FINISH"),
        ("entrance lands on naming word", "entrance",
         ("named", 700, 712, 708, 717), "LANDS-ON-WORD"),
        ("entrance settled long before word", "entrance",
         ("named", 600, 620, 708, 717), "LANDS-BEFORE-WORD"),
        ("named NaN settle", "entrance",
         ("named", 700, float("nan"), 708, 717), "NONFINITE"),
        ("named bool settle", "entrance",
         ("named", 700, True, 708, 717), "NONFINITE"),
        ("named settle before first", "entrance",
         ("named", 720, 710, 708, 717), "NONFINITE"),
        ("beat speech overruns", "B040",
         ("beat", 83, 2.3, -4.0, 8), "SPEECH-OVERRUN"),
        ("beat speech early", "B040",
         ("beat", 83, -2.0, 30.0, 8), "SPEECH-OVERRUN"),
        ("beat silent", "B040", ("beat", 83, 0.0, 83.0, 0), "NO-SPEECH"),
        ("beat NaN margin", "B040",
         ("beat", 83, 2.3, float("inf"), 8), "NONFINITE"),
        ("beat control", "B040", ("beat", 83, 2.3, 31.8, 8), "PASS"),
        ("lowercase beat id", "b040", ("beat", 83, 2.3, 31.8, 8), "near-miss"),
        ("duplicate unit3 beat", "B036", ("beat", 83, 2.3, 31.8, 8), "near-miss"),
        ("synonym event kind", "entrance-event",
         ("named", 700, 712, 708, 717), "near-miss"),
        ("synonym camera kind", "camera-move",
         ("named", 700, 712, 708, 717), "near-miss"),
    ]
    ok = True
    for name, member, args, want in cases:
        role = classify(member, unit=3 if name == "duplicate unit3 beat" else 4)
        if role == "near-miss":
            got = "near-miss"
        elif args[0] == "named":
            got = judge_named(*args[1:])
        else:
            got = judge_beat(*args[1:])
        print(f"plant {name}: role {role} verdict {got} want {want} "
              f"{'OK' if got == want else 'WRONG'}")
        ok = ok and got == want
    ref = reference_u3()
    print(f"U3-REF beats {len(ref)} verdicts "
          f"{dict(sorted(Counter(r['verdict'] for r in ref).items()))} "
          f"allotted min {min(r['allotted'] for r in ref)} "
          f"max {max(r['allotted'] for r in ref)} "
          f"end_margin min {min(r['end_margin'] for r in ref)}")
    for r in ref:
        print(f"U3-REF {r['beat']} allotted {r['allotted']} "
              f"onset_off {r['onset_off']} end_margin {r['end_margin']} "
              f"{r['verdict']}")
    ok = ok and all(r["verdict"] == "PASS" for r in ref)
    print("KNOWN-BAD", "PASS" if ok else "FAIL")
    return ok

def run_u4():
    beats, meta = beat_rows_u4()
    events, m, basis, drawn = events_u4(beats)
    named = named_rows(basis, drawn, m["keys"])
    # beat census: Unit 4 cue rows judged + Unit 3 duplicate rows named
    cues = list(csv.DictReader(open(
        f"{PROJ}/unit4-ravi-v2/work/project/Guide/Cues.csv",
        encoding="utf-8-sig")))
    cue_u4 = [r for r in cues if r["Unit"] == "4"]
    dup = [r for r in cues if r["Unit"] == "3"
           and r["Cue"] in ("B036", "B035.1")]
    print(f"unit frames {meta['frames']} beats {len(beats)}")
    for r in beats:
        print(f"{r['beat']} allotted {r['allotted']} share {r['share_pct']}% "
              f"words {r['words']} speech_f {r['speech_f']} "
              f"pause_f {r['pause_f']} onset_off {r['onset_off']} "
              f"end_margin {r['end_margin']} {r['verdict']}")
    print(f"beat verdicts {dict(sorted(Counter(r['verdict'] for r in beats).items()))}")
    print(f"allotted sum {sum(r['allotted'] for r in beats)} "
          f"speech_f sum {round(sum(r['speech_f'] for r in beats), 2)} "
          f"pause_f sum {round(sum(r['pause_f'] for r in beats), 2)} "
          f"words sum {sum(r['words'] for r in beats)}")
    print(f"share_pct sum {round(sum(r['share_pct'] for r in beats), 2)} "
          f"largest beat {max(beats, key=lambda r: r['allotted'])['beat']} "
          f"{max(r['allotted'] for r in beats)} "
          f"smallest beat {min(beats, key=lambda r: r['allotted'])['beat']} "
          f"{min(r['allotted'] for r in beats)}")
    heavy = [r["beat"] for r in beats if r["pause_f"] > r["speech_f"]]
    print(f"pause-heavy beats (pause_f > speech_f) {len(heavy)} {heavy}")
    print(f"census beats source_count {len(cue_u4) + len(dup)} "
          f"judged_count {len(beats)} named_unjudged_count {len(dup)} "
          f"near-miss {[r['Cue'] for r in dup]}")
    kinds = Counter(e["kind"] for e in events)
    whens = Counter(e["when"] for e in events)
    print(f"events total {len(events)} kinds {dict(sorted(kinds.items()))} "
          f"when {dict(sorted(whens.items()))}")
    for kind in sorted(kinds):
        sub = [e for e in events if e["kind"] == kind]
        print(f"events {kind} {len(sub)} "
              f"speech {sum(1 for e in sub if e['when'] == 'speech')} "
              f"pause {sum(1 for e in sub if e['when'] == 'pause')}")
    for r in beats:
        sub = [e for e in events if e["beat"] == r["beat"]]
        print(f"beat-events {r['beat']} total {len(sub)} "
              f"entrance {sum(1 for e in sub if e['kind'] == 'entrance')} "
              f"exit {sum(1 for e in sub if e['kind'] == 'exit')} "
              f"camera {sum(1 for e in sub if e['kind'] == 'camera-segment')} "
              f"speech {sum(1 for e in sub if e['when'] == 'speech')} "
              f"pause {sum(1 for e in sub if e['when'] == 'pause')}")
    outside = [e for e in events if e["beat"] == "outside"]
    print(f"events outside beats {len(outside)}")
    print(f"census events source_count {len(events)} "
          f"judged_count {len(events) - len(outside)} "
          f"named_unjudged_count {len(outside)}")
    for r in named:
        print(f"named {r['object']} beat {r['beat']} word {r['word']} "
              f"first {r['first']} settle {r['settle']} "
              f"word_onset {r['word_onset']} word_end {r['word_end']} "
              f"first_off {r['first_off']} settle_off {r['settle_off']} "
              f"{r['verdict']}")
    print(f"named verdicts "
          f"{dict(sorted(Counter(r['verdict'] for r in named).items()))} "
          f"named rows {len(named)}")
    with open(os.path.join(OUT, "beats.csv"), "w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(beats[0].keys()))
        wr.writeheader(); wr.writerows(beats)
    with open(os.path.join(OUT, "events.csv"), "w", newline="") as fh:
        fields = ["kind", "role", "object", "frame", "end_frame", "beat", "when"]
        wr = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
        wr.writeheader(); wr.writerows(events)
    with open(os.path.join(OUT, "named.csv"), "w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(named[0].keys()))
        wr.writeheader(); wr.writerows(named)
    print(f"beats.csv rows {len(beats)} events.csv rows {len(events)} "
          f"named.csv rows {len(named)}")

if __name__ == "__main__":
    if "--known-bad" in sys.argv:
        sys.exit(0 if known_bad() else 1)
    run_u4()
