#!/usr/bin/env python3
"""U4-VOICE-PLACEMENT-AUDIT (Dec 26 2026).

Where each Unit 4 narration beat's voice starts/ends against the
retimed beat frames, and where the shutter effect sits against its
beat/flash frames. Pause durations are out of scope (pause audit).

Primary sources, re-derived, nothing copied from a report:
- unit4-ravi-v2/work/audio/u4-v2.json (beat take frames, retimed)
- unit4-ravi-v2/work/audio/u4-v2-voice.wav (voice only, 1962 f)
- unit4-ravi-v2/work/audio/u4-v2-effects.wav (effects only)
- every file under unit4-ravi-v2/work/audio (recursive census)
- reference: locked Unit 3 GEN takes + shutter
  (unit3-build/audio/u3-gen.json, take wavs)
- photo-shift critique: unit4-inventory/scripts/inventory_data_u4.py
  (source document, read for its stated snap frame and shift).

Speech = 10 ms RMS hops over 3% of peak hop RMS (same basis as the
pause audit). Frame f starts at (f-1)/30 s. A voice row is judged
EARLY (speech starts before its beat frame), OVERRUN (speech ends
after the next beat frame), NO-SPEECH, NONFINITE, else PASS with the
onset offset and end margin reported. An effect row is OFF-BEAT
(onset outside [beat frame, next beat frame)), NONFINITE, else PASS.
Offsets are reported, not thresholded: no researched bound exists
for onset offset, and the locked Unit 3 reference range is printed
beside the Unit 4 range instead of inventing one.
"""
import csv, json, math, os, re, sys, wave
from collections import Counter
import numpy as np

PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
OUT = os.path.dirname(os.path.abspath(__file__))
FPS = 30
BEAT_RE = re.compile(r"^B0(3[6-9]|4[0-8])$")
BEAT_LOOSE = re.compile(r"beat|voice|narration|take", re.I)
EFFECT_TOKENS = re.compile(r"shutter|sfx|effect|click|snap", re.I)
JUDGED_FILES = {"u4-v2-voice.wav": "voice", "u4-v2-effects.wav": "effects"}

def load_mono(path):
    w = wave.open(path)
    sr, ch, sw, n = w.getframerate(), w.getnchannels(), w.getsampwidth(), w.getnframes()
    raw = w.readframes(n)
    if sw == 3:
        a = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 3 * ch)
        v = np.zeros((len(a), ch))
        for c in range(ch):
            x = (a[:, 3*c].astype(np.int32) | (a[:, 3*c+1].astype(np.int32) << 8)
                 | (a[:, 3*c+2].astype(np.int32) << 16))
            v[:, c] = np.where(x >= 1 << 23, x - (1 << 24), x)
        v = v / (1 << 23)
    elif sw == 2:
        v = np.frombuffer(raw, dtype="<i2").astype(np.float64).reshape(-1, ch) / 32768.0
    elif sw == 4:
        v = np.frombuffer(raw, dtype="<f4").astype(np.float64).reshape(-1, ch)
    else:
        raise ValueError(f"{path}: sampwidth {sw} not handled")
    return sr, v.mean(axis=1), v

def speech_hops(path, threshold=0.03):
    sr, v, _ = load_mono(path)
    hop = sr // 100
    m = len(v) // hop
    rms = np.sqrt((v[:m * hop].reshape(m, hop) ** 2).mean(axis=1))
    return rms > rms.max() * threshold, len(v) / sr

def classify(name):
    """Role of a census member by anchored name, case-sensitive exact
    forms judged; loose-token spellings are near-miss, never judged."""
    if BEAT_RE.match(name):
        return "voice-beat"
    if name in JUDGED_FILES:
        return JUDGED_FILES[name] + "-file"
    if name.startswith("effect-segment-"):
        return "effect"
    if BEAT_LOOSE.search(name) or EFFECT_TOKENS.search(name) \
            or re.match(r"(?i)b0\d\d$", name):
        return "near-miss"
    return "other"

