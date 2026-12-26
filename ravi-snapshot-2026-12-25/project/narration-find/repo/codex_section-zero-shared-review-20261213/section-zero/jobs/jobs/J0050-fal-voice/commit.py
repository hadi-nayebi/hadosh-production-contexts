#!/usr/bin/env python3
"""J0050 commit to muse/sz-plans via git data API (no force). New files from local; shared files = remote content + our inserted lines."""
import json, subprocess, base64, sys, tempfile, os
GH = ["python3", os.path.expanduser("~/workspace/custom-connectors/custom.github-pat/bin/gh.py")]
R = "/repos/hadi-nayebi/hadosh-production-contexts"
PFX = "section-zero/muse-polish/"
L = os.path.expanduser("~/workspace/section-zero/polish/")
def gh(*a, body=None):
    if body is not None:
        f = tempfile.NamedTemporaryFile('w', delete=False, suffix='.json'); json.dump(body, f); f.close(); a = a + (f.name,)
    out = subprocess.run(GH + list(a), capture_output=True, text=True, check=True).stdout
    d = json.loads(out); assert d["status"] < 300, d; return d["body"]
def remote(path, ref):
    tmp = tempfile.mktemp()
    subprocess.run(GH + ["get-file", "hadi-nayebi/hadosh-production-contexts", ref, PFX + path, tmp], check=True, capture_output=True)
    return open(tmp).read()
new_files = ["plans/observe/OBS_fal-voice.md", "plans/knowledge/VOICE_FAL.md",
             "plans/jobs/J0050-fal-voice/analyse_takes.py", "plans/jobs/J0050-fal-voice/analysis.txt"]
# shared files: (path, our inserted line(s)) — insert into remote copy right where it sits locally (after the preceding local line)
shared = ["plans/playbooks/AUD-V.md", "plans/playbooks/COMMON.md", "plans/playbooks/PLAN.md", "plans/DISPATCH.md", "plans/plan/VOICE_BATCH_arc-v4.md"]
head = gh("GET", f"{R}/git/ref/heads/muse/sz-plans")["object"]["sha"]
base_tree = gh("GET", f"{R}/git/commits/{head}")["tree"]["sha"]
entries = []
for p in new_files:
    entries.append(dict(path=PFX + p, mode="100644", type="blob", content=open(L + p).read()))
report = []
for p in shared:
    loc = open(L + p).read().split("\n")
    try:
        rem = remote(p, head)
    except Exception:
        entries.append(dict(path=PFX + p, mode="100644", type="blob", content=open(L + p).read()))
        report.append(f"new {p}: not on branch yet, added local copy"); continue
    remlines = rem.split("\n")
    ours = [i for i, l in enumerate(loc) if ("VOICE_FAL" in l) and l not in remlines]
    for i in ours:
        line = loc[i]
        prev = loc[i-1] if i > 0 else None
        nxt = loc[i+1] if i+1 < len(loc) else None
        if prev is not None and prev in remlines:
            remlines.insert(remlines.index(prev) + 1, line)
        elif nxt is not None and nxt in remlines:
            remlines.insert(remlines.index(nxt), line)
        else:
            report.append(f"SKIP {p}: anchor not found for: {line[:60]}"); continue
        report.append(f"ok {p}: +1 line")
    # AUD-V step-3 sentence edit (in-line append)
    if p.endswith("AUD-V.md"):
        old = "   (transcribe the range with whisper and diff against the Doc text)."
        if old in remlines:
            remlines[remlines.index(old)] = old + " New takes: run the VOICE_FAL receiving checklist."
    entries.append(dict(path=PFX + p, mode="100644", type="blob", content="\n".join(remlines)))
if "--dry" in sys.argv:
    print("\n".join(report)); sys.exit()
tree = gh("POST", f"{R}/git/trees", body=dict(base_tree=base_tree, tree=entries))["sha"]
msg = "J0050 P038: fal/Chatterbox voice study (OBS_fal-voice) + knowledge/VOICE_FAL.md (house recipe, HQ template, receiving checklist, fal-only-for-final) + playbook pointers"
c = gh("POST", f"{R}/git/commits", body=dict(message=msg, tree=tree, parents=[head]))["sha"]
gh("PATCH", f"{R}/git/refs/heads/muse/sz-plans", body=dict(sha=c, force=False))
print("\n".join(report)); print("COMMIT", c, "parent", head)
# read back
for p in new_files[:2]:
    assert remote(p, c) == open(L + p).read(), p
print("readback ok")
