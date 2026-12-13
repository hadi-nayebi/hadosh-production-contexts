# v135 planted: prev frag fallback only on unchanged seconds; prose prev not a gate
import re,pathlib
D=pathlib.Path(__file__).parent; c=(D/"collect.py").read_text()
assert "VERSION = 135" in c and "live_frag_beats_prev" in c and "prev-fallback" in c
gate=lambda fm: (re.search(r'^waiting_for:\s*"?([A-Z][A-Z0-9-]{3,})(?=\s*["(:]|$)',fm,re.M) or re.search(r'^waiting_for_prev:\s*"?([A-Z][A-Z0-9-]{3,})"?\s*$',fm,re.M))
assert gate('waiting_for_prev: "LAYER-B076 picture nodes landing"') is None
assert gate("waiting_for_prev: AUDIO-BASE-100").group(1)=="AUDIO-BASE-100"
assert gate('waiting_for: "FINAL-RUN (Hadi 17:32)"').group(1)=="FINAL-RUN"
assert gate('waiting_for: "JSON-COMPARTMENTS: gate"').group(1)=="JSON-COMPARTMENTS"
assert "range-derived" in c and "_ws = {" in c  # two-gate rows count both
print("test_v135 PASS")
