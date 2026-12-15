#!/usr/bin/env python3
"""plan_check — validate one asset plan against registry + catalog (Noema ASSET-PLAN r1).

Usage: plan_check.py PLAN REGISTRY CATALOG_DIR [--expect-unit U]
  [--expect-pdf-sha S] [--expect-registry-sha S] [--expect-transcript-sha S]
Plan JSON: {unit, pdf_sha, registry_sha, transcript_sha, assets:[{id, medium,
  role, cite, producer XOR reuse}]}. depends is modifier-producer-only, never
  on a reuse row (Noema ASSET-PLAN r6). Medium: audio|image|video|blender|motion|data.
Cite shape: p<page>.<panel> canonical (p3.2, never p03.02) or cue:<beat_id>
for a sound cue with no panel. Producer must be on the explicit per-medium
whitelist below (asset-group producing types only). Reuse must name a
registry asset with status approved and matching medium and role.
Registry JSON: {assets:[{id, status, medium, role}]}. The registry file's
sha256 must start with the plan header registry_sha (Noema ASSET-PLAN r4).
Exit: 0 ok · 3 refused (printed) · 2 usage/unreadable.
"""
import hashlib, json, os, re, sys

MEDIA = {"audio", "image", "video", "blender", "motion", "data"}
PRODUCERS = {  # explicit whitelist per medium (Noema ASSET-PLAN r3):
    # only asset-group producing types; plan/pack/register/review types
    # and every other group are refused, never passed by unknown prefix.
    "audio": {"AUD-VOICE-TAKE", "AUD-WORD-ONSETS", "AUD-MUSIC-FIND",
              "AUD-SFX-FIND", "AUD-EDIT"},
    "image": {"IMG-GENERATE", "IMG-EDIT", "IMG-FIND", "BL-STILL"},
    "video": {"VID-BLENDER-RENDER", "VID-FIND", "VID-EDIT"},
    "blender": {"BL-MODEL", "BL-MATERIAL", "BL-LIGHT-CAMERA",
                "BL-ANIMATE", "BL-STILL"},
    "motion": {"MG-ELEMENT", "MG-LABEL", "MG-RIG", "MG-EFFECT"},
    "data": {"DATA-FIND"}}
NON_TYPES = {"TEMPLATE", "ASSIGNMENT", "README", "LIFECYCLE"}
CITE = re.compile(r"^(p[1-9]\d*\.[1-9]\d*|cue:[A-Za-z0-9_.-]+)$")  # canonical: p3.2, never p03.02
ROW_KEYS = {"id", "medium", "role", "cite", "producer", "reuse", "depends"}
MODIFIERS = {"AUD-WORD-ONSETS", "BL-MATERIAL", "BL-LIGHT-CAMERA", "BL-ANIMATE", "VID-EDIT", "MG-RIG"}
def norm_role(x): return " ".join(str(x).strip().casefold().split())


