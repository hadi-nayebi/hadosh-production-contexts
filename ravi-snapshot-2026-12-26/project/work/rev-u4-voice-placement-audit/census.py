#!/usr/bin/env python3
"""Reviewer census + unseen plants + window-path probe for REV-U4-VOICE-PLACEMENT-AUDIT."""
import importlib.util, json, os, re, sys
import numpy as np
spec = importlib.util.spec_from_file_location(
    "audit", os.path.join(os.path.dirname(os.path.abspath(__file__)), "scratch/audit.py"))
audit = importlib.util.module_from_spec(spec); spec.loader.exec_module(audit)
PROJ = audit.PROJ

# census: every file recursive + every take id, synonym tokens outside claimed set
SYN = re.compile(r"dialogue|speech|fx|audio|sound|mix|master|stem|vocal|announce", re.I)
files = audit.file_census()
outside = [(r, role) for r, role in files if SYN.search(r) and role == "other"]
for rel, role in files: print(f"file {rel} {role}")
print(f"files {len(files)} synonym_outside {len(outside)} {outside}")
meta = json.load(open(f"{PROJ}/unit4-ravi-v2/work/audio/u4-v2.json"))
ids = [t["id"] for t in meta["takes"]]
print(f"take ids {len(ids)} roles {sorted(set(audit.classify(i) for i in ids))} ids {ids}")
print(f"count_outside {len(outside)}")

# unseen plants through classify+judge (not in builder known-bad)
plants = ["B040.1", "B36", "dialogue.wav", "u4-v2-voice2.wav",
          "u4-v2-effects2.wav", "speech-stem.wav", "effect-segment-x"]
for p in plants:
    role = audit.classify(p)
    print(f"PLANT {p} role {role} verdict {audit.judge(role, 692, 775, 694.3, 743.2)}")

# window-path probe: plant speech starting 10 f BEFORE B040 (f682) through
# the real audit_u4 measurement path by replacing its speech-hop source.
orig = audit.speech_hops
def planted(path, threshold=0.03):
    speech, total = orig(path, threshold)
    s = speech.copy()
    a = int(round((682 - 1) / 30 * 100)); b = int(round((694 - 1) / 30 * 100))
    s[a:b] = True  # continuous speech f682..f694, i.e. B040 voice 10 f early
    return s, total
audit.speech_hops = planted
rows, unplaced, *_ = audit.audit_u4()
audit.speech_hops = orig
for r in rows:
    if r["id"] in ("B039", "B040"):
        print(f"WINDOW-PLANT early-voice {r['id']} onset_off {r['onset_off_f']:+.2f} "
              f"margin {r['end_margin_f']:.2f} verdict {r['verdict']}")
print(f"WINDOW-PLANT unplaced {unplaced}")
# overrun plant: speech continuous across B040->B041 boundary f775
def planted2(path, threshold=0.03):
    speech, total = orig(path, threshold)
    s = speech.copy()
    a = int(round((740 - 1) / 30 * 100)); b = int(round((790 - 1) / 30 * 100))
    s[a:b] = True
    return s, total
audit.speech_hops = planted2
rows2, unplaced2, *_ = audit.audit_u4()
audit.speech_hops = orig
for r in rows2:
    if r["id"] in ("B040", "B041"):
        print(f"WINDOW-PLANT overrun {r['id']} onset_off {r['onset_off_f']:+.2f} "
              f"margin {r['end_margin_f']:.2f} verdict {r['verdict']}")

# independent sample-level check: shutter onset/peak, voice first speech
sr, mono, chans = audit.load_mono(f"{PROJ}/unit4-ravi-v2/work/audio/u4-v2-effects.wav")
nz = np.flatnonzero(np.abs(chans).max(axis=1) > 1e-6)
print(f"effects sr {sr} dur_s {len(mono)/sr:.3f} nonzero {len(nz)} "
      f"onset_f {1+nz[0]/sr*30:.2f} end_f {1+(nz[-1]+1)/sr*30:.2f} "
      f"peak_f {1+int(np.abs(chans).max(axis=1).argmax())/sr*30:.2f}")
sr2, vmono, vch = audit.load_mono(f"{PROJ}/unit4-ravi-v2/work/audio/u4-v2-voice.wav")
print(f"voice sr {sr2} dur_s {len(vmono)/sr2:.3f} frames {len(vmono)/sr2*30:.1f}")
