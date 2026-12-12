#!/usr/bin/env python3
"""Sync census: pulse peak vs stressed-syllable onset, live working tree.
Usage: python3 sync_census.py   (read-only; prints a table)

Reads pipeline/wt fragments B001-B040. For each signal of type "pulse" it
resolves `at` (cue name -> cues dict, list [cue, offset], or plain number)
and computes peak = at + attack. Peak is compared with the waveform-measured
onset of the stressed syllable of the word the pulse cues:
  PLN-PULSE-RETIME.md §2/§3 and observe/PULSE_ONSETS_B021-035.md.
The b031-035 fragment times are shifted +10.49 s vs those docs (P051 values
insert, film 4:01 -> 4:14); the shift is verified uniform over the five
matched signals and applied to the onsets before comparing, so offsets are
clock-invariant. Onsets not yet measured (B011-B015, B022, B038) are reported
as UNMEASURED, not as zero.
Also checks: pulse shape vs house spec (amount 0.10 / attack 0.15 /
release 0.20), peak spacing >= 0.5 s, and the B033 shutter click vs flash.
"""
import json, glob, os

BASE = os.path.expanduser("~/workspace/section-zero/polish")
WT = os.path.join(BASE, "pipeline/wt/system/scenes/section-zero")

# signal -> (beat, word, onset in pre-P051 scene time), or a LIST of such
# tuples when the pulse fires more than once (row 6151). Each firing is scored
# against its nearest listed onset; a firing farther than MATCH_S from every
# listed onset is reported UNMATCHED (counted with unmeasured), never scored.
ONSETS = {
    # row 6132 (2026-12-12): checked vs staging rem; take that plays = voices.hadi if set, else ravi (hadi_held never plays).
    "pulse-numbers-b007":  ("B007", "NUM-bers", 26.211),  # row 6036 REVIEW: ravi-b007 B007_ravi.wav murmur midpoint (was 26.088 on old Hadi voice-07)
    "pulse-four-b010":     ("B010", "four", 47.140),  # row 6140: MIXED hadi voice-10-revised @46.0567, /f/ frication onset file 1.083 ±10 ms (was 47.130); RAVI ONLY ravi-b010 /f/ ~47.170 not covered (one onset per signal)
    "pulse-2-b012":        ("B012", "NUM-bers", 55.780),  # row 6126 REVIEW: ravi-b012 voice-12.wav /n/ 1.602 s @54.178333
    "pulse-4-b012-13":     ("B013", "FOUR", 60.5045),  # row 6124 REVIEW: ravi-b013 voice-13.wav (MIXED + RAVI ONLY) @60.2185, /f/ frication onset 0.286 s ±10 ms (5 ms scan)
    "pulse-canoe-b014":    ("B014", "ca-NOES", 73.5917),  # row 6124 REVIEW: ravi-b014 voice-14.wav (MIXED + RAVI ONLY) @67.0987, /n/ onset 6.493 s ±20 ms (/k/ 6.445)
    "pulse-8-b012-15":     [("B013", "EIGHT", 61.5150),   # row 6124 REVIEW: ravi-b013 voice-13.wav (MIXED + RAVI ONLY) @60.2185, vowel onset 1.2965 s ±10 ms (5 ms scan)
                            ("B015", "EIGHT", 78.0586)],  # row 6124 REVIEW: ravi-b015 B015_anything-twice.wav (MIXED + RAVI ONLY) @75.0371, vowel onset 3.0215 s ±10 ms; row 6151: per-firing list
    "pulse-guide-b017":    ("B017", "SIZE", 95.6581),  # row 6142: ravi-b017 voice-17.wav (MIXED + RAVI ONLY) @91.9806, geminate this/SIZE /s/ frication midpoint 3.6775 s ±40 ms (was 95.795 on hadi voice-17)
    "pulse-galleon-b020":  ("B020", "GAL-leon", 119.3664),  # row 6142: ravi-b020 voice-20.wav (MIXED + RAVI ONLY) @114.9249, /g/ burst 4.4415 s ±10 ms (was 119.374 on hadi voice-20)
    "pulse-numbers-b021":  ("B021", "NUM-bers", 127.810),  # STALE: measured on hadi line-b021, playing ravi-b021; needs re-measure
    "pulse-galleon-b024":  ("B024", "GAL-leon", 150.589),  # row 6144: ravi-b024 placeholder-ravi/B024_what-about-a-yacht.wav (MIXED + RAVI ONLY) @147.1262, /g/ burst 3.463 s ±10 ms (was 150.597 on hadi line-b024)
    "pulse-yacht-b025":    ("B025", "yacht", 158.236),  # row 6144: ravi-b025 placeholder-ravi/B025_where-would-you-put-a-runabout.wav (MIXED + RAVI ONLY) @153.0358, /j/ palatal F2 onset 5.200 s ±20 ms (was 158.380 on hadi line-b025)
    "pulse-galleon-b022":  ("B022", "GAL-leon", 132.5426),  # row 6153: ravi-b022 placeholder-ravi/B022_think-about-the-galleon.wav (MIXED + RAVI ONLY) @131.7951, /g/ burst 0.7475 s ±5 ms after voiced closure (was 132.110 on hadi line-b022, unlisted)
    "pulse-yacht-b029":    ("B029", "YACHT", 189.6965),  # row 6153: ravi-b029 placeholder-ravi/B029_almost-the-same-way.wav (MIXED + RAVI ONLY) @187.0065, /j/ F1 drop 2.665 / F2 palatal plateau 2.690 s ±25 ms (was 189.7265 in JSON, unlisted)
    "p054c-pulse-pair":    ("B030", "KAY-ak", 201.5875),  # row 6152: ravi-b030 placeholder-ravi/B030_alike-v3.wav (MIXED + RAVI ONLY, hadi null) @196.4323, /k/ burst 5.1552 s ±2 ms (5 ms scan + 0.5 ms peak scan); pair fallback: ca-NOE /n/ 4.7575 s = 201.1898 is 0.398 s before (<0.5 s); was 201.584 Vosk start on hadi take
    "pulse-canoe-b032":    ("B032", "ca-NOE", 199.387),  # row 6129 REVIEW: MIXED hadi B032-01_voice.wav /n/ film 209.877 (-10.49 shift); RAVI ONLY ravi-b032-01 /n/ ~209.601 not covered (one onset per signal)
    # row 6166 (2026-12-12): staging tree work/6163/pristine (2384/2384 = rem after e1b5bc5); 5 ms Hann scan, faster-whisper small.en only to locate; ±5 ms unless noted.
    "pulse-speedboat-b035": ("B035", "SPEED-boat", 229.7808),  # row 6166: MIXED hadi line-b035 voice/lines/B035_slide-the-speedboat.wav @237.818342, /s/ frication onset 2.4525 s = film 240.2708 (-10.49 shift stored); RAVI ONLY ravi-b035 B035_ravi.wav /s/ 2.8375 s = film 240.6558 not covered (one onset per signal)
    "pulse-speedboat-b037": ("B037", "SPEED-boat", 260.7399),  # row 6166: ravi-b037 placeholder-ravi/B037_ravi.wav (MIXED + RAVI ONLY, hadi null) @258.372425, /s/ frication onset 2.3675 s
    "pulse-houseboat-b037": ("B037", "HOUSE-boat", 262.7249),  # row 6166: ravi-b037 B037_ravi.wav (both modes) @258.372425, /h/ aspiration onset 4.3525 s (vowel voicing 4.4325 s = 262.8049)
    "pulse-speedboat-b038": ("B038", "SPEED-boat", 264.9052),  # row 6166: ravi-b038 placeholder-ravi/B038_ravi.wav (both modes, hadi null) @264.455175, /s/ frication onset 0.450 s
    "pulse-mark-b038":      ("B038", "MARK", 266.2177),  # row 6166: ravi-b038 B038_ravi.wav (both modes) @264.455175, /m/ nasal onset 1.7625 s after "its" /s/
    "pulse-speed-b038":     ("B038", "SPEED", 267.6177),  # row 6166: ravi-b038 B038_ravi.wav (both modes) @264.455175, /s/ frication onset 3.1625 s (/p/ burst 3.365 s = 267.820)
    "pulse-axis-b038":      ("B038", "AX-is", 269.9627),  # row 6166: ravi-b038 B038_ravi.wav (both modes) @264.455175, vowel (glottal) onset 5.5075 s ±3 ms after "its" /s/ + silence
    "pulse-perpendicular-b038": ("B038", "perpen-DIC-ular", 271.0277),  # row 6166: ravi-b038 B038_ravi.wav (both modes) @264.455175, /d/ burst 6.5725 s (per /p/ 6.2075, pen /p/ 6.4175)
    "pulse-directions-b038": ("B038", "di-REC-tions", 271.9752),  # row 6166: ravi-b038 B038_ravi.wav (both modes) @264.455175, /r/ onset 7.520 s ±10 ms (LPC F3 2600 -> 1690 Hz over 7.505-7.525; di /d/ burst 7.48)
    "pulse-map-b039":       ("B039", "MAP", 274.2596),  # row 6166: ravi-b039 placeholder-ravi/B039_ravi.wav (both modes, hadi null) @273.467133, /m/ nasal onset 0.7925 s after "our"
    "pulse-arrows-b041":    ("B041", "AR-rows", 281.7055),  # row 6166: ravi-b041 placeholder-ravi/B041_ravi.wav (both modes, hadi null; b040-045.json clip) @281.173, vowel onset 0.5325 s (F1 380->520, F2 1400->1760 after "two" /u/); old mention 0.30 s = "two" /t/ burst
    "pulse-houseboat-b042": ("B042", "HOUSE-boat", 284.5522),  # row 6166: ravi-b042 placeholder-ravi/B042_ravi.wav (both modes, hadi null; b040-045.json clip) @283.929687, /h/ onset 0.6225 s (vowel voicing 0.7475 s = 284.677)
    "pulse-cutter-b042":    ("B042", "CUT-ter", 285.7572),  # row 6166: ravi-b042 B042_ravi.wav (both modes) @283.929687, /k/ burst 1.8275 s ±3 ms after closure 1.760-1.825
    "pulse-kayak-b032":    ("B032", "KA-yak", 199.665),  # unused: signal deleted on staging by row 5446
    "pulse-canoe-b032b":   ("B032", "ca-NOE (2nd)", 204.860),  # unused: signal deleted on staging by row 5446
    "pulse-houseboat-b034": ("B034", "HOUSE-boat", 220.565),  # unused: signal not on staging (hadi line-b034 still plays)
    "pulse-speedboat-b034": ("B034", "SPEED-boat", 221.370),  # unused: signal not on staging (hadi line-b034 still plays)
}
# PLN table pre-shift `at` values, to verify the b031-035 shift is uniform.
PLN_AT = {
    "pulse-canoe-b032": 199.295, "pulse-kayak-b032": 199.655,
    "pulse-canoe-b032b": 204.770, "pulse-houseboat-b034": 220.573,
    "pulse-speedboat-b034": 221.383,
}
SHIFT_B031_035 = 10.49  # P051 values insert; verified below
MATCH_S = 1.0  # list onsets: max |peak - onset| (s) for a firing to match (pulses >=0.5 s apart)

