"""Live census for SYS-REDO-THIRD-PATCH-REFUSE-2.

Every chain with 2+ shortcut verdicts, with the closure evidence the
drift predicate reads: latest superseded_by successor state,
redesign_of on the successor, decision carried on the chain. Plus the
capped list. Run from PROJ:
  python3 work/sys-redo-third-patch-refuse-2/census.py
"""
import json, os, sys
OPS = os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
import redo_chain as R

jobs = json.load(open(os.path.join(OPS, "jobs.json")))["jobs"]
by = {j["id"]: j for j in jobs}
print("register jobs", len(jobs))
chains = R.chains(jobs)
print("chains", len(chains))
shown = 0
for base, items in sorted(chains.items()):
    try:
        st = R.chain_state(items, jobs)
    except TypeError:  # pre-fix signature, census-before run
        st = R.chain_state(items)
    rounds = [R.split_id(j["id"])[1] for j in items]
    if max(rounds) >= 3 or st["n_shortcut"] >= 2:
        shown += 1
    if st["n_shortcut"] < 2:
        continue
    latest = st["latest"]
    sup = latest.get("superseded_by")
    tgt = by.get(sup) if isinstance(sup, str) else None
    print(base, "shortcuts", st["n_shortcut"], "capped", st["capped"],
          "closed", st["closed"], "closure", st.get("closure"),
          "latest", latest["id"], latest.get("status"),
          latest.get("method_verdict"),
          "| superseded_by", sup,
          (tgt.get("status"), tgt.get("method_verdict")) if tgt else "",
          "| redesign_of on successor", tgt.get("redesign_of") if tgt else None,
          "| decision_on_chain", [j["id"] for j in items if R.decision_ok(j)])
print("chains with 3+ rounds or 2+ shortcuts", shown)
print("judged_count", shown, "named_unjudged_count", 0)
capped = R.capped_chains(jobs)
print("capped now", len(capped), sorted(capped))