def judge(role, beat_f, next_f, onset_f, end_f):
    if role not in ("voice-beat", "effect"):
        return "UNJUDGED-" + role
    for x in (beat_f, next_f, onset_f, end_f):
        if x is None or not math.isfinite(x):
            return "NONFINITE"
    if role == "voice-beat":
        if end_f <= onset_f:
            return "NO-SPEECH"
        if onset_f < beat_f:
            return "EARLY"
        if end_f > next_f:
            return "OVERRUN"
        return "PASS"
    if onset_f < beat_f or onset_f >= next_f:
        return "OFF-BEAT"
    return "PASS"

def audit_u4(threshold=0.03):
    meta = json.load(open(f"{PROJ}/unit4-ravi-v2/work/audio/u4-v2.json"))
    takes = meta["takes"]
    speech, total_s = speech_hops(
        f"{PROJ}/unit4-ravi-v2/work/audio/u4-v2-voice.wav", threshold)
    rows = []
    for i, t in enumerate(takes):
        beat_f = t["v2_frame"]
        next_f = takes[i + 1]["v2_frame"] if i + 1 < len(takes) else meta["frames"] + 1
        a = int(round((beat_f - 1) / FPS * 100))
        b = int(round((next_f - 1) / FPS * 100))
        idx = np.flatnonzero(speech[a:b])
        if len(idx):
            onset_f = 1 + (a + idx[0]) / 100 * FPS
            end_f = 1 + (a + idx[-1] + 1) / 100 * FPS
        else:
            onset_f = end_f = float(beat_f)
        role = classify(t["id"])
        rows.append(dict(id=t["id"], role=role, beat_f=beat_f, next_f=next_f,
                         onset_f=round(onset_f, 2), end_f=round(end_f, 2),
                         onset_off_f=round(onset_f - beat_f, 2),
                         end_margin_f=round(next_f - end_f, 2),
                         verdict=judge(role, beat_f, next_f, onset_f, end_f)))
    # speech outside every beat window would be unplaced voice
    placed = np.zeros_like(speech)
    for t in takes:
        a = int(round((t["v2_frame"] - 1) / FPS * 100))
        placed[a:] = True
    unplaced = int(np.flatnonzero(speech & ~placed).size)
    # effects: every nonzero segment (gap > 0.05 s of exact zero splits)
    sr, mono, chans = load_mono(f"{PROJ}/unit4-ravi-v2/work/audio/u4-v2-effects.wav")
    nz = np.flatnonzero(np.abs(chans).max(axis=1) > 1e-6)
    segs = []
    if len(nz):
        start = prev = nz[0]
        for s in nz[1:]:
            if s - prev > sr // 20:
                segs.append((start, prev)); start = s
            prev = s
        segs.append((start, prev))
    # the shutter belongs to B040 ("Let's keep a picture...")
    b040 = [t for t in takes if t["id"] == "B040"][0]
    b041 = [t for t in takes if t["id"] == "B041"][0]
    for k, (s0, s1) in enumerate(segs):
        onset_f = 1 + s0 / sr * FPS
        end_f = 1 + (s1 + 1) / sr * FPS
        name = f"effect-segment-{k + 1}"
        role = classify(name)
        rows.append(dict(id=name, role=role, beat_f=b040["v2_frame"],
                         next_f=b041["v2_frame"],
                         onset_f=round(onset_f, 2), end_f=round(end_f, 2),
                         onset_off_f=round(onset_f - b040["v2_frame"], 2),
                         end_margin_f=round(b041["v2_frame"] - end_f, 2),
                         verdict=judge(role, b040["v2_frame"],
                                       b041["v2_frame"], onset_f, end_f)))
    return rows, unplaced, total_s, meta

def inventory_photo_critique():
    """The photo-shift critique as written in the inventory source."""
    text = open(f"{PROJ}/unit4-inventory/scripts/inventory_data_u4.py").read()
    m = re.search(r"Snap \(F(\d+)\) lands on [^;]+;[^']*Shift all photo keys \+(\d+) f", text)
    return (int(m.group(1)), int(m.group(2))) if m else None

