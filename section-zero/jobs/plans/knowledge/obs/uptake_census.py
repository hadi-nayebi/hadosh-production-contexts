#!/usr/bin/env python3
"""Uptake census for the Section Zero learning loop.
Targeted reads only: plans/context/B*.md, plans/context/reports/*,
plans/jobs/pending/*.md, plans/hq/HQ.json. Never recursive-grep plans/jobs.
Usage: python3 plans/knowledge/obs/uptake_census.py
"""
import glob, json, os, re, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
DOCS = ["PACING", "DENSITY", "CLUTTER", "SYNC", "MOTION", "LEGIBILITY", "MUSIC", "ATTENTION", "TRANSITIONS", "STORY","SPACE3D","NARRATION","COLOUR","VOICE_FAL"]  # VOICE_FAL was in INDEX but invisible to census until 2026-12-12 00:39

def read(p):
    try:
        with open(p, encoding="utf-8", errors="ignore") as f:
            return f.read()
    except OSError:
        return ""

_CACHE = {}
def _texts(files):
    key = tuple(files)
    if key not in _CACHE:  # single pass: read each file once for all docs (was 14x re-read, timed out 60s 2026-12-13 03:47)
        _CACHE[key] = [read(p) for p in files]
    return _CACHE[key]

def count_citations(files, doc):
    """files citing the doc (by std.<doc> rule id or doc file name)."""
    pat_rule = re.compile(r"std\." + doc.lower() + r"\b", re.I)
    pat_name = re.compile(re.escape(doc) + r"\.md", re.I)
    n = 0
    bullets = 0
    for t in _texts(files):
        if pat_rule.search(t) or pat_name.search(t):
            n += 1
        bullets += len(pat_rule.findall(t))
    return n, bullets

def main():
    ctx_files = sorted(glob.glob(os.path.join(ROOT, "plans", "context", "B*.md")))
    style_files = sorted(glob.glob(os.path.join(ROOT, "plans", "context", "*.style.md")))  # L-199: B*.md glob misses STYLE sheets
    rep_files = sorted(glob.glob(os.path.join(ROOT, "plans", "context", "reports", "*")))
    rep_files = [p for p in rep_files if os.path.isfile(p)]
    pend_files = sorted(glob.glob(os.path.join(ROOT, "plans", "jobs", "pending", "*.md")))
    print(f"context files: {len(ctx_files)}  reports: {len(rep_files)}  pending jobs: {len(pend_files)}")
    for doc in DOCS:
        c, b = count_citations(ctx_files, doc)
        r, _ = count_citations(rep_files, doc)
        p, _ = count_citations(pend_files, doc)
        s, _ = count_citations(style_files, doc)
        print(f"{doc}: context {c}/{len(ctx_files)} (std bullets {b})  style {s}/{len(style_files)}  reports {r}  pending {p}")

    hq = json.load(open(os.path.join(ROOT, "plans", "hq", "HQ.json")))
    print("\nLearning proposed_jobs across HQ.json:")
    n_prop=0
    for m in hq.get("messages", []):
        if "Learning" in str(m.get("from","")):
            body = m.get("body", {})
            # schema drift 2026-12-11 23:40: proposed_jobs moved body->top level;
            # reading only body made the count flat while HQ acked rows 5446-5448
            pj = m.get("proposed_jobs") or (body.get("proposed_jobs", []) if isinstance(body, dict) else [])
            if pj:
                n_prop+=len(pj)
                print(f"  {m.get('id')} {m.get('at') or m.get('time')}: {json.dumps(pj)[:400]}")
    print(f"  total proposed_jobs entries (incl re-raises): {n_prop}")
    print("\nHQ acks to Learning:")
    for m in hq.get("messages", []):
        to = m.get("to", "")
        if "Learning" in to and m.get("kind") == "ack":
            body = m.get("body", {})
            print(f"  {m.get('id')} {m.get('at') or m.get('time')}: numbered={body.get('proposed_jobs')} rows={body.get('rows')} lease_learn={body.get('lease_learn')}")

if __name__ == "__main__":
    if "-h" in sys.argv or "--help" in sys.argv:  # L-200: help must not run the job
        print(__doc__); sys.exit(0)
    main()
