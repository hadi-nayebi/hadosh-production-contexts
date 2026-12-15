#!/usr/bin/env python3
"""plan_check — validate one asset plan against registry + catalog (Noema ASSET-PLAN r1).

Usage: plan_check.py PLAN REGISTRY CATALOG_DIR
Plan JSON: {unit, pdf_sha, registry_sha, assets:[{id, medium, role, cite,
  producer XOR reuse}]}. Medium enum: audio|image|video|blender|motion|data.
Cite shape: p<page>.<panel> (e.g. p3.2) or cue:<beat_id> for a sound cue with
no panel. Producer must be a type id with a file in CATALOG_DIR (any group).
Reuse must name a registry asset with status approved.
Registry JSON: {assets:[{id, status}]}.
Exit: 0 ok · 3 refused (printed) · 2 usage/unreadable.
"""
import json, os, re, sys

MEDIA = {"audio", "image", "video", "blender", "motion", "data"}
CITE = re.compile(r"^(p\d+\.\d+|cue:[A-Za-z0-9_.-]+)$")


def check(plan, registry, catalog_ids):
    for k in ("unit", "pdf_sha", "registry_sha"):
        if not str(plan.get(k, "")).strip():
            return f"plan header missing {k}"
    rows = plan.get("assets")
    if not rows:
        return "plan has no asset rows"
    approved = {a["id"] for a in registry.get("assets", [])
                if a.get("status") == "approved"}
    seen = set()
    for r in rows:
        rid = r.get("id", "")
        if not rid or rid in seen:
            return f"row id empty or duplicate: {rid!r}"
        seen.add(rid)
        if r.get("medium") not in MEDIA:
            return f"{rid}: medium {r.get('medium')!r} not in {sorted(MEDIA)}"
        if not str(r.get("role", "")).strip():
            return f"{rid}: empty role"
        if not CITE.match(str(r.get("cite", ""))):
            return f"{rid}: cite {r.get('cite')!r} is not p<page>.<panel> or cue:<beat>"
        prod, reuse = r.get("producer"), r.get("reuse")
        if bool(prod) == bool(reuse):
            return f"{rid}: exactly one of producer / reuse required"
        if prod and prod not in catalog_ids:
            return f"{rid}: producer {prod!r} is not a catalog type"
        if reuse and reuse not in approved:
            return f"{rid}: reuse {reuse!r} is not an approved registry asset"
    return None


def catalog_ids(root):
    ids = set()
    for dirpath, _, files in os.walk(root):
        if "_reviews" in dirpath or "assets" in dirpath.split(os.sep):
            continue
        for f in files:
            if f.endswith(".md") and f[:-3].isupper():
                ids.add(f[:-3])
    return ids


def selftest():
    import tempfile
    d = tempfile.mkdtemp()
    cat = os.path.join(d, "asset"); os.makedirs(cat)
    open(os.path.join(cat, "IMG-GENERATE.md"), "w").write("x")
    reg = {"assets": [{"id": "a1", "status": "approved"},
                      {"id": "a2", "status": "draft"}]}
    base = {"unit": "unit-06", "pdf_sha": "abc123", "registry_sha": "def456"}
    ok = 0
    def t(cond, label):
        nonlocal ok; ok += bool(cond)
        print(("PASS " if cond else "FAIL ") + label)
    good = dict(base, assets=[
        {"id": "r1", "medium": "image", "role": "hero", "cite": "p3.2",
         "producer": "IMG-GENERATE"},
        {"id": "r2", "medium": "audio", "role": "cue", "cite": "cue:B057",
         "reuse": "a1"}])
    t(check(good, reg, catalog_ids(d)) is None, "producer + reuse rows accepted")
    for label, rows in [
        ("fake medium refused (Noema ASSET-PLAN r1)",
         [{"id": "r1", "medium": "banana", "role": "x", "cite": "p1.1",
           "producer": "IMG-GENERATE"}]),
        ("fake producer refused",
         [{"id": "r1", "medium": "image", "role": "x", "cite": "p1.1",
           "producer": "NOT-A-TYPE"}]),
        ("cite nowhere refused",
         [{"id": "r1", "medium": "image", "role": "x", "cite": "nowhere",
           "producer": "IMG-GENERATE"}]),
        ("all-empty row refused",
         [{"id": "", "medium": "", "role": "", "cite": "", "producer": ""}]),
        ("fake reuse refused",
         [{"id": "r1", "medium": "image", "role": "x", "cite": "p1.1",
           "reuse": "nope"}]),
        ("unapproved reuse refused",
         [{"id": "r1", "medium": "image", "role": "x", "cite": "p1.1",
           "reuse": "a2"}]),
        ("producer and reuse together refused",
         [{"id": "r1", "medium": "image", "role": "x", "cite": "p1.1",
           "producer": "IMG-GENERATE", "reuse": "a1"}]),
        ("duplicate ids refused",
         [{"id": "r1", "medium": "image", "role": "x", "cite": "p1.1",
           "producer": "IMG-GENERATE"},
          {"id": "r1", "medium": "image", "role": "y", "cite": "p1.2",
           "producer": "IMG-GENERATE"}]),
    ]:
        t(check(dict(base, assets=rows), reg, catalog_ids(d)) is not None, label)
    t(check({"assets": good["assets"]}, reg, catalog_ids(d)) is not None,
      "missing header refused")
    print(f"plan_check selftest {ok}/10")
    return 0 if ok == 10 else 3


def main(a):
    if a[:1] == ["--selftest"]:
        return selftest()
    if len(a) != 3:
        print(__doc__); return 2
    try:
        plan = json.load(open(a[0])); registry = json.load(open(a[1]))
    except (OSError, ValueError) as e:
        print(f"plan_check: {e}"); return 2
    bad = check(plan, registry, catalog_ids(a[2]))
    print(("REFUSED " + bad) if bad else
          f"OK plan {plan.get('unit')} {len(plan['assets'])} rows")
    return 3 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
