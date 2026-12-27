#!/usr/bin/env python3
"""Census for SYS-UNSEEN-SPELLINGS-GAP. cwd = OPS.

Fails (known-bad) while the worker_review critical list names unseen
spellings without the census+plant procedure, or while the gap key has
no census-bound baseline. Passes only when both landed.
"""
import json, os, re, sys

OPS = os.environ.get("SZ_OPS") or os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops")
SKILL = os.environ.get("SZ_SKILL") or os.path.expanduser(
    "~/workspace/custom-skills/worker_review/SKILL.md")
KEY = "worker review critical unseen spellings"

def canon(k):
    return " ".join(re.sub(r"[^a-z0-9]+", " ", k.lower()).split())

rows = [json.loads(l) for l in open(os.path.join(OPS, "review-archive.jsonl"))
        if l.strip()]
mine = [r for r in rows if canon(str(r.get("repeat_key", ""))) == KEY]
print(f"archive rows repeat_key unseen-spellings: {len(mine)}")
for r in mine:
    print(f"  {r.get('t')} {r.get('review')} disposition={r.get('disposition')}")

skill = open(SKILL).read()
# The critical-list item for check/gate/classifier jobs.
m = re.search(r"^- Check, gate, classifier.*$", skill, re.M)
item = m.group(0) if m else ""
required = {
    "live census of the source the enumeration claims":
        "live census" in item,
    "spellings outside the claimed set named":
        "outside the claimed set" in item,
    "underscore/joined/case variants named":
        all(w in item for w in ("underscore", "joined", "case")),
    "prefix/receiver pattern probe named":
        "prefix" in item and "receiver" in item,
    "reviewer plants at least one unseen spelling/shape":
        "at least one unseen" in item,
    "census + plant recorded in review evidence":
        "records the census" in item and "plant result" in item,
}
problems = []
for name, ok in required.items():
    print(f"critical-list procedure [{name}]: {'present' if ok else 'MISSING'}")
    if not ok:
        problems.append(f"missing procedure: {name}")

base = json.load(open(os.path.join(OPS, "review-method/gap-baselines.json")))
e = base.get(KEY)
print(f"baseline entry for {KEY!r}: {e}")
if not isinstance(e, dict):
    problems.append("no baseline entry for unseen-spellings key")
else:
    if e.get("fix_job") != "SYS-UNSEEN-SPELLINGS-GAP":
        problems.append(f"baseline fix_job {e.get('fix_job')!r} != this job")
    # count_at_fix must equal rows at/before baseline t (archive_report
    # validates this too; here it is the census binding).
    at = sum(1 for r in mine if str(r.get("t", "")) <= str(e.get("t", "")))
    print(f"rows at/before baseline t: {at}; count_at_fix: {e.get('count_at_fix')}")
    if e.get("count_at_fix") != at:
        problems.append("count_at_fix does not equal census at baseline t")

if problems:
    print("CENSUS FAIL:")
    for p in problems:
        print(f"  - {p}")
    sys.exit(1)
print("CENSUS PASS: procedure in critical list + baseline bound at census")