HOUSE = {"amount": 0.10, "attack": 0.15, "release": 0.20}
WINDOW = (-40, 0)          # house: peak in [-40, 0] ms vs onset
ITU_DETECT_LATE = 45       # ITU-R BT.1359-1: sound-after-picture detect +45 ms

def resolve_at(sig, cues):
    at = sig.get("at")
    if isinstance(at, (int, float)):
        return float(at)
    if isinstance(at, str):
        v = cues.get(at)
        return float(v) if isinstance(v, (int, float)) else None
    if isinstance(at, list) and len(at) == 2 and isinstance(at[0], str):
        base = cues.get(at[0])
        return float(base) + float(at[1]) if isinstance(base, (int, float)) else None
    if isinstance(at, list):  # multiple firings: return list
        out = []
        for a in at:
            out.append(float(a) if isinstance(a, (int, float)) else None)
        return out
    return None

rows = []
all_pulses = []
for f in sorted(glob.glob(os.path.join(WT, "b*.json"))):
    d = json.load(open(f))
    frag = os.path.basename(f)
    cues = d.get("cues", {})
    for name, sig in d.get("signals", {}).items():
        if sig.get("type") != "pulse":
            continue
        ats = resolve_at(sig, cues)
        ats = ats if isinstance(ats, list) else [ats]
        for at in ats:
            if at is None:
                print(f"UNRESOLVED at  {frag} {name}")
                continue
            peak = at + float(sig.get("attack", 0))
            all_pulses.append((peak, frag, name))
            rows.append({"frag": frag, "signal": name, "at": at,
                         "attack": sig.get("attack"), "amount": sig.get("amount"),
                         "release": sig.get("release"), "peak": peak})

