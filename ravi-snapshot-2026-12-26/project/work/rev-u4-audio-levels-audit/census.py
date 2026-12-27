#!/usr/bin/env python3
"""Reviewer census + unseen plants for U4-AUDIO-LEVELS-AUDIT."""
import hashlib, importlib.util, os
import numpy as np
from scipy.io import wavfile
PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
spec = importlib.util.spec_from_file_location(
    "audit", f"{PROJ}/work/u4-audio-levels-audit/audit.py")
A = importlib.util.module_from_spec(spec); spec.loader.exec_module(A)

# live census re-derivation + non-wav audio outside the .wav universe
cen = A.census()
from collections import Counter
print("census", len(cen), dict(Counter(r for _, r in cen)))
exts = {".mp3", ".flac", ".aac", ".m4a", ".ogg", ".aif", ".aiff"}
nonwav = []
for d in ("unit4-ravi-v2/work/audio", "clean-music/units", "unit3-build/audio"):
    for r, _, fs in os.walk(os.path.join(PROJ, d)):
        for f in fs:
            if os.path.splitext(f)[1].lower() in exts:
                nonwav.append(os.path.relpath(os.path.join(r, f), PROJ))
print("nonwav_audio_outside_universe", len(nonwav), nonwav)

# synonym census: audio-role words in live basenames outside exact roles
syn = ("narration", "dialogue", "soundtrack", "sfx", "stem", "ambience",
       "score", "voice", "music", "bed", "mix", "effect", "shutter")
outside = [(rel, role) for rel, role in cen
           if role == "other" and any(s in os.path.basename(rel).lower()
                                      for s in syn)]
print("synonym count_outside", len(outside), outside)
for rel in ("unit4-ravi-v2/work/audio/u4-narration.wav",
            "unit4-ravi-v2/work/audio/u4-dialogue.wav",
            "clean-music/units/u4-soundtrack.wav",
            "unit4-ravi-v2/work/audio/u4-sfx.wav",
            "unit4-ravi-v2/work/audio/u4-v2-voice.wav ",
            "unit4-ravi-v2/work/audio/./u4-v2-voice.wav"):
    print("plant classify", repr(rel), A.classify(rel))

# judged-but-never-loaded ref-music-copy vs measured ref bed
def md5(p):
    return hashlib.md5(open(os.path.join(PROJ, p), "rb").read()).hexdigest()
print("ref_music_copy_md5", md5("unit3-build/audio/u3-gen-music-bed.wav"))
print("ref_bed_md5", md5("clean-music/units/u3-clean-bed.wav"))

# sample rates / shapes of every judged bed (audit discards sr)
for rel, role in cen:
    if role in A.ROLES.values():
        sr, x = wavfile.read(os.path.join(PROJ, rel))
        print("judged", role, rel, "sr", sr, "shape", x.shape, x.dtype)

# reviewer judge plants the builder did not contain
for name, x in (("empty", np.zeros((0, 2))),
                ("silent", np.zeros((48000, 2))),
                ("inf", np.full((100, 2), np.inf)),
                ("one-channel-hot", np.column_stack(
                    [np.full(100, 0.99), np.zeros(100)]))):
    m = A.measure(x)
    print("plant judge", name, "peak", m["peak"], "rms_db", m["rms_db"],
          "verdict", A.judge(m))
# silent music under speech: ratio verdict path
t = np.arange(48000 * 2) / 48000
voice = (0.5 * np.sin(2 * np.pi * 220 * t))[:, None] * np.ones((1, 2))
rows = A.beat_levels(voice, np.zeros_like(voice),
                     [{"id": "B001", "v2_frame": 1}], 61)
print("plant silent-bed ratio_db", rows[0]["ratio_db"], rows[0]["verdict"])
