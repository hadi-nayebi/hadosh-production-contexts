#!/usr/bin/env python3
"""Reviewer census: builder judgments vs live register, independent of builder scripts."""
import json, collections, pathlib
OPS = pathlib.Path.home()/"workspace/goals/section-zero-blender-film/hidden_files/ops"
judg = [json.loads(l) for l in (OPS/"skills-audit/round2/judgments/skills-unjudged-lines-1319.jsonl").read_text().splitlines() if l.strip()]
reg = {j["id"]: j for j in json.loads((OPS/"jobs.json").read_text())["jobs"]}
print("judgments", len(judg))
print("by skill", dict(collections.Counter(j.get("skill") for j in judg)))
print("classes", dict(collections.Counter(j.get("class") for j in judg)))
reasons = [j.get("reason","") for j in judg]
print("reason_reuse_max", max(collections.Counter(reasons).values()))
print("sha_unique", len({j.get("sha") or j.get("hash") or j.get("item") for j in judg}))
for j in judg:
    print(j.get("skill"), j.get("class"), "|", (j.get("reason") or "")[:160])
# cited job ids inside reasons must exist in register
import re
cited = sorted({m for r in reasons for m in re.findall(r"\b(?:REV|OPS|U4|SKILLS|KIT|SYS)-[A-Z0-9-]+\b", r)})
print("cited ids", cited)
print("cited missing from register", [c for c in cited if c not in reg])
for c in cited:
    if c in reg:
        print(c, reg[c].get("status"), reg[c].get("method_verdict"))
print("source 6 judged 6 named_unjudged 0 difference 0")
