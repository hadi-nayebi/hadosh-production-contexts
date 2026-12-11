#!/usr/bin/env python3
"""J0081: (1) live review.py -> branch muse/sz-tool-locksafe off live head; (2) tools + restart + DISPATCH + tests -> muse/sz-plans."""
import json, subprocess, sys, tempfile, os
GH = ["python3", os.path.expanduser("~/workspace/custom-connectors/custom.github-pat/bin/gh.py")]
R = "/repos/hadi-nayebi/hadosh-production-contexts"; PFX = "section-zero/muse-polish/"
L = os.path.expanduser("~/workspace/section-zero/polish/"); J = L + "plans/jobs/J0081-lockleak/"
def gh(*a, body=None):
    if body is not None:
        f = tempfile.NamedTemporaryFile('w', delete=False, suffix='.json'); json.dump(body, f); f.close(); a = a + (f.name,)
    d = json.loads(subprocess.run(GH + list(a), capture_output=True, text=True, check=True).stdout)
    assert d["status"] < 300, d; return d["body"]
def remote(path, ref):
    tmp = tempfile.mktemp()
    r = subprocess.run(GH + ["get-file", "hadi-nayebi/hadosh-production-contexts", ref, PFX + path, tmp], capture_output=True)
    return open(tmp).read() if r.returncode == 0 and os.path.exists(tmp) else None
def commit(branch, entries, msg, base=None):
    head = gh("GET", f"{R}/git/ref/heads/{branch}")["object"]["sha"] if base is None else base
    bt = gh("GET", f"{R}/git/commits/{head}")["tree"]["sha"]
    tree = gh("POST", f"{R}/git/trees", body=dict(base_tree=bt, tree=entries))["sha"]
    c = gh("POST", f"{R}/git/commits", body=dict(message=msg, tree=tree, parents=[head]))["sha"]
    return head, c
step = sys.argv[1]
if step == "live":
    live = gh("GET", f"{R}/git/ref/heads/muse/section-zero-polish")["object"]["sha"]
    rp = "system/capture/review.py"
    rem = remote(rp, live); before = open(J + "review.py.before").read()
    assert rem == before, "live review.py differs from our start copy"
    new = open(L + "pipeline/wt/" + rp).read()
    br = "muse/sz-tool-locksafe"
    st = json.loads(subprocess.run(GH + ["GET", f"{R}/git/ref/heads/{br}"], capture_output=True, text=True).stdout)["status"]
    if st != 200: gh("POST", f"{R}/git/refs", body=dict(ref=f"refs/heads/{br}", sha=live))
    head, c = commit(br, [dict(path=PFX + rp, mode="100644", type="blob", content=new)],
                     "J0081 review.py serve: close inherited render-lock fds and refuse to start inside a render_slot hold")
    gh("PATCH", f"{R}/git/refs/heads/{br}", body=dict(sha=c, force=False))
    print("BRANCH", br, "COMMIT", c, "parent", head, "readback", "OK" if remote(rp, c) == new else "MISMATCH")
elif step == "plans":
    head = gh("GET", f"{R}/git/ref/heads/muse/sz-plans")["object"]["sha"]
    ents = []
    rs = remote("tools/render_slot.sh", head); b = open(J + "render_slot.sh.before").read()
    if rs is not None and rs != b: print("WARN branch render_slot.sh differs from start copy; local is canonical")
    ents.append(dict(path=PFX + "tools/render_slot.sh", mode="100755", type="blob", content=open(L + "tools/render_slot.sh").read()))
    ents.append(dict(path=PFX + "plans/jobs/J0067-warm-activate/restart.sh", mode="100755", type="blob", content=open(L + "plans/jobs/J0067-warm-activate/restart.sh").read()))
    for p in ("test_lockleak.sh", "test_out.txt", "EXE-J0081.md"):
        ents.append(dict(path=PFX + "plans/jobs/J0081-lockleak/" + p, mode="100644", type="blob", content=open(J + p).read()))
    # DISPATCH: swap the restart line in the branch copy
    d = remote("plans/DISPATCH.md", head)
    old = "Restart after a VM reboot: `RENDER_LANE=heavy tools/render_slot.sh bash plans/jobs/J0067-warm-activate/restart.sh`."
    new = ("Restart after a VM reboot: `bash plans/jobs/J0067-warm-activate/restart.sh` — OUTSIDE render_slot (J0081: a server "
           "started inside a hold inherited the heavy lock and blocked every render ~8 min; render_slot now runs commands with "
           "fd 9 closed and `review.py serve` refuses to start holding a render lock).")
    if d and old in d: ents.append(dict(path=PFX + "plans/DISPATCH.md", mode="100644", type="blob", content=d.replace(old, new, 1))); print("DISPATCH: restart line replaced")
    elif d and "J0067-warm-activate/restart.sh" in d: print("DISPATCH: branch has a different restart line — appending note"); ents.append(dict(path=PFX + "plans/DISPATCH.md", mode="100644", type="blob", content=d.rstrip("\n") + "\n- Warm server restart (J0081): " + new.split(": ",1)[1] + "\n"))
    else: print("DISPATCH: branch copy has no restart line — appending"); ents.append(dict(path=PFX + "plans/DISPATCH.md", mode="100644", type="blob", content=(d or "").rstrip("\n") + "\n- Warm server restart (J0081): " + new.split(": ",1)[1] + "\n"))
    h, c = commit("muse/sz-plans", ents, "J0081 render-lock fd leak fix: render_slot runs commands with fd 9 closed; warm-server restart outside the slot; DISPATCH; tests", base=head)
    gh("PATCH", f"{R}/git/refs/heads/muse/sz-plans", body=dict(sha=c, force=False))
    print("PLANS COMMIT", c, "parent", h, "readback", "OK" if remote("tools/render_slot.sh", c) == open(L + "tools/render_slot.sh").read() else "MISMATCH")
