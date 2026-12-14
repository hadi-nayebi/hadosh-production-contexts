#!/usr/bin/env python3
"""Curated staging->live promotion gate (ESC-LIVE-PROMO-DIVERGE, row 31722).

DECISION (plans/hq/ALLOCATION.md ALLOC-LIVE-PROMO-0151): live
(muse/section-zero-polish) and staging (muse/sz-next) diverged by design
(live bd6daae vs staging c911876, 240 ahead/17 behind, base cc698c6,
measured 2026-12-14 00:12 EST): live root includes 19 fragments
(b001-005..b036-040 + unit-04..unit-14 audio-layer compartments),
staging 24 skeleton fragments; only 8 common and those differ.
Therefore NO merge, NO rebase, NO cherry-pick of staging commits onto
live, and NO fast-forward. Canonical structure = live unit compartments.
Until staging is rebuilt from live by content migration (main-owned),
the ONLY promotion route is a curated per-change live commit by main:
one change, named files, each built from the current live blob.

This tool is the executable gate for that route. It NEVER calls GitHub
and NEVER pushes: it validates a manifest and prints the exact curated
commit main may make. Main executes the push (phone/ear check first,
per house rules) only on a PASS here.

Manifest (JSON):
  {"change_id": "...", "base_live_sha": "<live head the change was built on>",
   "full_tree_validated": true,
   "validators": ["validate_compartments", "validate_scene"],
   "files": [{"path": "section-zero/muse-polish/<rel>",
              "base_blob_sha": "<live blob sha built from>",
              "local_file": "<path to new content>"}]}
A no-op manifest has "files": [] and must still name base_live_sha.

Refusals (exit 2): missing base_live_sha; full_tree_validated not true
(root + ALL fragments fetched/validated, blob API for >1MB, never
GraphQL text/contents for large files); duplicate/traversal paths;
missing base_blob_sha (built from unknown live state); new content
identical to base (spool==base claimed as a change); fragment-structure
change (adding/removing unit-*/skeleton fragment, or editing the root
include list) without "structure_decision": "<ALLOCATION entry id>".

Usage: live_promote.py check <manifest.json> | --selftest
"""
import hashlib, json, os, re, sys, tempfile

FRAGMENT = re.compile(r"(unit-\d+|b\d{3}-\d{3})\.json$")
ROOT = "section-zero-b001-035.final.json"
SHA = re.compile(r"^[0-9a-f]{7,40}$")

def gsha(data): return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()

def check(m):
    errs = []
    if not SHA.match(str(m.get("base_live_sha", ""))):
        errs.append("missing/invalid base_live_sha (live head built on)")
    if m.get("full_tree_validated") is not True:
        errs.append("full_tree_validated != true (root+all fragments, blob API >1MB)")
    if not m.get("change_id"):
        errs.append("missing change_id")
    seen = set()
    for f in m.get("files", []):
        p = f.get("path", "")
        if p in seen: errs.append(f"duplicate path {p}")
        seen.add(p)
        if ".." in p.split("/") or p.startswith("/") or not p.startswith("section-zero/muse-polish/"):
            errs.append(f"path outside live subtree: {p}")
        if not SHA.match(str(f.get("base_blob_sha", ""))):
            errs.append(f"{p}: missing base_blob_sha (unknown live base)")
        if (FRAGMENT.search(p) or p.endswith(ROOT)) and not m.get("structure_decision"):
            errs.append(f"{p}: fragment/root structure change needs structure_decision")
        lf = f.get("local_file")
        if lf:
            if not os.path.isfile(lf):
                errs.append(f"{p}: local_file not found {lf}")
            elif gsha(open(lf, "rb").read()) == f.get("base_blob_sha"):
                errs.append(f"{p}: spool==base, no-op claimed as change")
        elif f.get("new_blob_sha") and f["new_blob_sha"] == f.get("base_blob_sha"):
            errs.append(f"{p}: new==base, no-op claimed as change")
    return errs

def run(m):
    errs = check(m)
    if errs:
        print("REFUSED " + str(m.get("change_id")) + ": " + "; ".join(errs)); return 2
    n = len(m.get("files", []))
    print(f"PASS {m['change_id']}: curated live commit allowed for main, "
          f"{n} file(s) on base {m['base_live_sha']}, full-tree validated; "
          f"no merge/rebase/cherry-pick")
    return 0

def selftest():
    base = {"change_id": "t", "base_live_sha": "bd6daae", "full_tree_validated": True, "files": []}
    cases = [("noop passes", dict(base), 0)]
    with tempfile.NamedTemporaryFile("wb", delete=False) as fh:
        fh.write(b"new tool content\n"); tmp = fh.name
    good = dict(base, files=[{"path": "section-zero/muse-polish/tools/music_fill.py",
                              "base_blob_sha": "a" * 40, "local_file": tmp}])
    cases.append(("curated tool file passes", good, 0))
    bad = [
        ("no base_live_sha", dict(base, base_live_sha="")),
        ("not full-tree validated", dict(base, full_tree_validated=False)),
        ("fragment structure w/o decision", dict(base, files=[{
            "path": "section-zero/muse-polish/system/scenes/section-zero/unit-04.json",
            "base_blob_sha": "a" * 40, "new_blob_sha": "b" * 40}])),
        ("missing base_blob_sha", dict(base, files=[{
            "path": "section-zero/muse-polish/tools/x.py", "new_blob_sha": "b" * 40}])),
        ("spool==base", dict(base, files=[{
            "path": "section-zero/muse-polish/tools/x.py",
            "base_blob_sha": gsha(b"new tool content\n"), "local_file": tmp}])),
        ("traversal", dict(base, files=[{
            "path": "section-zero/muse-polish/../secret", "base_blob_sha": "a" * 40}])),
    ]
    cases += [(name, m, 2) for name, m in bad]
    ok = True
    for name, m, want in cases:
        got = 2 if check(m) else 0
        print(f"{'ok' if got == want else 'FAIL'}: {name} -> exit {got} (want {want})")
        ok &= got == want
    # dry-run the no-op route end to end
    ok &= run(dict(base, change_id="noop-dryrun")) == 0
    print("SELFTEST", "PASS" if ok else "FAIL", f"{len(cases)+1} cases")
    return 0 if ok else 1

if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        sys.exit(selftest())
    if len(sys.argv) == 3 and sys.argv[1] == "check":
        sys.exit(run(json.load(open(sys.argv[2]))))
    print(__doc__); sys.exit(2)
