#!/usr/bin/env python3
"""J0075 P054c commit to muse/sz-plans (normal, no force)."""
import json, subprocess, tempfile, os, base64
GH = ["python3", os.path.expanduser("~/workspace/custom-connectors/custom.github-pat/bin/gh.py")]
R = "/repos/hadi-nayebi/hadosh-production-contexts"; PFX = "section-zero/muse-polish/"
L = os.path.expanduser("~/workspace/section-zero/polish/"); J = "plans/jobs/J0075-p054c-alike/"
def gh(*a, body=None):
    if body is not None:
        f = tempfile.NamedTemporaryFile('w', delete=False, suffix='.json'); json.dump(body, f); f.close(); a = a + (f.name,)
    d = json.loads(subprocess.run(GH + list(a), capture_output=True, text=True, check=True).stdout)
    assert d["status"] < 300, d; return d["body"]
head = gh("GET", f"{R}/git/ref/heads/muse/sz-plans")["object"]["sha"]
base_tree = gh("GET", f"{R}/git/commits/{head}")["tree"]["sha"]
E = []
for p in ["plans/plan/PLN-P054c-alike.md", J + "commit.py"]:
    E.append(dict(path=PFX + p, mode="100644", type="blob", content=open(L + p).read()))
for p in [J + "sheet.jpg", J + "crop_ellipse_191.5.png"]:
    b = gh("POST", f"{R}/git/blobs", body=dict(content=base64.b64encode(open(L + p, 'rb').read()).decode(), encoding="base64"))["sha"]
    E.append(dict(path=PFX + p, mode="100644", type="blob", sha=b))
tree = gh("POST", f"{R}/git/trees", body=dict(base_tree=base_tree, tree=E))["sha"]
c = gh("POST", f"{R}/git/commits", body=dict(message="J0075 P054c: PLN-P054c-alike (B029-B030 richer animation: yacht components, 1D echo on 'one number', pair size/history components on 'alike ... in size and in history')", tree=tree, parents=[head]))["sha"]
gh("PATCH", f"{R}/git/refs/heads/muse/sz-plans", body=dict(sha=c, force=False))
print("COMMIT", c, "parent", head)
