#!/usr/bin/env python3
"""J0060 P045 commit to muse/sz-plans (normal, no force). Shared docs: apply the same in-place replacements to the branch copies."""
import json, subprocess, sys, tempfile, os
GH = ["python3", os.path.expanduser("~/workspace/custom-connectors/custom.github-pat/bin/gh.py")]
R = "/repos/hadi-nayebi/hadosh-production-contexts"; PFX = "section-zero/muse-polish/"
L = os.path.expanduser("~/workspace/section-zero/polish/"); J = "plans/jobs/J0060-fast-warm/"
def gh(*a, body=None):
    if body is not None:
        f = tempfile.NamedTemporaryFile('w', delete=False, suffix='.json'); json.dump(body, f); f.close(); a = a + (f.name,)
    d = json.loads(subprocess.run(GH + list(a), capture_output=True, text=True, check=True).stdout)
    assert d["status"] < 300, d; return d["body"]
def remote(path, ref):
    tmp = tempfile.mktemp()
    r = subprocess.run(GH + ["get-file", "hadi-nayebi/hadosh-production-contexts", ref, PFX + path, tmp], capture_output=True)
    return open(tmp).read() if r.returncode == 0 and os.path.exists(tmp) else None
head = gh("GET", f"{R}/git/ref/heads/muse/sz-plans")["object"]["sha"]
base_tree = gh("GET", f"{R}/git/commits/{head}")["tree"]["sha"]
E, rep = [], []
def add(path, content, mode="100644"): E.append(dict(path=PFX + path, mode=mode, type="blob", content=content)); rep.append("ok " + path)
add("tools/warm_png.py", open(L + "tools/warm_png.py").read(), "100755")
add(J + "review.py", open(L + J + "review_new/review.py").read())
for f in ("review.py.diff", "PROOF.md", "commit.py", "player_at_proof.txt"): add(J + f, open(L + J + f).read())
# shared docs: copy the edited paragraph/line from local into the branch copy by anchors
def patch(path, start, end):
    loc = open(L + path).read(); rem = remote(path, head)
    i = loc.index(start); k = loc.index(end, i) + len(end); new = loc[i:k]
    if rem is None: rep.append("SKIP (absent on branch) " + path); return
    if new in rem: rep.append("already " + path); return
    # find the old block in the remote by the same start anchor's first 40 chars of the original text
    return new, rem
import re
# DISPATCH: replace the old warm-server bullet
loc = open(L + "plans/DISPATCH.md").read(); rem = remote("plans/DISPATCH.md", head)
i = loc.index("- **Full-size PNG checks go through the warm review server (P045):**"); k = loc.index("**120 s** on the old single lock.", i) + len("**120 s** on the old single lock.")
new = loc[i:k]
m = re.search(r"- The warm review server \(`review\.py serve`.*?on the old single lock\.", rem, re.S)
if m: add("plans/DISPATCH.md", rem[:m.start()] + new + rem[m.end():])
elif new in rem: rep.append("already DISPATCH")
else: rep.append("SKIP DISPATCH: anchor not found")
reps = {
 "plans/playbooks/COMMON.md": ("(`capture2.py --only` before vs after, md5 equal)", "(`tools/warm_png.py … --only` before vs after on the fast lane, md5 equal — DISPATCH §3)"),
 "plans/playbooks/JSON-M.md": ("(`tools/render_slot.sh $PY system/capture/capture2.py <root> - --only <f0..f1> --png-dir /tmp/$J`)", "(`RENDER_LANE=fast RENDER_FRAMES=<n> tools/render_slot.sh $PY ~/workspace/section-zero/polish/tools/warm_png.py <root> - --only <f0..f1> --png-dir plans/jobs/$J/` — warm, md5-identical to capture2, DISPATCH §3)"),
 "plans/playbooks/OBSERVE.md": ("(`capture2.py --only`)", "(`tools/warm_png.py … --only` on the fast lane, DISPATCH §3)"),
 "plans/playbooks/REVIEW.md": ("(`tools/render_slot.sh $PY system/capture/capture2.py <root> - --only f0,...,f1 --png-dir`)", "(`RENDER_LANE=fast RENDER_FRAMES=<n> tools/render_slot.sh $PY ~/workspace/section-zero/polish/tools/warm_png.py <root> - --only f0,...,f1 --png-dir` — warm, md5-identical to capture2; >40 frames: split calls, DISPATCH §3)"),
}
for p, (a, b) in reps.items():
    rem = remote(p, head)
    if rem and a in rem: add(p, rem.replace(a, b, 1))
    elif rem and b in rem: rep.append("already " + p)
    elif rem is None: add(p, open(L + p).read()); rep[-1] += " (absent on branch: added whole local copy)"
    else: rep.append(f"SKIP {p}: anchor not found on branch")
if "--dry" in sys.argv: print("\n".join(rep)); sys.exit()
tree = gh("POST", f"{R}/git/trees", body=dict(base_tree=base_tree, tree=E))["sha"]
msg = "J0060 P045: fast-lane PNG checks via warm review server (review.py png job + film reuse, tools/warm_png.py w/ cold fallback); md5-identical proof, cold 57 s -> warm 8-10 s; DISPATCH §3 + playbooks"
c = gh("POST", f"{R}/git/commits", body=dict(message=msg, tree=tree, parents=[head]))["sha"]
gh("PATCH", f"{R}/git/refs/heads/muse/sz-plans", body=dict(sha=c, force=False))
print("\n".join(rep)); print("COMMIT", c, "parent", head)
print("readback warm_png.py", "OK" if remote("tools/warm_png.py", c) == open(L + "tools/warm_png.py").read() else "MISMATCH")
