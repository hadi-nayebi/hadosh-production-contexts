#!/usr/bin/env python3
"""Commit this learning run's docs to muse/sz-plans (one guarded commit).
Usage: python3 commit_transitions.py          (dry run, read-only)
       python3 commit_transitions.py --commit  (one commit, force:false)
Local-only helper for the 2026-12-11 18:36 learning run (topic 9 TRANSITIONS).
Modeled on check_sync.py. HQ.json is NOT in this list: it lives on
muse/sz-jobs and reaches the branch via the GITQ-1837 pusher's drift sweep.
"""
import sys, os, json, base64, hashlib, difflib
sys.path.insert(0, os.path.expanduser("~/workspace/custom-connectors/custom.github-pat/bin"))
import gh

R = "/repos/hadi-nayebi/hadosh-production-contexts"
BR = "muse/sz-plans"
PREFIX = "section-zero/muse-polish/"
LOCAL = os.path.expanduser("~/workspace/section-zero/polish/")
FILES = [
    "plans/knowledge/TRANSITIONS.md",
    "plans/knowledge/obs/OBS_transitions_2026-12-11.md",
    "plans/knowledge/obs/transitions_census.py",
    "plans/knowledge/obs/uptake_census.py",
    "plans/knowledge/INDEX.md",
    "plans/knowledge/LEARNING_LOG.md",
    "plans/knowledge/UPTAKE.md",
    "plans/STANDARDS.md",
    "plans/playbooks/STD.md",
    "plans/playbooks/OBSERVE.md",
    "plans/playbooks/REVIEW.md",
    "plans/playbooks/PLAN.md",
    "plans/playbooks/CTX.md",
    "plans/context/WORKER_BRIEF.md",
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
    print(f"{'NEW' if rsha is None else 'CHANGED'} {rel}")
    changed.append((rel, rpath, local))

print(f"\n{len(changed)} files to commit")
if "--commit" not in sys.argv:
    print("dry run only; re-run with --commit to push")
    sys.exit(0)

msg = ("learning loop topic 9: TRANSITIONS.md + transitions census; "
       "STANDARDS §10, Load pointers in STD/OBSERVE/REVIEW/PLAN/CTX/WORKER_BRIEF; "
       "STD.md one-commit-per-job + 1-in-2 review sampling (Hadi 18:47); "
       "uptake census counts TRANSITIONS; INDEX/LEARNING_LOG/UPTAKE rows")
entries = []
for rel, rpath, local in changed:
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
