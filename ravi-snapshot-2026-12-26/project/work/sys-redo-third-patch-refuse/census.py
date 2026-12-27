"""Live census for SYS-REDO-THIRD-PATCH-REFUSE.

Every chain (redo_chain.chains grouping) with 3+ rounds or 2+
shortcut verdicts: rounds, shortcut count, decision fields carried
per entry, capped/closed state. Plus decision-field spelling census
over the whole register. Run from OPS:
  python3 ~/workspace/projects/section-zero-blender/work/sys-redo-third-patch-refuse/census.py
"""
import collections, json, os, sys
OPS = os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
import redo_chain as R

jobs = json.load(open(os.path.join(OPS, "jobs.json")))["jobs"]
print("register jobs", len(jobs))
fields = collections.Counter()
for j in jobs:
    for k in j:
        if "rescope" in k or "redesign" in k:
            fields[k] += 1
print("decision-field spellings", dict(sorted(fields.items())))
chains = R.chains(jobs)
print("chains", len(chains))
shown = 0
for base, items in sorted(chains.items()):
    st = R.chain_state(items)
    rounds = [R.split_id(j["id"])[1] for j in items]
    if max(rounds) >= 3 or st["n_shortcut"] >= 2:
        shown += 1
        dec = [j["id"] for j in items if R.decision_ok(j)]
        print(base, "rounds", rounds, "shortcuts", st["n_shortcut"],
              "decision_on", dec, "capped", st["capped"],
              "closed", st["closed"],
              "latest", st["latest"]["id"], st["latest"].get("status"))
print("chains with 3+ rounds or 2+ shortcuts", shown)
capped = R.capped_chains(jobs)
print("capped now", len(capped), sorted(capped))
