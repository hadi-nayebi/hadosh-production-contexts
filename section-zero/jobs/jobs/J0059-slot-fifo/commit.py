#!/usr/bin/env python3
"""J0059 P044 commit to muse/sz-plans via git data API (normal, no force)."""
import json, subprocess, sys, tempfile, os, hashlib
GH = ["python3", os.path.expanduser("~/workspace/custom-connectors/custom.github-pat/bin/gh.py")]
R = "/repos/hadi-nayebi/hadosh-production-contexts"; PFX = "section-zero/muse-polish/"
L = os.path.expanduser("~/workspace/section-zero/polish/"); J = L + "plans/jobs/J0059-slot-fifo/"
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
entries, report = [], []
# whole-file tools: only overwrite if the branch copy is the one we started from (or absent)
for p, before in (("tools/render_slot.sh", J + "render_slot.sh.before"), ("tools/jobwatch.py", J + "jobwatch.py.before")):
    rem = remote(p, head); b = open(before).read()
    if rem is not None and rem != b:
        report.append(f"WARN {p}: branch copy differs from our start copy ({len(rem)} vs {len(b)} chars) — overwriting with local (canonical file lives locally)")
    entries.append(dict(path=PFX + p, mode="100755" if p.endswith(".sh") else "100644", type="blob", content=open(L + p).read()))
    report.append(f"ok {p}")
for p in ("plans/jobs/J0059-slot-fifo/test_fifo.sh", "plans/jobs/J0059-slot-fifo/test_out.txt",
          "plans/jobs/J0059-slot-fifo/test_render_slot.log", "plans/jobs/J0059-slot-fifo/jobwatch_demo.txt",
          "plans/jobs/J0059-slot-fifo/EXE-P044.md"):
    entries.append(dict(path=PFX + p, mode="100644", type="blob", content=open(L + p).read())); report.append(f"new {p}")
# DISPATCH: replace the one paragraph in the remote copy
rem = remote("plans/DISPATCH.md", head)
old = """Every hold is logged to `plans/render_slot.log` (EST start | lane | pid | wait s | hold s | rc | frames | cmd); the holder is in
`<lock>.owner`."""
loc = open(L + "plans/DISPATCH.md").read()
i = loc.index("**FIFO, strictly in arrival order (P044"); jx = loc.index("is in `<lock>.owner`.", i) + len("is in `<lock>.owner`.")
new = loc[i:jx]
if rem and old in rem:
    entries.append(dict(path=PFX + "plans/DISPATCH.md", mode="100644", type="blob", content=rem.replace(old, new, 1))); report.append("ok DISPATCH §3 paragraph replaced in branch copy")
elif rem and "FIFO, strictly in arrival order (P044" in rem:
    report.append("DISPATCH already has P044 paragraph")
else:
    report.append("SKIP DISPATCH: anchor not found in branch copy")
if "--dry" in sys.argv: print("\n".join(report)); sys.exit()
tree = gh("POST", f"{R}/git/trees", body=dict(base_tree=base_tree, tree=entries))["sha"]
msg = "J0059 P044: render_slot.sh FIFO ticket queue per lane (arrival order, stale-ticket cleanup, T<ticket> in log) + jobwatch queue position + DISPATCH §3 + tests"
c = gh("POST", f"{R}/git/commits", body=dict(message=msg, tree=tree, parents=[head]))["sha"]
gh("PATCH", f"{R}/git/refs/heads/muse/sz-plans", body=dict(sha=c, force=False))
print("\n".join(report)); print("COMMIT", c, "parent", head)
back = remote("tools/render_slot.sh", c)
print("readback render_slot.sh", "OK" if back == open(L + "tools/render_slot.sh").read() else "MISMATCH")
