#!/usr/bin/env python3
import json, subprocess, tempfile, os
GH = ["python3", os.path.expanduser("~/workspace/custom-connectors/custom.github-pat/bin/gh.py")]
R = "/repos/hadi-nayebi/hadosh-production-contexts"; PFX = "section-zero/muse-polish/"
L = os.path.expanduser("~/workspace/section-zero/polish/"); J = "plans/jobs/J0088-script-lock/"
def gh(*a, body=None):
    if body is not None:
        f = tempfile.NamedTemporaryFile('w', delete=False, suffix='.json'); json.dump(body, f); f.close(); a = a + (f.name,)
    d = json.loads(subprocess.run(GH + list(a), capture_output=True, text=True, check=True).stdout)
    assert d["status"] < 300, d; return d["body"]
head = gh("GET", f"{R}/git/ref/heads/muse/sz-plans")["object"]["sha"]
base_tree = gh("GET", f"{R}/git/commits/{head}")["tree"]["sha"]
files = ["plans/plan/VOICE_BATCH_arc-v4.md","plans/jobs/J0057-wording-context/changes.py","plans/jobs/J0057-wording-context/order.json"] + [J+f for f in ["diff.py","apply.py","commit.py"]]
E = [dict(path=PFX + p, mode="100644", type="blob", content=open(L + p).read()) for p in files]
tree = gh("POST", f"{R}/git/trees", body=dict(base_tree=base_tree, tree=E))["sha"]
c = gh("POST", f"{R}/git/commits", body=dict(message="J0088 P065 script lock: VOICE_BATCH + whole-narration source data = final_script.json (B007 B015 B027 B030 B099)", tree=tree, parents=[head]))["sha"]
gh("PATCH", f"{R}/git/refs/heads/muse/sz-plans", body=dict(sha=c, force=False))
print("COMMIT", c, "parent", head)
