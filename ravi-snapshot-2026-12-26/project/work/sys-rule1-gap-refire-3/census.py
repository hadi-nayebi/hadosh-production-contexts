#!/usr/bin/env python3
"""Live claim-spelling census for SYS-RULE1-GAP-REFIRE-3.

REV-SYS-RULE1-GAP-REFIRE-2: round 2's census put dimension tokens in
a residual 'other tokens' bucket (159 tokens) and never inspected
them, so dimension 1280x720 (4 live claims) extracted nothing and
slash-unit 0.74s/f (1 live claim) fragment-bound. This census
classifies every digit-bearing token in recorded code_done derived
claims by shape, dimension and slash-unit first, and prints EVERY
distinct residual token with its count, so the residual bucket is
inspected, never counted as covered. Tokenising keeps commas and
slashes inside a token (round 2 split on commas, hiding comma
forms). Also recounts unbound claim numbers under the gate's own
functions. Run from PROJ:
python3 work/sys-rule1-gap-refire-3/census.py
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

TOKEN = re.compile(r"[^\s()\[\]{}<>\"']*\d[^\s()\[\]{}<>\"']*")
NUM = r"\d+(?:\.\d+)?(?:[eE][+-]?\d+)?"

def shape(tok):
    t = tok.strip("=<>+~@").rstrip(".,;:!?")
    if re.fullmatch(rf"-?{NUM}[x×]{NUM}(?:[A-Za-z%]+)?", t):
        return "dimension"
    if re.fullmatch(rf"-?{NUM}[A-Za-z%]+/[A-Za-z%]+", t):
        return "slash-unit"
    if re.fullmatch(rf"-?{NUM}/[A-Za-z%]+", t):
        return "number/word"
    if re.fullmatch(r"\d+\.\.\d+", t): return "dotdot-range"
    if re.fullmatch(r"\d+\.\d+\.\d+", t): return "version"
    if re.fullmatch(r"\d{1,3}(?:,\d{3})+", t): return "comma-thousands"
    if re.fullmatch(r"\d+:\d+(?::\d+)?", t): return "time"
    if re.fullmatch(r"\d+:\d+-\d+:\d+", t): return "time-range"
    if re.fullmatch(r"0[xX][0-9a-fA-F]+", t): return "hex"
    if re.fullmatch(r"[0-9a-f]{16,}", t) and re.search(r"[a-f]", t):
        return "hash"
    if re.fullmatch(r"-?\d+(?:\.\d+)?[eE][+-]?\d+", t):
        return "e-notation"
    if re.fullmatch(r"-?\d+(?:\.\d+)?%", t): return "percent"
    if re.fullmatch(r"-?\d+\.\d+[A-Za-z]+", t): return "decimal+unit"
    if re.fullmatch(r"-?\d+[A-Za-z]+", t): return "integer+unit"
    if re.fullmatch(r"-?\d+\.\d+", t): return "decimal"
    if re.fullmatch(r"-?\d+", t): return "integer"
    if re.fullmatch(r"\d+(?:\.\d+)?/\d+(?:\.\d+)?", t):
        return "fraction/ratio"
    if re.fullmatch(r"\d+-\d+", t): return "range"
    if re.fullmatch(r"\.\d+", t): return "leading-dot decimal"
    if re.fullmatch(r"\d[\d_]*\d", t): return "underscore"
    if re.fullmatch(r"[A-Za-z]+\d+(?:\.\d+)?", t): return "identifier"
    return "other"

counts = collections.Counter()
examples = collections.defaultdict(list)
residual = collections.Counter()
for jid, e in claims:
    for tok in TOKEN.findall(e["claim"]):
        s = shape(tok)
        counts[s] += 1
        clean = tok.strip("=<>+~@").rstrip(".,;:!?")
        if len(examples[s]) < 8 and clean not in examples[s]:
            examples[s].append(clean)
        if s == "other":
            residual[clean] += 1
print("derived claims", len(claims))
for s, n in counts.most_common():
    print(f"shape {s} tokens {n} examples {examples[s]}")
# The residual bucket, inspected: every distinct token, with count.
print("residual distinct", len(residual), "tokens", sum(residual.values()))
for tok, n in sorted(residual.items()):
    print(f"residual {n} {tok}")
# Dimension and slash-unit live claims, named.
for name, pat in [("dimension", rf"(?<![\w.]){NUM}[x×]{NUM}(?![\w])"),
                  ("slash-unit",
                   rf"(?<![\w.]){NUM}[A-Za-z%]+/[A-Za-z%]+(?![\w])"),
                  ("number/word",
                   rf"(?<![\w.]){NUM}/[A-Za-z%]+(?![\w])"),
                  ("dotdot-range", r"(?<![\w.])\d+\.\.\d+(?![\w])")]:
    hits = [jid for jid, e in claims if re.search(pat, e["claim"])]
    print(name, "claims", len(hits), hits)
# Unbound recount under the gate's own binding (history, never
# re-judged), same entry-count method as rounds 1-2.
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