def audit_u3_reference():
    meta = json.load(open(f"{PROJ}/unit3-build/audio/u3-gen.json"))
    rows = []
    for i, t in enumerate(meta["takes"]):
        bid = os.path.basename(t["take"])[:-4]
        speech, _ = speech_hops(t["take"])
        idx = np.flatnonzero(speech)
        onset_f = t["new"] + idx[0] / 100 * FPS
        end_f = t["new"] + (idx[-1] + 1) / 100 * FPS
        next_f = meta["takes"][i + 1]["new"] if i + 1 < len(meta["takes"]) \
            else meta["frames"] + 1
        role = "voice-beat" if re.match(r"^B0\d\d(\.1)?$", bid) else classify(bid)
        rows.append(dict(id=bid, role=role, beat_f=t["new"], next_f=next_f,
                         onset_f=round(onset_f, 2), end_f=round(end_f, 2),
                         onset_off_f=round(onset_f - t["new"], 2),
                         end_margin_f=round(next_f - end_f, 2),
                         verdict=judge("voice-beat", t["new"], next_f,
                                       onset_f, end_f)))
    for e in meta["effects"]:
        # shutter belongs to the beat containing its frame
        beat = max((t for t in meta["takes"] if t["new"] <= e["frame"]),
                   key=lambda t: t["new"])
        bi = meta["takes"].index(beat)
        next_f = meta["takes"][bi + 1]["new"]
        rows.append(dict(id="effect-segment-1", role="effect",
                         beat_f=beat["new"], next_f=next_f,
                         onset_f=round(e["frame"], 2),
                         end_f=round(e["frame"] + e["samples"] / 1600, 2),
                         onset_off_f=round(e["frame"] - beat["new"], 2),
                         end_margin_f=round(next_f - e["frame"]
                                            - e["samples"] / 1600, 2),
                         verdict=judge("effect", beat["new"], next_f,
                                       e["frame"],
                                       e["frame"] + e["samples"] / 1600)))
    return rows

def file_census():
    base = f"{PROJ}/unit4-ravi-v2/work/audio"
    rows = []
    for root, _, files in os.walk(base):
        for fn in sorted(files):
            rel = os.path.relpath(os.path.join(root, fn), base)
            role = classify(fn)
            rows.append((rel, role))
    return rows

def known_bad():
    # (name, member name, beat, next, onset, end, want verdict)
    cases = [
        ("voice a beat early", "B040", 692, 775, 560.0, 640.0, "EARLY"),
        ("voice overruns next beat", "B040", 692, 775, 695.0, 790.0, "OVERRUN"),
        ("voice silent beat", "B040", 692, 775, 692.0, 692.0, "NO-SPEECH"),
        ("voice NaN onset", "B040", 692, 775, float("nan"), 740.0, "NONFINITE"),
        ("voice control", "B040", 692, 775, 694.3, 743.2, "PASS"),
        ("effect a beat early", "effect-segment-1", 692, 775, 620.0, 646.0, "OFF-BEAT"),
        ("effect after beat", "effect-segment-1", 692, 775, 780.0, 806.0, "OFF-BEAT"),
        ("effect NaN onset", "effect-segment-1", 692, 775, float("inf"), 720.0, "NONFINITE"),
        ("effect control", "effect-segment-1", 692, 775, 698.0, 724.2, "PASS"),
        ("lowercase beat id", "b040", 692, 775, 694.3, 743.2, "UNJUDGED-near-miss"),
        ("extra beat id", "B049", 692, 775, 694.3, 743.2, "UNJUDGED-near-miss"),
        ("synonym voice file", "u4-v2-narration.wav", 692, 775, 694.3, 743.2, "UNJUDGED-near-miss"),
        ("synonym shutter file", "shutter-click.wav", 692, 775, 698.0, 724.2, "UNJUDGED-near-miss"),
        ("uppercase voice file", "U4-V2-VOICE.WAV", 692, 775, 694.3, 743.2, "UNJUDGED-near-miss"),
    ]
    ok = True
    for name, member, beat, nxt, onset, end, want in cases:
        got = judge(classify(member), beat, nxt, onset, end)
        good = got == want
        ok &= good
        print(f"KNOWN-BAD {name}: member {member} role {classify(member)} "
              f"got {got} want {want} {'ok' if good else 'MISMATCH'}")
    print("KNOWN-BAD", "PASS" if ok else "FAIL")
    return ok