# verify the b031-035 shift is uniform
shifts = []
for r in rows:
    if r["signal"] in PLN_AT:
        shifts.append(round(r["at"] - PLN_AT[r["signal"]], 3))
print(f"b031-035 shift check: {sorted(set(shifts))} (expect [10.49])")
assert shifts and max(shifts) - min(shifts) < 0.005, "shift not uniform!"

print(f"\n{'signal':<24} {'peak':>9} {'onset':>9} {'offset ms':>9}  shape  verdict")
print("-" * 78)
n_in = n_late_detect = n_out = n_unmeas = 0
for r in rows:
    name = r["signal"]
    shape_ok = (r["amount"] == HOUSE["amount"] and r["attack"] == HOUSE["attack"]
                and r["release"] == HOUSE["release"])
    shape = "ok " if shape_ok else "OFF"
    if name not in ONSETS:
        print(f"{name:<24} {r['peak']:9.3f} {'?':>9} {'?':>9}  {shape}  UNMEASURED onset")
        n_unmeas += 1
        continue
    entry = ONSETS[name]
    shift = SHIFT_B031_035 if r["frag"] == "b031-035.json" else 0.0
    if isinstance(entry, list):  # multi-firing: nearest listed onset (row 6151)
        beat, word, onset = min(entry, key=lambda e: abs(r["peak"] - (e[2] + shift)))
        if abs(r["peak"] - (onset + shift)) > MATCH_S:
            print(f"{name:<24} {r['peak']:9.3f} {'?':>9} {'?':>9}  {shape}  UNMATCHED firing (nearest listed onset {onset + shift:.3f})")
            n_unmeas += 1
            continue
    else:
        beat, word, onset = entry
    onset += shift
    off_ms = round((r["peak"] - onset) * 1000)
    # offset = peak - onset. + = peak after the word = sound EARLY vs picture
    # (BT.1359 + side: detect +45, accept +90). - = peak before the word =
    # sound LATE vs picture (- side: detect -125, accept -185).
    if WINDOW[0] <= off_ms <= WINDOW[1]:
        verdict = "IN house window"
        n_in += 1
    elif -125 <= off_ms <= 45:
        verdict = "outside house, inside ITU detect"
        n_late_detect += 1
    elif 45 < off_ms <= 90 or -185 <= off_ms < -125:
        verdict = "DETECTABLE but acceptable"
        n_out += 1
    else:
        verdict = "OUTSIDE ITU acceptability"
        n_out += 1
    print(f"{name:<24} {r['peak']:9.3f} {onset:9.3f} {off_ms:9d}  {shape}  {beat} {word}: {verdict}")

