#!/usr/bin/env python3
"""plan_check — validate one asset plan against registry + catalog (Noema ASSET-PLAN r1).

Usage: plan_check.py PLAN REGISTRY CATALOG_DIR [--expect-unit U]
  [--expect-pdf-sha S] [--expect-registry-sha S]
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
PRODUCER_MEDIUM = {  # producer type prefix -> row mediums it may produce
    "AUD": {"audio"}, "IMG": {"image"}, "VID": {"video"},
    "BL": {"blender", "video", "image"}, "MG": {"motion"},
    "DATA": {"data"}}
NON_TYPES = {"TEMPLATE", "ASSIGNMENT", "README", "LIFECYCLE"}
CITE = re.compile(r"^(p\d+\.\d+|cue:[A-Za-z0-9_.-]+)$")


def check(plan, registry, catalog_ids, expect=None):
    if not isinstance(plan, dict):
        return "plan is not an object"
    for k in ("unit", "pdf_sha", "registry_sha"):
        if not str(plan.get(k, "")).strip():
            return f"plan header missing {k}"
        if expect and expect.get(k) and plan[k] != expect[k]:
            return f"plan header {k} {plan[k]!r} != expected {expect[k]!r}"
    rows = plan.get("assets")
    if not isinstance(rows, list) or not rows:
        return "plan assets is not a non-empty list"
    reg = {a["id"]: a for a in registry.get("assets", [])
           if isinstance(a, dict) and isinstance(a.get("id"), str)}
    seen = set()
    for r in rows:
        if not isinstance(r, dict):
            return "asset row is not an object"
        rid = r.get("id", "")
        if not isinstance(rid, str) or not rid or rid in seen:
            return f"row id empty, non-string or duplicate: {rid!r}"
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
        if prod:
            if prod not in catalog_ids or prod in NON_TYPES:
                return f"{rid}: producer {prod!r} is not a catalog type"
            if prod == "ASSET-PLAN":
                return f"{rid}: a plan cannot produce itself"
            allowed = PRODUCER_MEDIUM.get(prod.split("-")[0])
            if allowed is not None and r["medium"] not in allowed:
                return (f"{rid}: producer {prod} cannot make "
                        f"medium {r['medium']}")
        if reuse:
            a = reg.get(reuse)
            if not a or a.get("status") != "approved":
                return f"{rid}: reuse {reuse!r} is not an approved registry asset"
            if a.get("medium") != r["medium"] or a.get("role") != r["role"]:
                return (f"{rid}: reuse {reuse!r} is {a.get('medium')}/"
                        f"{a.get('role')}, row needs {r['medium']}/{r['role']}")
    return None


def catalog_ids(root):
    ids = set()
    for dirpath, _, files in os.walk(root):
        if "_reviews" in dirpath or "assets" in dirpath.split(os.sep):
            continue
        for f in files:
            if (f.endswith(".md") and f[:-3].isupper()
                    and f[:-3] not in NON_TYPES
                    and os.path.basename(dirpath) != os.path.basename(root)):
                ids.add(f[:-3])
    return ids


def selftest():
    import tempfile
    d = tempfile.mkdtemp()
    cat = os.path.join(d, "asset"); os.makedirs(cat)
    open(os.path.join(cat, "IMG-GENERATE.md"), "w").write("x")
    reg = {"assets": [{"id": "a1", "status": "approved",
                       "medium": "audio", "role": "cue"},
                      {"id": "a2", "status": "draft",
                       "medium": "image", "role": "x"}]}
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
    exp = {"unit": "unit-06", "pdf_sha": "abc123", "registry_sha": "def456"}
    t(check(dict(good, unit="unit-99", pdf_sha="fake"), reg,
            catalog_ids(d), exp) is not None,
      "wrong unit / fake sha refused (Noema ASSET-PLAN r2)")
    for label, rows in [
        ("producer TEMPLATE refused",
         [{"id": "r1", "medium": "image", "role": "x", "cite": "p1.1",
           "producer": "TEMPLATE"}]),
        ("producer self refused",
         [{"id": "r1", "medium": "image", "role": "x", "cite": "p1.1",
           "producer": "ASSET-PLAN"}]),
        ("audio row by IMG-GENERATE refused",
         [{"id": "r1", "medium": "audio", "role": "x", "cite": "cue:B1",
           "producer": "IMG-GENERATE"}]),
        ("audio row reusing image refused",
         [{"id": "r1", "medium": "audio", "role": "cue", "cite": "cue:B1",
           "reuse": "a2"}]),
        ("assets not a list refused",
         "nope"),
        ("row not an object refused", ["nope"]),
        ("non-string id refused",
         [{"id": 1, "medium": "image", "role": "x", "cite": "p1.1",
           "producer": "IMG-GENERATE"}]),
    ]:
        t(check(dict(base, assets=rows), reg, catalog_ids(d)) is not None,
          label)
    t(check("nope", reg, catalog_ids(d)) is not None,
      "plan not an object refused")
    print(f"plan_check selftest {ok}/19")
    return 0 if ok == 19 else 3


def main(a):
    if a[:1] == ["--selftest"]:
        return selftest()
    expect, pos = {}, []
    it = iter(a)
    for x in it:
        if x.startswith("--expect-"):
            expect[x[9:].replace("-", "_")] = next(it, "")
        else:
            pos.append(x)
    if len(pos) != 3:
        print(__doc__); return 2
    try:
        plan = json.load(open(pos[0])); registry = json.load(open(pos[1]))
    except (OSError, ValueError) as e:
        print(f"plan_check: {e}"); return 2
    bad = check(plan, registry, catalog_ids(pos[2]), expect or None)
    print(("REFUSED " + bad) if bad else
          f"OK plan {plan.get('unit')} {len(plan['assets'])} rows")
    return 3 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