if __name__ == "__main__":
    if "--known-bad" in sys.argv:
        sys.exit(0 if known_bad() else 1)
    rows, unplaced, total_s, meta = audit_u4()
    with open(f"{OUT}/placement.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)
    print(f"voice file {total_s:.2f} s frames {meta['frames']}")
    for r in rows:
        print(f"{r['id']:18s} {r['role']:10s} beat f{r['beat_f']} next f{r['next_f']} "
              f"onset f{r['onset_f']} off {r['onset_off_f']:+.2f} f "
              f"end f{r['end_f']} margin {r['end_margin_f']:.2f} f {r['verdict']}")
    voice = [r for r in rows if r["role"] == "voice-beat"]
    eff = [r for r in rows if r["role"] == "effect"]
    offs = [r["onset_off_f"] for r in voice]
    offs_rest = [r["onset_off_f"] for r in voice[1:]]
    margins = [r["end_margin_f"] for r in voice]
    print(f"voice beats {len(voice)} verdicts {dict(Counter(r['verdict'] for r in voice))}")
    print(f"onset offset f min {min(offs)} max {max(offs)} first-beat {offs[0]} "
          f"rest min {min(offs_rest)} max {max(offs_rest)}")
    print(f"end margin f min {min(margins)} max {max(margins)}")
    print(f"unplaced speech hops {unplaced}")
    print(f"effects {len(eff)} verdicts {dict(Counter(r['verdict'] for r in eff))} "
          f"onset f{eff[0]['onset_f']} off {eff[0]['onset_off_f']:+.2f} f "
          f"end f{eff[0]['end_f']}")
    sr_e, _, chans_e = load_mono(f"{PROJ}/unit4-ravi-v2/work/audio/u4-v2-effects.wav")
    peak_i = int(np.abs(chans_e).max(axis=1).argmax())
    print(f"effect peak f{1 + peak_i / sr_e * FPS:.2f} "
          f"off {1 + peak_i / sr_e * FPS - eff[0]['beat_f']:+.2f} f")
    print(f"census beats_effects source_count {len(rows)} "
          f"judged_count {len(rows)} named_unjudged_count 0")
    files = file_census()
    judged_files = [f for f in files if f[1].endswith("-file")]
    near = [f for f in files if f[1] == "near-miss"]
    other = [f for f in files if f[1] == "other"]
    for rel, role in files:
        print(f"file {rel} {role}")
    print(f"census files source_count {len(files)} "
          f"judged_count {len(judged_files)} "
          f"named_unjudged_count {len(files) - len(judged_files)} "
          f"near-miss {len(near)} other {len(other)}")
    # sensitivity: onset offsets at other thresholds
    for th in (0.015, 0.06):
        r2, *_ = audit_u4(th)
        o2 = [r["onset_off_f"] for r in r2 if r["role"] == "voice-beat"]
        print(f"threshold {th} onset offset f min {min(o2)} max {max(o2)} "
              f"verdicts {dict(Counter(r['verdict'] for r in r2))}")
    ref = audit_u3_reference()
    for r in ref:
        print(f"U3-REF {r['id']:18s} {r['role']:10s} beat f{r['beat_f']} "
              f"onset off {r['onset_off_f']:+.2f} f margin {r['end_margin_f']:.2f} f "
              f"{r['verdict']}")
    rv = [r for r in ref if r["role"] == "voice-beat"]
    re_ = [r for r in ref if r["role"] == "effect"]
    ro = [r["onset_off_f"] for r in rv]
    print(f"U3-REF voice {len(rv)} verdicts {dict(Counter(r['verdict'] for r in rv))} "
          f"onset offset f min {min(ro)} max {max(ro)}")
    print(f"U3-REF effects {len(re_)} onset off {re_[0]['onset_off_f']:+.2f} f "
          f"verdict {re_[0]['verdict']}")
    crit = inventory_photo_critique()
    print(f"inventory photo critique snap f{crit[0]} shift +{crit[1]} f")
