#!/usr/bin/env python3
"""Check local learning-loop files against muse/sz-plans before committing.
Usage: python3 check_sync.py   (read-only; prints diffs)
Then:  python3 check_sync.py --commit   (one guarded commit, force:false)
"""
import sys, os, json, base64, hashlib, difflib, subprocess
sys.path.insert(0, os.path.expanduser("~/workspace/custom-connectors/custom.github-pat/bin"))
import gh

R = "/repos/hadi-nayebi/hadosh-production-contexts"
BR = "muse/sz-plans"
PREFIX = "section-zero/muse-polish/"
LOCAL = os.path.expanduser("~/workspace/section-zero/polish/")
FILES = [
    "plans/knowledge/DENSITY.md",
    "plans/knowledge/obs/OBS_density_2026-12-11.md",
    "plans/knowledge/obs/events_census.py",
    "plans/knowledge/LEARNING_LOG.md",
    "plans/STANDARDS.md",
    "plans/playbooks/PLAN.md",
    "plans/playbooks/OBSERVE.md",
    "plans/playbooks/REVIEW.md",
    "plans/playbooks/JSON-P.md",
    "plans/playbooks/PULSE-ADD.md",
    "plans/QUEUE.md",
    "plans/jobs/pending/P143.md",
    # TIMINGS.md is local-only (running log; never on the branch — the
    # pacing run did not commit it either). check_sync.py itself is also
    # local-only (one-off commit helper for this run).
]

def blob_sha(data: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()

def c(m, p, b=None):
    st, res = gh.call(m, p, b)
    if st >= 300:
        raise SystemExit(f"{m} {p} -> {st} {json.dumps(res)[:400]}")
    return res

head = c("GET", f"{R}/git/ref/heads/{BR}")["object"]["sha"]
commit = c("GET", f"{R}/git/commits/{head}")
base_tree = commit["tree"]["sha"]
tree = c("GET", f"{R}/git/trees/{base_tree}?recursive=1")
remote = {t["path"]: t["sha"] for t in tree["tree"] if t["type"] == "blob"}
print("branch head:", head[:7], "blobs:", len(remote))

changed = []
for rel in FILES:
    local = open(os.path.join(LOCAL, rel), "rb").read()
    rpath = PREFIX + rel
    lsha = blob_sha(local)
    rsha = remote.get(rpath)
    if rsha == lsha:
        print(f"same    {rel}")
        continue
    if rsha is None:
        print(f"NEW     {rel}")
        changed.append((rel, rpath, local, None))
        continue
    blob = c("GET", f"{R}/git/blobs/{rsha}")
    rdata = base64.b64decode(blob["content"])
    diff = list(difflib.unified_diff(rdata.decode().splitlines(), local.decode().splitlines(),
                                     fromfile="branch/" + rel, tofile="local/" + rel, lineterm=""))
    print(f"CHANGED {rel} ({len(diff)} diff lines)")
    for line in diff[:60]:
        print("   " + line)
    changed.append((rel, rpath, local, rsha))

print(f"\n{len(changed)} files to commit")
if "--commit" not in sys.argv:
    print("dry run only; re-run with --commit to push")
    sys.exit(0)

msg = ("learning loop topic 2: DENSITY.md + event census; "
       "STANDARDS §3 sourced cap, Load pointers in PLAN/OBSERVE/REVIEW/JSON-P/PULSE-ADD; "
       "P143 (also syncs local-ahead REVIEW/QUEUE/STANDARDS edits)")
entries = []
for rel, rpath, local, _rsha in changed:
    b = c("POST", f"{R}/git/blobs", {"content": base64.b64encode(local).decode(), "encoding": "base64"})
    assert b["sha"] == blob_sha(local), rel
    entries.append({"path": rpath, "mode": "100644", "type": "blob", "sha": b["sha"]})
new_tree = c("POST", f"{R}/git/trees", {"base_tree": base_tree, "tree": entries})
new_commit = c("POST", f"{R}/git/commits",
               {"message": msg, "tree": new_tree["sha"], "parents": [head]})
st, res = gh.call("PATCH", f"{R}/git/refs/heads/{BR}",
                  {"sha": new_commit["sha"], "force": False})
if st >= 300:
    print("REF UPDATE FAILED (head moved?):", st, json.dumps(res)[:400])
    print("commit created but ref not moved:", new_commit["sha"])
    print("DO NOT RETRY blindly; re-read head and re-run.")
    sys.exit(1)
print("committed:", new_commit["sha"])
print("https://github.com/hadi-nayebi/hadosh-production-contexts/commit/" + new_commit["sha"])
