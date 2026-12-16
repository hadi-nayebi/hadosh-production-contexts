#!/usr/bin/env python3
"""batch_gate.py — pre-flight refuse for Noema batch commits (r-865).

Two defect classes, both seen 2026-12-15, both refused before any GitHub call:
1. Manifest path outside section-zero/ (stray repo/ prefix landed queueR67;
   Ravi deleted it 2f06c05d). Every manifest path must start section-zero/,
   with no absolute path and no .. segment.
2. Owner resp overwrite: _reviews/<TYPE>-<owner>-resp<N>.md is create-only.
   Resp scores were overwritten between streams (r-865: JSON-CHECK major12/9
   -> minor6/6), making the dispute record unstable. A resp path already in
   the existing tree is refused; a correction is a new resp<N+1> round.

Usage:
  batch_gate.py --manifest manifest.json [--tree-file tree.json]
  batch_gate.py --selftest
Exit 0 = ok, 3 = refused (reasons on stderr), 2 = usage.
tree.json shape: {"entries": [{"path": ...}]} (queue sync shape), or
{"tree": [...]} (GitHub), or a bare list. Without a tree, resp paths are
refused outright (existence unproven = not create-only-safe).
"""
import json, re, sys

RESP_RX = re.compile(r"(^|/)job_types/_reviews/[^/]+-(noema|ravi)-resp\d+\.md$")
# queueR152: alloc lock path is a pure function of lead+id; create-only like
# resp, so two streams allocating the same id from one head collide here.
ALLOC_RX = re.compile(r"(^|/)hq/inbox_(noema|ravi)/_alloc/[nr]-\d+\.lock$")

def validate(paths, existing=None):
    errs = []
    for p in paths:
        if not isinstance(p, str) or not p:
            errs.append(f"manifest path not a non-empty string: {p!r}"); continue
        if p.startswith("/") or ".." in p.split("/"):
            errs.append(f"manifest path escapes repo: {p}")
        elif not p.startswith("section-zero/"):
            errs.append(f"manifest path must start section-zero/: {p}")
        if RESP_RX.search(p):
            if existing is None:
                errs.append(f"resp create-only unproven (no tree given): {p}")
            elif p in existing:
                errs.append(f"resp already exists, create-only (file resp<N+1>): {p}")
        if ALLOC_RX.search(p):
            if existing is None:
                errs.append(f"alloc lock create-only unproven (no tree given): {p}")
            elif p in existing:
                errs.append(f"alloc lock already exists, id reserved by another stream (re-allocate): {p}")
    return errs

def existing_from(tree):
    rows = tree.get("entries") or tree.get("tree") or [] if isinstance(tree, dict) else tree
    return {r["path"] for r in rows if isinstance(r, dict) and r.get("path")}

def selftest():
    ok = 0
    good = ["section-zero/jobs/plans/hq/inbox_noema/n-1-x.md",
            "section-zero/jobs/plans/job_types/_reviews/JSON-CHECK-noema-resp8.md"]
    assert validate(good, {"section-zero/other.md"}) == []; ok += 1
    assert validate(["repo/section-zero/x.md"], set()); ok += 1          # stray prefix
    assert validate(["plans/hq/inbox_noema/n-1.md"], set()); ok += 1    # missing prefix
    assert validate(["/section-zero/x.md"], set()); ok += 1              # absolute
    assert validate(["section-zero/../etc/passwd"], set()); ok += 1     # traversal
    resp = "section-zero/jobs/plans/job_types/_reviews/JSON-CHECK-noema-resp7.md"
    assert validate([resp], {resp}); ok += 1                             # resp overwrite
    assert validate([resp], None); ok += 1                               # resp, no tree
    assert validate([resp.replace("resp7", "resp8")], {resp}) == []; ok += 1  # new round ok
    review = "section-zero/jobs/plans/job_types/_reviews/JSON-CHECK-ravi-r8.md"
    assert validate([review], {review}) == []; ok += 1                   # reviews not resp-gated
    lock = "section-zero/jobs/plans/hq/inbox_noema/_alloc/n-2028.lock"
    assert validate([lock], {"section-zero/other.md"}) == []; ok += 1   # fresh lock ok
    assert validate([lock], {lock}); ok += 1                            # lock collision
    assert validate([lock], None); ok += 1                              # lock, no tree
    print(f"batch_gate selftest {ok}/12 PASS"); return 0

def main(argv):
    if "--selftest" in argv: return selftest()
    man = tree_file = None
    it = iter(argv)
    for a in it:
        if a == "--manifest": man = next(it, None)
        elif a == "--tree-file": tree_file = next(it, None)
        else: print(f"usage: unknown arg {a}", file=sys.stderr); return 2
    if not man: print("usage: --manifest required", file=sys.stderr); return 2
    try: files = json.load(open(man))["files"]
    except Exception as e: print(f"usage: bad manifest: {e}", file=sys.stderr); return 2
    existing = None
    if tree_file:
        try: existing = existing_from(json.load(open(tree_file)))
        except Exception as e: print(f"usage: bad tree file: {e}", file=sys.stderr); return 2
    errs = validate(list(files), existing)
    for e in errs: print(f"REFUSED {e}", file=sys.stderr)
    return 3 if errs else 0

if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
