#!/usr/bin/env python3
"""Live claim-spelling census for SYS-RULE1-GAP-REFIRE-2.

Enumerates every number-ish token spelling in recorded code_done
derived claims, so the extractor grammar comes from the register,
not from the incident shapes (REV-SYS-RULE1-GAP-REFIRE lesson).
Also recounts unbound claim numbers under the gate's own functions.
Run from PROJ: python3 work/sys-rule1-gap-refire-2/census.py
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

# Every maximal digit-bearing token, classified by shape.
TOKEN = re.compile(r"[^\s,;:()\[\]{}<>\"']*\d[^\s,;:()\[\]{}<>\"']*")
def shape(tok):
    t = tok.strip("=<>+~")
    if re.fullmatch(r"-?\d+", t): return "integer"
    if re.fullmatch(r"-?\d+\.\d+", t): return "decimal"
    if re.fullmatch(r"-?\d+(?:\.\d+)?[eE][+-]?\d+", t): return "e-notation"
    if re.fullmatch(r"-?\d+(?:\.\d+)?%", t): return "percent"
    if re.fullmatch(r"-?\d+[A-Za-z]+", t): return "integer+unit"
    if re.fullmatch(r"-?\d+\.\d+[A-Za-z]+", t): return "decimal+unit"
    if re.fullmatch(r"[A-Za-z]+\d+(?:\.\d+)?", t): return "identifier"
    if re.fullmatch(r"\d+(?:\.\d+)?/\d+(?:\.\d+)?", t): return "fraction/ratio"
    if re.fullmatch(r"\d+:\d+(?::\d+)?", t): return "time/ratio-colon"
    if re.fullmatch(r"\d+(?:\.\d+)?-\d+(?:\.\d+)?", t): return "range"
    if re.fullmatch(r"\.\d+", t): return "leading-dot decimal"
    if re.fullmatch(r"\d[\d_]*\d", t): return "underscore"
    return "other"

counts = collections.Counter()
examples = collections.defaultdict(list)
for jid, e in claims:
    for tok in TOKEN.findall(e["claim"]):
        s = shape(tok)
        counts[s] += 1
        if len(examples[s]) < 8 and tok not in examples[s]:
            examples[s].append(tok)
print("derived claims", len(claims))
for s, n in counts.most_common():
    print(f"shape {s} tokens {n} examples {examples[s]}")

# Unit suffixes actually used, and e-notation spellings.
units = collections.Counter()
enot = collections.Counter()
for jid, e in claims:
    for m in re.finditer(r"(?<![\w.])\d+(?:\.\d+)?([A-Za-z%]+)", e["claim"]):
        units[m.group(1)] += 1
    for m in re.finditer(r"(?<![\w.])\d+(?:\.\d+)?[eE][+-]?\d+", e["claim"]):
        enot[m.group(0)] += 1
print("unit suffixes", dict(units.most_common()))
print("e-notation spellings", dict(enot.most_common()))

# Unbound recount under the gate's own binding, same entry-count
# method as round 1 (history, never re-judged).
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