# spacing between peaks, per fragment order
all_pulses.sort()
print("\npeak spacing < 0.5 s (all fragments, scene time):")
bad = 0
for (p1, f1, n1), (p2, f2, n2) in zip(all_pulses, all_pulses[1:]):
    if p2 - p1 < 0.5:
        print(f"  {p2-p1:.3f} s  {n1} {p1:.3f} -> {n2} {p2:.3f}")
        bad += 1
if not bad:
    print("  none")

# shape summary
off_shape = [r for r in rows if not (r["amount"] == 0.10 and r["attack"] == 0.15
                                     and r["release"] == 0.20)]
print(f"\nsignals off house shape 0.10/0.15/0.20: {len(off_shape)} of {len(rows)}")
for r in off_shape:
    print(f"  {r['signal']}: amount={r['amount']} attack={r['attack']} release={r['release']}")

print(f"\nsummary: {len(rows)} pulse firings; in house window {n_in}; "
      f"outside house but inside ITU detect {n_late_detect}; "
      f"detectable-or-worse {n_out}; onset unmeasured {n_unmeas}")

# shutter B033: click vs flash (values from b031-035.json notes)
d = json.load(open(os.path.join(WT, "b031-035.json")))
sfx = None
for run in d["audio_runs"].values():
    for a in run:
        if a.get("id") == "sfx-shutter-b033":
            sfx = a
click = sfx["time"][0] + 0.0891  # first click, file 0.0891 s
flash = 210.800 + SHIFT_B031_035  # flash first bright frame, pre-shift note + P051 shift
print(f"\nshutter B033: click {click:.3f} vs flash {flash:.3f} "
      f"-> click {round((click-flash)*1000)} ms vs flash (audio leads by 10 ms)")
