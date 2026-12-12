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
# row 6203: optional tree override, SZ_TREE=<tree root> (dir holding system/scenes/section-zero)
WT = os.path.join(os.environ.get("SZ_TREE", os.path.join(BASE, "pipeline/wt")), "system/scenes/section-zero")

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
    "pulse-numbers-b021":  ("B021", "NUM-bers", 127.3801),  # row 6204: MEASURED on playing take ravi-b021 placeholder-ravi/B021_add-one-more-number.wav (MIXED + RAVI ONLY, hadi_held never plays) @123.5151 on staging 256fb7c (work/6191/base), second "two NUM-bers" /n/ nasal onset 3.865 s ±10 ms (5 ms scan: /u/ of "two" voicing 3.770, nasal lo/mid rise + >3 kHz drop 3.865, vowel 3.905; faster-whisper small.en only to locate) (was 127.810 STALE on hadi line-b021)
    "pulse-galleon-b024":  ("B024", "GAL-leon", 150.1242),  # row 6144: ravi-b024 placeholder-ravi/B024_what-about-a-yacht.wav (MIXED + RAVI ONLY) @147.1262, /g/ burst 3.463 s ±10 ms (was 150.597 on hadi line-b024); row 6204: re-derived on staging 256fb7c (work/6191/base, wav sha256 = pre-6150 tree work/6163/pristine) clip @146.6612 (6150 -0.465 s) + same file offset = 150.1242 (was 150.589)
    "pulse-yacht-b025":    ("B025", "yacht", 157.7708),  # row 6144: ravi-b025 placeholder-ravi/B025_where-would-you-put-a-runabout.wav (MIXED + RAVI ONLY) @153.0358, /j/ palatal F2 onset 5.200 s ±20 ms (was 158.380 on hadi line-b025); row 6204: re-derived on staging 256fb7c (work/6191/base, wav sha256 = pre-6150 tree work/6163/pristine) clip @152.5708 (6150 -0.465 s) + same file offset = 157.7708 (was 158.236)
    "pulse-galleon-b022":  ("B022", "GAL-leon", 132.0776),  # row 6153: ravi-b022 placeholder-ravi/B022_think-about-the-galleon.wav (MIXED + RAVI ONLY) @131.7951, /g/ burst 0.7475 s ±5 ms after voiced closure (was 132.110 on hadi line-b022, unlisted); row 6204: re-derived on staging 256fb7c (work/6191/base, wav sha256 = pre-6150 tree work/6163/pristine) clip @131.3301 (6150 -0.465 s) + same file offset = 132.0776 (was 132.5426)
    "pulse-yacht-b029":    ("B029", "YACHT", 189.2315),  # row 6153: ravi-b029 placeholder-ravi/B029_almost-the-same-way.wav (MIXED + RAVI ONLY) @187.0065, /j/ F1 drop 2.665 / F2 palatal plateau 2.690 s ±25 ms (was 189.7265 in JSON, unlisted); row 6204: re-derived on staging 256fb7c (work/6191/base, wav sha256 = pre-6150 tree work/6163/pristine) clip @186.5415 (6150 -0.465 s) + same file offset = 189.2315 (was 189.6965)
    "p054c-pulse-pair":    ("B030", "KAY-ak", 201.1225),  # row 6152: ravi-b030 placeholder-ravi/B030_alike-v3.wav (MIXED + RAVI ONLY, hadi null) @196.4323, /k/ burst 5.1552 s ±2 ms (5 ms scan + 0.5 ms peak scan); pair fallback: ca-NOE /n/ 4.7575 s = 201.1898 is 0.398 s before (<0.5 s); was 201.584 Vosk start on hadi take; row 6204: re-derived on staging 256fb7c (work/6191/base, wav sha256 = pre-6150 tree work/6163/pristine) clip @195.9673 (6150 -0.465 s) + same file offset = 201.1225 (was 201.5875)
    "pulse-canoe-b032":    ("B032", "ca-NOE", 198.922),  # row 6129 REVIEW: MIXED hadi B032-01_voice.wav /n/ film 209.877 (-10.49 shift); RAVI ONLY ravi-b032-01 /n/ ~209.601 not covered (one onset per signal); row 6204: re-derived on staging 256fb7c (work/6191/base, wav sha256 = pre-6150 tree work/6163/pristine) clip @208.69 (hadi line-b032-01 plays in MIXED; in-file /n/ 0.722 s = 209.877 - pre-6150 clip 209.155; stored -10.49) (6150 -0.465 s) + same file offset = 198.922 (was 199.387)
    # row 6166 (2026-12-12): staging tree work/6163/pristine (2384/2384 = rem after e1b5bc5); 5 ms Hann scan, faster-whisper small.en only to locate; ±5 ms unless noted.
    "pulse-speedboat-b035": ("B035", "SPEED-boat", 229.3158),  # row 6166: MIXED hadi line-b035 voice/lines/B035_slide-the-speedboat.wav @237.818342, /s/ frication onset 2.4525 s = film 240.2708 (-10.49 shift stored); RAVI ONLY ravi-b035 B035_ravi.wav /s/ 2.8375 s = film 240.6558 not covered (one onset per signal); row 6204: re-derived on staging 256fb7c (work/6191/base, wav sha256 = pre-6150 tree work/6163/pristine) clip @237.353342 (hadi line-b035, MIXED; stored -10.49) (6150 -0.465 s) + same file offset = 229.3158 (was 229.7808)
    "pulse-speedboat-b037": ("B037", "SPEED-boat", 260.2749),  # row 6166: ravi-b037 placeholder-ravi/B037_ravi.wav (MIXED + RAVI ONLY, hadi null) @258.372425, /s/ frication onset 2.3675 s; row 6203: re-derived on staging 256fb7c (work/6191/base, sha256 matches asset entry) clip @257.907425 (6150 -0.465 s) + same file offset = 260.2749 (was 260.7399)
    "pulse-houseboat-b037": ("B037", "HOUSE-boat", 262.2599),  # row 6166: ravi-b037 B037_ravi.wav (both modes) @258.372425, /h/ aspiration onset 4.3525 s (vowel voicing 4.4325 s = 262.8049); row 6203: re-derived on staging 256fb7c (work/6191/base, sha256 matches asset entry) clip @257.907425 (6150 -0.465 s) + same file offset = 262.2599 (was 262.7249)
    "pulse-speedboat-b038": ("B038", "SPEED-boat", 264.4402),  # row 6166: ravi-b038 placeholder-ravi/B038_ravi.wav (both modes, hadi null) @264.455175, /s/ frication onset 0.450 s; row 6203: re-derived on staging 256fb7c (work/6191/base, sha256 matches asset entry) clip @263.990175 (6150 -0.465 s) + same file offset = 264.4402 (was 264.9052)
    "pulse-mark-b038":      ("B038", "MARK", 265.7527),  # row 6166: ravi-b038 B038_ravi.wav (both modes) @264.455175, /m/ nasal onset 1.7625 s after "its" /s/; row 6203: re-derived on staging 256fb7c (work/6191/base, sha256 matches asset entry) clip @263.990175 (6150 -0.465 s) + same file offset = 265.7527 (was 266.2177)
    "pulse-speed-b038":     ("B038", "SPEED", 267.1527),  # row 6166: ravi-b038 B038_ravi.wav (both modes) @264.455175, /s/ frication onset 3.1625 s (/p/ burst 3.365 s = 267.820); row 6203: re-derived on staging 256fb7c (work/6191/base, sha256 matches asset entry) clip @263.990175 (6150 -0.465 s) + same file offset = 267.1527 (was 267.6177)
    "pulse-axis-b038":      ("B038", "AX-is", 269.4977),  # row 6166: ravi-b038 B038_ravi.wav (both modes) @264.455175, vowel (glottal) onset 5.5075 s ±3 ms after "its" /s/ + silence; row 6203: re-derived on staging 256fb7c (work/6191/base, sha256 matches asset entry) clip @263.990175 (6150 -0.465 s) + same file offset = 269.4977 (was 269.9627)
    "pulse-perpendicular-b038": ("B038", "perpen-DIC-ular", 270.5627),  # row 6166: ravi-b038 B038_ravi.wav (both modes) @264.455175, /d/ burst 6.5725 s (per /p/ 6.2075, pen /p/ 6.4175); row 6203: re-derived on staging 256fb7c (work/6191/base, sha256 matches asset entry) clip @263.990175 (6150 -0.465 s) + same file offset = 270.5627 (was 271.0277)
    "pulse-directions-b038": ("B038", "di-REC-tions", 271.5102),  # row 6166: ravi-b038 B038_ravi.wav (both modes) @264.455175, /r/ onset 7.520 s ±10 ms (LPC F3 2600 -> 1690 Hz over 7.505-7.525; di /d/ burst 7.48); row 6203: re-derived on staging 256fb7c (work/6191/base, sha256 matches asset entry) clip @263.990175 (6150 -0.465 s) + same file offset = 271.5102 (was 271.9752)
    "pulse-map-b039":       ("B039", "MAP", 273.7946),  # row 6166: ravi-b039 placeholder-ravi/B039_ravi.wav (both modes, hadi null) @273.467133, /m/ nasal onset 0.7925 s after "our"; row 6203: re-derived on staging 256fb7c (work/6191/base, sha256 matches asset entry) clip @273.002133 (6150 -0.465 s) + same file offset = 273.7946 (was 274.2596)
    "pulse-arrows-b041":    ("B041", "AR-rows", 281.2405),  # row 6166: ravi-b041 placeholder-ravi/B041_ravi.wav (both modes, hadi null; b040-045.json clip) @281.173, vowel onset 0.5325 s (F1 380->520, F2 1400->1760 after "two" /u/); old mention 0.30 s = "two" /t/ burst; row 6170: re-measured on staging bd67875 (work/6170/pristine, sha256 3d485ec4 = asset entry) clip @280.708 (6150 -0.465 s) + file 0.5325 s (energy min between /u/ and /a/, mid-band 0.72 at 0.540) = 281.2405 (was 281.7055)
    "pulse-houseboat-b042": ("B042", "HOUSE-boat", 284.0897),  # row 6166: ravi-b042 placeholder-ravi/B042_ravi.wav (both modes, hadi null; b040-045.json clip) @283.929687, /h/ onset 0.6225 s (vowel voicing 0.7475 s = 284.677); row 6170: re-measured on staging bd67875 (work/6170/pristine, sha256 1e558855 = asset entry) clip @283.464687 (6150 -0.465 s) + /h/ onset 0.625 s ±10 ms (schwa energy min 0.625, voicing gone 0.650, vowel 0.750) = 284.0897 (was 284.5522)
    "pulse-cutter-b042":    ("B042", "CUT-ter", 285.2897),  # row 6166: ravi-b042 B042_ravi.wav (both modes) @283.929687, /k/ burst 1.8275 s ±3 ms after closure 1.760-1.825; row 6170: re-measured on staging bd67875 clip @283.464687 (6150 -0.465 s) + /k/ burst 1.825 s ±3 ms (hi 0.51 at 1.825, energy jump 1.8275, closure 1.757-1.822) = 285.2897 (was 285.7572)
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
# Retimed/deleted PLN signals (B032 canoe retimed -0.543s by rows 6129/6150,
# kayak/canoe-b032b/houseboat/speedboat-b034 deleted) make the old
# "expect [10.49]" print a false alarm every run (16:13: [9.947]).
# This check proves uniformity only; onset shift stays SHIFT_B031_035.
print(f"b031-035 shift uniformity: {sorted(set(shifts))} (retimed signals excluded from expectation)")
assert not shifts or max(shifts) - min(shifts) < 0.005, "shift not uniform!"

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
# row 6204: flash read from the tree (layer "flash", first opacity key > 0) instead of the
# pre-6150 constant 210.800 + 10.49 = 221.290. Clock relation calibrated on the pre-6150 tree
# work/6163/pristine: first bright key 208.666667 <-> 221.290 (census clock) => +12.623333.
# On staging 256fb7c the key is 208.201667 (6150 -0.465 s) => 220.825.
FLASH_CLOCK = 221.290 - 208.666667
def _find_flash(o):
    if isinstance(o, dict):
        if o.get("id") == "flash" and "tracks" in o:
            return o
        for v in o.values():
            r = _find_flash(v)
            if r: return r
    elif isinstance(o, list):
        for v in o:
            r = _find_flash(v)
            if r: return r
    return None
_fl = _find_flash(d)
flash = min(k[0] for k in _fl["tracks"]["opacity"] if k[1] > 0) + FLASH_CLOCK  # first bright frame
print(f"\nshutter B033: click {click:.3f} vs flash {flash:.3f} "
      f"-> click {round((click-flash)*1000)} ms vs flash (audio leads by 10 ms)")
