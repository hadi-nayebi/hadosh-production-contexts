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

# signal -> (beat, word, onset in pre-P051 scene time, source)
ONSETS = {
    "pulse-numbers-b007":  ("B007", "NUM-bers", 26.088),
    "pulse-four-b010":     ("B010", "four", 47.130),
    "pulse-guide-b017":    ("B017", "SIZE", 95.795),
    "pulse-galleon-b020":  ("B020", "GAL-leon's", 119.374),
    "pulse-numbers-b021":  ("B021", "NUM-bers", 127.810),
    "pulse-galleon-b024":  ("B024", "GAL-leon", 150.597),
    "pulse-yacht-b025":    ("B025", "yacht", 158.380),
    "p054c-pulse-pair":    ("B030", "KAY-ak (Vosk word start; waveform onset unmeasured, ±~70 ms for /k/)", 201.584),
    "pulse-canoe-b032":    ("B032", "ca-NOE", 199.365),
    "pulse-kayak-b032":    ("B032", "KA-yak", 199.665),
    "pulse-canoe-b032b":   ("B032", "ca-NOE (2nd)", 204.860),
    "pulse-houseboat-b034": ("B034", "HOUSE-boat", 220.565),
    "pulse-speedboat-b034": ("B034", "SPEED-boat", 221.370),
}
# PLN table pre-shift `at` values, to verify the b031-035 shift is uniform.
PLN_AT = {
    "pulse-canoe-b032": 199.295, "pulse-kayak-b032": 199.655,
    "pulse-canoe-b032b": 204.770, "pulse-houseboat-b034": 220.573,
    "pulse-speedboat-b034": 221.383,
}
SHIFT_B031_035 = 10.49  # P051 values insert; verified below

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
    beat, word, onset = ONSETS[name]
    if r["frag"] == "b031-035.json":
        onset += SHIFT_B031_035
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