def check(plan, registry, catalog_ids, expect=None):
    if not isinstance(plan, dict):
        return "plan is not an object"
    for k in ("unit", "pdf_sha", "registry_sha", "transcript_sha"):
        if not str(plan.get(k, "")).strip():
            return f"plan header missing {k}"
        if expect and expect.get(k) and plan[k] != expect[k]:
            return f"plan header {k} {plan[k]!r} != expected {expect[k]!r}"
    rows = plan.get("assets")
    if not isinstance(rows, list) or not rows:
        return "plan assets is not a non-empty list"
    if not isinstance(registry, dict) or not isinstance(
            registry.get("assets"), list):
        return "registry is not an object with an assets list"
    reg = {}
    for a in registry["assets"]:
        if not isinstance(a, dict) or not isinstance(a.get("id"), str):
            return "registry asset row malformed"
        if a["id"] in reg:
            return f"duplicate registry id: {a['id']}"
        reg[a["id"]] = a
    seen, seen_cites = set(), set()
    for r in rows:
        if not isinstance(r, dict):
            return "asset row is not an object"
        rid = r.get("id", "")
        if set(r) - ROW_KEYS:
            return f"{rid}: extra row keys {sorted(set(r) - ROW_KEYS)}"
        if not isinstance(rid, str) or not re.fullmatch(r"[A-Za-z0-9_-]+", rid or "") or rid in seen:
            return f"row id empty, non-string or duplicate: {rid!r}"
        seen.add(rid)
        if r.get("medium") not in MEDIA:
            return f"{rid}: medium {r.get('medium')!r} not in {sorted(MEDIA)}"
        if not isinstance(r.get("role"), str) or not r["role"].strip():
            return f"{rid}: role is not a non-empty string"
        cite = r.get("cite")
        if not isinstance(cite, str) or not CITE.match(cite):
            return f"{rid}: cite {cite!r} is not p<page>.<panel> or cue:<beat>"
        if cite.startswith("p"):
            page, panel = cite[1:].split(".")
            if int(page) < 1 or int(panel) < 1:
                return f"{rid}: cite {cite} has a zero page or panel"
        elif r["medium"] != "audio":
            return f"{rid}: cue cite on a {r['medium']} row (cue is audio-only)"
        key = (cite, norm_role(r["role"]), r["medium"])
        if key in seen_cites:
            return f"{rid}: duplicate cite+role+medium row {key}"
        seen_cites.add(key)
        prod, reuse = r.get("producer"), r.get("reuse")
        if prod is not None and not isinstance(prod, str):
            return f"{rid}: producer is not a string"
        if reuse is not None and not isinstance(reuse, str):
            return f"{rid}: reuse is not a string"
        if bool(prod) == bool(reuse):
            return f"{rid}: exactly one of producer / reuse required"
        if prod:
            if prod not in PRODUCERS[r["medium"]]:
                return (f"{rid}: producer {prod!r} is not a whitelisted "
                        f"{r['medium']} producing type")
            if prod not in catalog_ids:
                return f"{rid}: producer {prod!r} has no catalog file"
            dep = r.get("depends")
            if prod in MODIFIERS and (not isinstance(dep, str) or dep == rid
                    or dep not in {x.get("id") for x in rows if isinstance(x, dict)}):
                return f"{rid}: modifier producer {prod} needs depends naming another plan row"
            if dep is not None and prod not in MODIFIERS:
                return f"{rid}: depends only for modifier producers"
        if reuse:
            if r.get("depends") is not None:
                return f"{rid}: depends only for modifier producers, never on a reuse row"
            a = reg.get(reuse)
            if not a or a.get("status") != "approved":
                return f"{rid}: reuse {reuse!r} is not an approved registry asset"
            if a.get("medium") != r["medium"] or norm_role(a.get("role","")) != norm_role(r["role"]):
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
    base = {"unit": "unit-06", "pdf_sha": "abc123", "registry_sha": "def456",
            "transcript_sha": "ghi789"}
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
    exp = {"unit": "unit-06", "pdf_sha": "abc123", "registry_sha": "def456",
           "transcript_sha": "ghi789"}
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
    for label, rows in [
        ("audio row by UNIT-PDF refused (Noema ASSET-PLAN r3)",
         [{"id": "r1", "medium": "audio", "role": "x", "cite": "cue:B1",
           "producer": "UNIT-PDF"}]),
        ("image row by ASSET-PACK refused",
         [{"id": "r1", "medium": "image", "role": "x", "cite": "p1.1",
           "producer": "ASSET-PACK"}]),
        ("producer as list refused, no crash",
         [{"id": "r1", "medium": "image", "role": "x", "cite": "p1.1",
           "producer": ["IMG-GENERATE"]}]),
        ("cite p0.0 refused",
         [{"id": "r1", "medium": "image", "role": "x", "cite": "p0.0",
           "producer": "IMG-GENERATE"}]),
        ("cue cite on image row refused",
         [{"id": "r1", "medium": "image", "role": "x", "cite": "cue:B1",
           "producer": "IMG-GENERATE"}]),
        ("duplicate cite+role+medium refused",
         [{"id": "r1", "medium": "image", "role": "x", "cite": "p1.1",
           "producer": "IMG-GENERATE"},
          {"id": "r2", "medium": "image", "role": "x", "cite": "p1.1",
           "producer": "IMG-GENERATE"}]),
    ]:
        t(check(dict(base, assets=rows), reg, catalog_ids(d)) is not None,
          label)
    for label, rows in [
        ("cite p01.01 refused (canonical, Noema r5)",
         [{"id": "r1", "medium": "image", "role": "x", "cite": "p01.01", "producer": "IMG-GENERATE"}]),
        ("id with space/slash refused",
         [{"id": "r 1/x", "medium": "image", "role": "x", "cite": "p1.1", "producer": "IMG-GENERATE"}]),
        ("extra row key refused",
         [{"id": "r1", "medium": "image", "role": "x", "cite": "p1.1", "producer": "IMG-GENERATE", "banana": 1}]),
        ("role case/space duplicate refused",
         [{"id": "r1", "medium": "image", "role": "Hero", "cite": "p1.1", "producer": "IMG-GENERATE"},
          {"id": "r2", "medium": "image", "role": " hero ", "cite": "p1.1", "producer": "IMG-GENERATE"}]),
        ("modifier producer without depends refused",
         [{"id": "r1", "medium": "video", "role": "x", "cite": "p1.1", "producer": "VID-EDIT"}]),
        ("depends on non-modifier refused",
         [{"id": "r1", "medium": "image", "role": "x", "cite": "p1.1", "producer": "IMG-GENERATE", "depends": "r1"}]),
    ]:
        t(check(dict(base, assets=rows), reg, catalog_ids(d)) is not None, label)
    t(check(good, "nope", catalog_ids(d)) is not None,
      "registry not an object refused, no crash")
    dup = {"assets": [{"id": "a1", "status": "approved",
                       "medium": "audio", "role": "cue"},
                      {"id": "a1", "status": "approved",
                       "medium": "audio", "role": "cue"}]}
    t(check(good, dup, catalog_ids(d)) is not None,
      "duplicate registry id refused")
    t(check(dict(base, assets=[
        {"id": "r1", "medium": "image", "role": "hero", "cite": "p3.2",
         "producer": "IMG-GENERATE"},
        {"id": "r2", "medium": "audio", "role": "cue", "cite": "cue:B057",
         "reuse": "a1", "depends": "ghost"}]),
        reg, catalog_ids(d)) is not None,
      "reuse row carrying depends refused (Noema ASSET-PLAN r6)")
    t(check({k: v for k, v in good.items() if k != "transcript_sha"},
            reg, catalog_ids(d)) is not None,
      "missing transcript_sha header refused (Noema ASSET-PLAN r6)")
    print(f"plan_check selftest {ok}/35")
    return 0 if ok == 35 else 3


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
    reg_sha = hashlib.sha256(open(pos[1], "rb").read()).hexdigest()
    if not reg_sha.startswith(str(plan.get("registry_sha", ""))):
        print("REFUSED registry file sha does not match plan registry_sha")
        return 3
    bad = check(plan, registry, catalog_ids(pos[2]), expect or None)
    print(("REFUSED " + bad) if bad else
          f"OK plan {plan.get('unit')} {len(plan['assets'])} rows")
    return 3 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
