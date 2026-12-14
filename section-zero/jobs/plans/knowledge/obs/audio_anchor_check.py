#!/usr/bin/env python3
"""Learning rows 24802 AUDIO-PULSE-ANCHOR + 24842 AUDIO-VALIDATOR-BEATSTART.

Rules (beat-local form, AUDIO-BASE-100 audit 2026-12-13):
1. A narration clip names its beat; beat_local_clip_start_s < 0 is an ERROR
   (the old validator assigned the clip to the previous beat, so its
   start-before-beat error never fired: 8 beats / 11 voice clips).
2. Speech past the clip window is an ERROR, silence past it is a WARN
   (B005 ravi: 0.389 s of speech cut, was WARN only).
3. A word-triggered pulse anchors as {beat, word_id, offset_s}; storing
   absolute film seconds (raw list or say-* cue value) is an ERROR, and a
   word_id absent from the beat's onset table is an ERROR (planted typo).

Usage: audio_anchor_check.py [--selftest] [--scene <fragment.json>] [onsets_dir]
--scene: every pulse whose name ends -bNNN for a beat with an onset table entry in
pulse_anchor (e.g. B038) must store at={beat,word_id,offset_s}; say-*/absolute ERRORs.
Exit 1 if any ERROR. Onset tables: plans/context/audio/onsets/<beat>.json
"""
import glob, json, os, sys

def check_clip(beat, voice, start_s, speech_past_window_s=0.0, tail_past_window_s=0.0):
    errs, warns = [], []
    if start_s is not None and start_s < 0:
        errs.append(f"{beat} {voice}: clip starts {start_s:.3f}s before its beat")
    if speech_past_window_s > 0.05:
        errs.append(f"{beat} {voice}: {speech_past_window_s:.3f}s of speech past window (cut)")
    elif tail_past_window_s > 0.15:
        warns.append(f"{beat} {voice}: {tail_past_window_s:.3f}s silent tail past window")
    return errs, warns

def check_pulse(pulse, word_ids):
    """pulse: dict. word_ids: set of valid ids for pulse['beat']."""
    errs = []
    at = pulse.get("at")
    if isinstance(at, (int, float)) or (isinstance(at, list) and at and isinstance(at[0], (int, float))):
        errs.append(f"pulse {pulse.get('id')}: absolute seconds stored, anchor to word_id")
    if isinstance(at, str) and at.startswith("say-"):
        errs.append(f"pulse {pulse.get('id')}: say-* cue holds absolute seconds, anchor to word_id")
    if isinstance(at, dict):
        if at.get("word_id") not in word_ids:
            errs.append(f"pulse {pulse.get('id')}: word_id {at.get('word_id')} not in onset table")
        if "offset_s" not in at:
            errs.append(f"pulse {pulse.get('id')}: anchor missing offset_s")
    return errs

def selftest():
    bad = []
    e, _ = check_clip("B009", "ravi", -0.366); bad += [] if e else ["planted early-start not caught"]
    e, _ = check_clip("B005", "ravi", 0.1, speech_past_window_s=0.389); bad += [] if e else ["planted speech-cut not caught"]
    e, w = check_clip("B032", "ravi", 0.1, tail_past_window_s=0.4); bad += [] if (w and not e) else ["silent tail must WARN only"]
    ids = {"B038.w03", "B038.w10"}
    bad += [] if check_pulse({"id": "p1", "at": {"beat": "B038", "word_id": "B038.w99", "offset_s": 0}}, ids) else ["planted word-id typo not caught"]
    bad += [] if check_pulse({"id": "p2", "at": [281.0, 283.0]}, ids) else ["planted absolute seconds not caught"]
    bad += [] if check_pulse({"id": "p3", "at": "say-speed"}, ids) else ["planted say-cue not caught"]
    bad += ["good anchor falsely flagged"] if check_pulse({"id": "p4", "at": {"beat": "B038", "word_id": "B038.w03", "offset_s": -0.05}}, ids) else []
    print("selftest:", "PASS 7/7" if not bad else f"FAIL {bad}")
    return 1 if bad else 0

def check_scene(path, onsets_dir):
    """Pulses named in any onset table's pulse_anchor must be word-anchored in the scene."""
    errs, checked = [], 0
    scene = json.load(open(path))
    for f in sorted(glob.glob(os.path.join(onsets_dir, "*.json"))):
        t = json.load(open(f))
        pa = (t.get("pulse_anchor") or {}).get("pulses") or {}
        if not pa:
            continue
        ids = {w["id"] for c in t.get("clips", []) for v in c.get("voices", {}).values() for w in v.get("words", [])}
        for name in pa:
            sg = (scene.get("signals") or {}).get(name)
            if sg is None:
                errs.append(f"pulse {name}: missing from scene {path}"); continue
            checked += 1
            at = sg.get("at")
            if not isinstance(at, dict):
                errs.append(f"pulse {name}: at={at!r} not {{beat,word_id,offset_s}} (absolute/say-*)")
            else:
                errs += check_pulse({"id": name, "at": at}, ids)
                if at.get("beat") != t["beat"]:
                    errs.append(f"pulse {name}: anchor beat {at.get('beat')} != {t['beat']}")
        for cue in (scene.get("cues") or {}):
            if cue.startswith("say-") and cue.endswith("-" + t["beat"].lower()):
                errs.append(f"cue {cue}: say-* cue remains for anchored beat {t['beat']}")
    return errs, checked


def main():
    if "--selftest" in sys.argv:
        return selftest()
    args = [a for a in sys.argv[1:] if a != "--selftest"]
    scene = None
    if "--scene" in args:
        i = args.index("--scene"); scene = args[i + 1]; del args[i:i + 2]
    d = args[0] if args else os.path.join(os.path.dirname(__file__), "../../context/audio/onsets")
    errs, warns, clips = [], [], 0
    for f in sorted(glob.glob(os.path.join(d, "*.json"))):
        t = json.load(open(f))
        for c in t.get("clips", []):
            for voice, vd in c.get("voices", {}).items():
                clips += 1
                e, w = check_clip(t["beat"], voice, vd.get("beat_local_clip_start_s"))
                errs += e; warns += w
    if scene:
        se, n = check_scene(scene, d); errs += se
        print(f"scene pulses checked: {n} word-anchored in {scene}")
    for e in errs: print("ERROR ", e)
    for w in warns: print("WARN  ", w)
    print(f"{clips} voice clips, {len(errs)} errors, {len(warns)} warnings")
    return 1 if errs else 0

if __name__ == "__main__":
    sys.exit(main())
