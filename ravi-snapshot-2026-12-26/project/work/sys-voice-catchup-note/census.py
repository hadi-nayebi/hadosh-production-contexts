"""Live census: r_voice over live chat-scan + voice-outages.json."""
import os, sys
OPS = os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
import drift_check as D
ctx = D.context()
outages = ctx["voice_outages"]["items"]
print("outage records:", len(outages))
print("with catchup:", sum(1 for o in outages if o.get("catchup")))
print("without catchup:", sum(1 for o in outages if not o.get("catchup")))
findings = D.r_voice(ctx)
print("live VOICE findings:", len(findings))
for f in findings:
    print("-", f["evidence"][:100])
print("drift rules:", len(D.RULES))
