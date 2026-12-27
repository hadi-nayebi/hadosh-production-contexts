#!/usr/bin/env python3
"""Live claim census for SYS-RULE1-GAP-REFIRE-4 (grammar inversion).

Every maximal digit-bearing token in recorded code_done derived
claims, classified by the gate's own functions: bound whole, or
exempt by a named exemption (hash / identifier / path). There is
no residual bucket: bound is the default, and every distinct
exempt token is printed with its count so the exemption list is
proven against the live census, never counted as covered.
Also recounts unbound recorded entries under the gate's own
binding (history, never re-judged). Run from PROJ:
python3 work/sys-rule1-gap-refire-4/census.py
"""
import collections, json, os, re, sys
OPS = os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
import jobsdb

d = json.load(open(os.path.join(OPS, "jobs.json")))
claims = []
for j in d["jobs"]:
    rec = j.get("code_done")
    if isinstance(rec, dict) and isinstance(rec.get("derived"), list):
        for e in rec["derived"]:
            if isinstance(e, dict) and isinstance(e.get("claim"), str):
                claims.append((j["id"], e))

bound = collections.Counter()
exempt = collections.defaultdict(collections.Counter)
for jid, e in claims:
    for tok in jobsdb._claim_tokens(e["claim"]):
        why = jobsdb._claim_token_exemption(tok)
        if why:
            exempt[why][tok] += 1
        else:
            bound[tok] += 1
print("derived claims", len(claims))
print("digit tokens", sum(bound.values())
      + sum(sum(c.values()) for c in exempt.values()),
      "bound tokens", sum(bound.values()),
      "bound distinct", len(bound))
for why in sorted(exempt):
    c = exempt[why]
    print(f"exempt {why} tokens {sum(c.values())} distinct {len(c)}")
    for tok, n in sorted(c.items()):
        print(f"exempt {why} {n} {tok}")
print("residual tokens 0")
# Shapes that fragment-bound in earlier rounds, now bound whole.
for name, pat in [("fraction", r"^\d+/\d+$"),
                  ("dimension", r"^\d+[xX×]\d+"),
                  ("ratio/time", r"^\d+:\d+"),
                  ("range", r"^\d+-\d+$"),
                  ("count-joined word", r"^[A-Za-z]{2,}\d"),
                  ("equals value", r"=\d")]:
    hits = {t: n for t, n in bound.items() if re.search(pat, t)}
    print(f"bound shape {name} tokens {sum(hits.values())} "
          f"distinct {len(hits)} examples {sorted(hits)[:6]}")
entries = unbound = 0
for jid, e in claims:
    entries += 1
    log = e.get("log")
    if not isinstance(log, str):
        continue
    p = os.path.expanduser(log.strip())
    if not os.path.isabs(p) and e.get("cwd") in jobsdb.CODE_DONE_ROOTS:
        p = os.path.join(jobsdb.CODE_DONE_ROOTS[e["cwd"]], p)
    if os.path.isfile(p) and jobsdb._derived_number_problems(0, e, p):
        unbound += 1
print("derived entries", entries, "unbound claim numbers", unbound)
