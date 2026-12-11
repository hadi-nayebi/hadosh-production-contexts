#!/usr/bin/env python3
"""J0099 P090: one normal commit on muse/sz-plans (git data API, no force). Playbooks/DISPATCH: local copy is canonical
(remote diffs checked by hand before running: only P090 edits). Files absent on remote are added."""
import json, subprocess, tempfile, os, sys
GH = ["python3", os.path.expanduser("~/workspace/custom-connectors/custom.github-pat/bin/gh.py")]
R = "/repos/hadi-nayebi/hadosh-production-contexts"; PFX = "section-zero/muse-polish/"
L = os.path.expanduser("~/workspace/section-zero/polish/")
def gh(*a, body=None):
    if body is not None:
        f = tempfile.NamedTemporaryFile('w', delete=False, suffix='.json'); json.dump(body, f); f.close(); a = a + (f.name,)
    d = json.loads(subprocess.run(GH + list(a), capture_output=True, text=True, check=True).stdout)
    assert d["status"] < 300, d; return d["body"]
files = sys.argv[1:]
head = gh("GET", f"{R}/git/ref/heads/muse/sz-plans")["object"]["sha"]
base_tree = gh("GET", f"{R}/git/commits/{head}")["tree"]["sha"]
entries = [dict(path=PFX + p, mode="100644", type="blob", content=open(L + p).read()) for p in files]
tree = gh("POST", f"{R}/git/trees", body=dict(base_tree=base_tree, tree=entries))["sha"]
msg = ("J0099 P090 job composition layer: atomic playbooks (ASSET-ADD/SWAP/FLIP, PULSE-ADD, LABEL-EDIT, CUE-RETIME; "
       "JSON-1/ASSET-REMOVE targets), COMPOSITE.md, lesson step + condense every 5 (COMMON §5), DISPATCH §6 ledger rules, "
       "ATOMIC_MEDIANS.md, P060 rewritten as composite")
c = gh("POST", f"{R}/git/commits", body=dict(message=msg, tree=tree, parents=[head]))["sha"]
gh("PATCH", f"{R}/git/refs/heads/muse/sz-plans", body=dict(sha=c, force=False))
print(c, "parent", head, len(entries), "files")
