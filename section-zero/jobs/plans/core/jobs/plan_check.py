#!/usr/bin/env python3
"""plan_check — validate one asset plan against registry + catalog (Noema ASSET-PLAN r1).

Usage: plan_check.py PLAN REGISTRY CATALOG_DIR --pdf-pages N
  --panels-per-page M --beat-ids id,id,...|none --pdf-file UNIT_PDF
  --transcript-file UNIT_TRANSCRIPT --job-file JOB_INSTANCE_MD
  --claimed-head SHA --standards-file STANDARDS_JSON [--expect-unit U]
  [--expect-pdf-sha S] [--expect-registry-sha S] [--expect-transcript-sha S]
  [--note SUBMIT_NOTE]  (note rows line must be exactly `rows: <plan rows>`)
Plan JSON: {unit, pdf_sha, registry_sha, transcript_sha, assets:[{id, medium,
  role, cite, producer XOR reuse}]}. depends is modifier-producer-only, never
  on a reuse row (Noema ASSET-PLAN r6). An IMG-EDIT row is a modifier row
  (depends naming its source image row) and additionally carries the edit
  instruction operation (cutout|cleanup|crop), anchor_x/anchor_y (numbers
  0..1) and optional sticker (bool, absent = false); those keys on any
  other producer or a reuse row refuse (IMG-EDIT r7-2 producer half). Medium: audio|image|video|blender|motion|data.
Cite shape: p<page>.<panel> canonical (p3.2, never p03.02) or cue:<beat_id>
for a sound cue with no panel. Producer must be on the explicit per-medium
whitelist below (asset-group producing types only). Reuse must name a
registry asset with status approved and matching medium and role.
Registry JSON: the canonical entries shape ASSET-REGISTER writes and
ASSET-PACK coverage reads, {entries:[{id, status, medium, role, ...}]}
(r11: an assets-shaped registry is refused, no producer writes it).
Plan and registry JSON load strict: duplicate keys at any level refuse,
and extra plan header keys refuse (r11). The registry file's
sha256 must start with the plan header registry_sha (Noema ASSET-PLAN r4);
header shas are 12-64 hex chars, so a 1-char prefix cannot bind (r7).
pdf_sha and transcript_sha bind the same way to the --pdf-file and
--transcript-file bytes, never only to mint-supplied expect arguments, and
--job-file must carry exactly one claimed_head front-matter line equal to
--claimed-head (r8). When the job file's tree is an API sync with no .git
ancestor (both VMs, r-1078), SZ_GIT_ROOT names the sibling clone and the
job path maps plans/... -> section-zero/jobs/plans/... inside it; without
either, claimed_head refuses naming both routes (watchdog1308).
Repeated identical elements are separate rows distinguished by an integer
occurrence field (r7); depends cycles refuse (r7); cites must exist inside
the PDF page/panel bounds and transcript beat ids given on the CLI (r7).
--row-shape unique (ASSET-PLAN v20, watchdog1313, r-1081): one row per
unique asset (medium+role unique, occurrence refused), cite is the list of
every occurrence cite, and the header carries panels_walked (every panel
in bounds exactly once) + empty_panels [{panel, reason}] with reason in
{score-page, appendix, repeat, blank}; a non-empty panel no row cites and
an empty panel a row cites both refuse. A repeat entry additionally
carries repeats naming the original panel a row cites (r19: repeat bound
to nothing); a role slug encoding panel location (hero-p1-1) refuses,
flag_reason background-once binds to exactly one cite, and reuse binds
the registry role as the canonical slug exactly, never case-folded (r19).
Default occurrence shape keeps v19-and-earlier instances checkable verbatim.
Exit: 0 ok · 3 refused (printed) · 2 usage/unreadable.
"""
import datetime, hashlib, json, os, re, subprocess, sys

MEDIA = {"audio", "image", "video", "blender", "motion", "data"}
PRODUCERS = {  # explicit whitelist per medium (Noema ASSET-PLAN r3):
    # only asset-group producing types; plan/pack/register/review types
    # and every other group are refused, never passed by unknown prefix.
    # r12: AUD-VOICE-TAKE/AUD-WORD-ONSETS removed -- ASSET-PACK refuses
    # them (UNIT-AUDIO-PASS owns voice/onsets), so a plan row naming one
    # could never be packed (broken edge plan->pack).
    "audio": {"AUD-MUSIC-FIND", "AUD-SFX-FIND", "AUD-EDIT"},
    "image": {"IMG-GENERATE", "IMG-EDIT", "IMG-FIND", "BL-STILL"},
    "video": {"VID-BLENDER-RENDER", "VID-FIND", "VID-EDIT"},
    "blender": {"BL-MODEL", "BL-MATERIAL", "BL-LIGHT-CAMERA",
                "BL-ANIMATE", "BL-STILL"},
    "motion": {"MG-ELEMENT", "MG-LABEL", "MG-RIG", "MG-EFFECT"},
    "data": {"DATA-FIND"}}
NON_TYPES = {"TEMPLATE", "ASSIGNMENT", "README", "LIFECYCLE"}
CITE = re.compile(r"^(p[1-9]\d*\.[1-9]\d*|cue:[A-Za-z0-9_.-]+)$")  # canonical: p3.2, never p03.02
ROW_KEYS = {"id", "medium", "role", "cite", "producer", "reuse", "depends", "occurrence",
            "flag_reason"}
FLAG_REASONS = {"consistency", "motion", "background-once"}  # D40 (Hadi 16:24, n-2230)
EDIT_KEYS = {"operation", "anchor_x", "anchor_y", "sticker"}  # IMG-EDIT rows only
EDIT_OPS = {"cutout", "cleanup", "crop"}  # IMG-EDIT's one named operation
MODIFIERS = {"BL-MATERIAL", "BL-LIGHT-CAMERA", "BL-ANIMATE", "VID-EDIT", "MG-RIG",
             "IMG-EDIT"}  # IMG-EDIT edits its depends source row (r7-2)
def norm_role(x): return " ".join(str(x).strip().casefold().split())
# r19-1: a slug segment naming a page/panel by number (hero-p1-1,
# hero-page-1, hero-panel-2) encodes location in identity, splitting one
# element into per-panel rows. A bare page/panel word (page-background)
# names a function and stays legal.
ROLE_PANEL_REF = re.compile(r"(?:^|-)(?:p\d+|p-\d+|page-?\d+|panel-?\d+)(?:-|$)")


class DupKey(ValueError):
    pass


def load_strict(path):
    """JSON with duplicate keys refused at any level (r11: duplicate
    assets/pdf_sha/unit passed last-wins, hiding the first value)."""
    def hook(pairs):
        out = {}
        for k, v in pairs:
            if k in out:
                raise DupKey(f"duplicate JSON key {k!r} in {path}")
            out[k] = v
        return out
    with open(path, encoding="utf-8") as fh:
        return json.load(fh, object_pairs_hook=hook)


EMPTY_REASONS = {"score-page", "appendix", "repeat", "blank"}
def check(plan, registry, catalog_ids, expect=None, bounds=None, row_shape="occurrence",
          require_flag_reason=False):
    unique = row_shape == "unique"
    if not isinstance(plan, dict):
        return "plan is not an object"
    header_keys = {"unit", "pdf_sha", "registry_sha", "transcript_sha", "assets"}
    if unique:
        header_keys |= {"panels_walked", "empty_panels"}
        if bounds is None:
            return "row-shape unique needs PDF bounds to bind panels_walked"
        for k in ("panels_walked", "empty_panels"):
            if k not in plan:
                return f"plan header missing {k} (row-shape unique binds the panel walk)"
    extra = set(plan) - header_keys
    if extra:
        return f"plan header extra keys {sorted(extra)} (header is {sorted(header_keys)} only)"
    for k in ("unit", "pdf_sha", "registry_sha", "transcript_sha"):
        if not isinstance(plan.get(k), str) or not plan[k].strip():
            return f"plan header missing {k}"
        if expect and expect.get(k) and plan[k] != expect[k]:
            return f"plan header {k} {plan[k]!r} != expected {expect[k]!r}"
        if k.endswith("_sha") and not re.fullmatch(r"[0-9a-f]{12,64}", str(plan[k])):
            return f"plan header {k} {plan[k]!r} is not 12-64 hex chars"
    rows = plan.get("assets")
    if not isinstance(rows, list) or not rows:
        return "plan assets is not a non-empty list"
    if not isinstance(registry, dict) or not isinstance(
            registry.get("entries"), list) or "assets" in registry:
        return ("registry is not the canonical entries shape {entries: [...]} "
                "written by ASSET-REGISTER (assets-shaped registry refused)")
    reg = {}
    for a in registry["entries"]:
        if not isinstance(a, dict) or not isinstance(a.get("id"), str):
            return "registry asset row malformed"
        if a["id"] in reg:
            return f"duplicate registry id: {a['id']}"
        reg[a["id"]] = a
    seen, seen_cites, base_occs, seen_assets, cited_panels = set(), set(), {}, set(), set()
    for r in rows:
        if not isinstance(r, dict):
            return "asset row is not an object"
        rid = r.get("id", "")
        allowed = ROW_KEYS | (EDIT_KEYS if r.get("producer") == "IMG-EDIT" else set())
        if set(r) - allowed:
            return f"{rid}: extra row keys {sorted(set(r) - allowed)}"
        if not isinstance(rid, str) or not re.fullmatch(r"[A-Za-z0-9_-]+", rid or "") or rid in seen:
            return f"row id empty, non-string or duplicate: {rid!r}"
        seen.add(rid)
        if r.get("medium") not in MEDIA:
            return f"{rid}: medium {r.get('medium')!r} not in {sorted(MEDIA)}"
        if not isinstance(r.get("role"), str) or not r["role"].strip():
            return f"{rid}: role is not a non-empty string"
        # D40: the asset layer's core job is reducing inconsistency; each
        # row names why it must be independent. Optional until ASSET-PLAN
        # v21 flips --require-flag-reason on (v20 copies in flight).
        if "flag_reason" in r and r["flag_reason"] not in FLAG_REASONS:
            return (f"{rid}: flag_reason {r['flag_reason']!r} not in "
                    f"{sorted(FLAG_REASONS)} (D40)")
        if require_flag_reason and "flag_reason" not in r:
            return f"{rid}: flag_reason missing (D40, --require-flag-reason)"
        if unique:
            # v21 (n-2245 major L4xI4): role is a canonical slug naming the
            # asset function only -- no spaces/case/panel refs, so the same
            # element cannot split into rows by role spelling (65/42/52/57
            # rows on one pinned input). Location lives in cite, never role.
            if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", r["role"]):
                return (f"{rid}: role {r['role']!r} is not a canonical slug "
                        "(lowercase hyphenated function name, no panel/page "
                        "reference; v21)")
            if ROLE_PANEL_REF.search(r["role"]):
                return (f"{rid}: role {r['role']!r} encodes panel location "
                        "(hero-p1-1 form; location lives in cite, the same "
                        "element keeps one role in every panel; r19)")
            # v20: one row per unique asset; a second medium+role row is
            # the per-occurrence shape that diverged 61 vs 556 (r-1081).
            asset_key = (r["medium"], norm_role(r["role"]))
            if asset_key in seen_assets:
                return (f"{rid}: duplicate unique asset {asset_key} "
                        "(row-shape unique: one row per asset, every "
                        "occurrence cite in its cite list)")
            seen_assets.add(asset_key)
            if "occurrence" in r:
                return f"{rid}: occurrence refused in row-shape unique"
            cites = r.get("cite")
            if not isinstance(cites, list) or not cites:
                return f"{rid}: cite {cites!r} is not a non-empty list of occurrence cites (row-shape unique)"
            if len(set(map(str, cites))) != len(cites):
                return f"{rid}: duplicate cite in cite list {cites!r}"
            # r19-2: background-once claims a single occurrence; citing
            # every panel contradicts the reason (enum check alone let
            # the D40 reason and the row disagree).
            if r.get("flag_reason") == "background-once" and len(cites) != 1:
                return (f"{rid}: flag_reason background-once with "
                        f"{len(cites)} cites {cites!r} (background-once "
                        "binds to exactly one cite; r19)")
        else:
            cites = [r.get("cite")]
        for cite in cites:
            if not isinstance(cite, str) or not CITE.match(cite):
                return f"{rid}: cite {cite!r} is not p<page>.<panel> or cue:<beat>"
            if cite.startswith("p"):
                page, panel = cite[1:].split(".")
                if int(page) < 1 or int(panel) < 1:
                    return f"{rid}: cite {cite} has a zero page or panel"
                if bounds and (int(page) > bounds["pdf_pages"]
                               or int(panel) > bounds["panels_per_page"]):
                    return f"{rid}: cite {cite} outside PDF bounds {bounds['pdf_pages']} pages x {bounds['panels_per_page']} panels"
                cited_panels.add(cite)
            elif r["medium"] != "audio":
                return f"{rid}: cue cite on a {r['medium']} row (cue is audio-only)"
            elif bounds is not None and cite[4:] not in bounds["beat_ids"]:
                return f"{rid}: cue cite {cite} names no transcript beat"
        occ = r.get("occurrence")
        if occ is not None and (not isinstance(occ, int) or isinstance(occ, bool) or occ < 1):
            return f"{rid}: occurrence {occ!r} is not a positive integer"
        for cite in cites:
            key = (cite, norm_role(r["role"]), r["medium"], occ)
            if key in seen_cites:
                return f"{rid}: duplicate cite+role+medium+occurrence row {key} (repeated identical elements need distinct occurrence)"
            seen_cites.add(key)
            # r12: identical rows distinguished only by occurrence null vs 1
            # passed; null counts as no occurrence, so every repeated
            # cite+role+medium row needs its own positive-integer occurrence.
            base = key[:3]
            if base in base_occs and (occ is None or None in base_occs[base]):
                return (f"{rid}: repeated identical cite+role+medium row {base} "
                        "needs a distinct positive-integer occurrence on every "
                        "such row (occurrence null counts as no occurrence)")
            base_occs.setdefault(base, []).append(occ)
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
            if prod == "IMG-EDIT":
                if r.get("operation") not in EDIT_OPS:
                    return (f"{rid}: IMG-EDIT operation {r.get('operation')!r} "
                            f"not in {sorted(EDIT_OPS)}")
                for k in ("anchor_x", "anchor_y"):
                    v = r.get(k)
                    if isinstance(v, bool) or not isinstance(v, (int, float)) \
                            or not 0 <= v <= 1:
                        return f"{rid}: IMG-EDIT {k} {v!r} is not a number 0..1"
                if "sticker" in r and not isinstance(r["sticker"], bool):
                    return f"{rid}: IMG-EDIT sticker {r['sticker']!r} is not a bool"
                src = next((x for x in rows if isinstance(x, dict)
                            and x.get("id") == dep), None)
                if src is None or src.get("medium") != "image":
                    return f"{rid}: IMG-EDIT depends {dep!r} is not an image source row"
        if reuse:
            if r.get("depends") is not None:
                return f"{rid}: depends only for modifier producers, never on a reuse row"
            a = reg.get(reuse)
            if not a or a.get("status") != "approved":
                return f"{rid}: reuse {reuse!r} is not an approved registry asset"
            if a.get("medium") != r["medium"]:
                return (f"{rid}: reuse {reuse!r} is {a.get('medium')}/"
                        f"{a.get('role')}, row needs {r['medium']}/{r['role']}")
            # r19-4: in unique shape identity is the canonical slug on
            # both sides; a registry role "Hero" case-folding onto row
            # hero left the registry side unbound. Legacy shape keeps
            # norm_role so v19-and-earlier instances recheck verbatim.
            if unique and a.get("role") != r["role"]:
                return (f"{rid}: reuse {reuse!r} registry role "
                        f"{a.get('role')!r} is not the canonical slug "
                        f"{r['role']!r} exactly (r19)")
            if not unique and norm_role(a.get("role","")) != norm_role(r["role"]):
                return (f"{rid}: reuse {reuse!r} is {a.get('medium')}/"
                        f"{a.get('role')}, row needs {r['medium']}/{r['role']}")
    if unique:
        walked = plan["panels_walked"]
        want = {f"p{pg}.{pn}" for pg in range(1, bounds["pdf_pages"] + 1)
                for pn in range(1, bounds["panels_per_page"] + 1)}
        if not isinstance(walked, list) or len(walked) != len(set(map(str, walked))) \
                or set(walked) != want:
            return (f"panels_walked does not cover every panel in bounds "
                    f"exactly once (missing {sorted(want - set(map(str, walked)))[:5]}, "
                    f"extra {sorted(set(map(str, walked)) - want)[:5]})")
        empty = plan["empty_panels"]
        if not isinstance(empty, list):
            return "empty_panels is not a list"
        empty_set = set()
        for e in empty:
            # r19-3: reason repeat binds to the original panel it
            # repeats, named in repeats and cited by a row; every other
            # reason is exactly {panel, reason} (repeats there refuses).
            if not isinstance(e, dict) or set(e) not in (
                    {"panel", "reason"}, {"panel", "reason", "repeats"}):
                return (f"empty_panels entry {e!r} is not {{panel, reason}} "
                        "or, for reason repeat, {panel, reason, repeats}")
            if e["panel"] not in want or e["panel"] in empty_set:
                return f"empty_panels panel {e['panel']!r} outside bounds or duplicate"
            if e["reason"] not in EMPTY_REASONS:
                return (f"empty_panels {e['panel']} reason {e['reason']!r} "
                        f"not in {sorted(EMPTY_REASONS)} (closed enum, n-2196)")
            if e["reason"] == "repeat":
                if e.get("repeats") not in cited_panels \
                        or e.get("repeats") == e["panel"]:
                    return (f"empty_panels {e['panel']} reason repeat "
                            f"repeats {e.get('repeats')!r} names no original "
                            "panel a row cites (repeat binds to its cited "
                            "original; r19)")
            elif "repeats" in e:
                return (f"empty_panels {e['panel']} reason {e['reason']} "
                        "carries repeats (repeats is repeat-only; r19)")
            empty_set.add(e["panel"])
        uncited = want - empty_set - cited_panels
        if uncited:
            return f"panels walked but no row cites them and not declared empty: {sorted(uncited)[:5]}"
        cited_empty = empty_set & cited_panels
        if cited_empty:
            return f"panels declared empty but a row cites them: {sorted(cited_empty)[:5]}"
    graph = {r["id"]: r["depends"] for r in rows if r.get("depends")}
    for start in graph:
        path, cur = [], start
        while cur in graph:
            if cur in path:
                return f"depends cycle: {' -> '.join(path + [cur])}"
            path.append(cur); cur = graph[cur]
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
    open(os.path.join(cat, "VID-EDIT.md"), "w").write("x")
    open(os.path.join(cat, "IMG-EDIT.md"), "w").write("x")
    reg = {"entries": [{"id": "a1", "status": "approved",
                       "medium": "audio", "role": "cue"},
                      {"id": "a2", "status": "draft",
                       "medium": "image", "role": "x"}]}
    base = {"unit": "unit-06", "pdf_sha": "abc123abc123", "registry_sha": "def456def456",
            "transcript_sha": "789abc789abc"}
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
    exp = {"unit": "unit-06", "pdf_sha": "abc123abc123", "registry_sha": "def456def456",
           "transcript_sha": "789abc789abc"}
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
    dup = {"entries": [{"id": "a1", "status": "approved",
                       "medium": "audio", "role": "cue"},
                      {"id": "a1", "status": "approved",
                       "medium": "audio", "role": "cue"}]}
    t(check(good, dup, catalog_ids(d)) is not None,
      "duplicate registry id refused")
    t(check(good, {"assets": reg["entries"]}, catalog_ids(d)) is not None,
      "assets-shaped registry refused, canonical entries only (r11)")
    t(check(dict(good, banana=1), reg, catalog_ids(d)) is not None,
      "extra plan header key refused (r11)")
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
    chairs = [{"id": "c1", "medium": "image", "role": "chair", "cite": "p1.1",
               "producer": "IMG-GENERATE", "occurrence": 1},
              {"id": "c2", "medium": "image", "role": "chair", "cite": "p1.1",
               "producer": "IMG-GENERATE", "occurrence": 2}]
    t(check(dict(base, assets=chairs), reg, catalog_ids(d)) is None,
      "two identical chairs with occurrence 1/2 accepted (Noema ASSET-PLAN r7)")
    t(check(dict(base, assets=[dict(chairs[0]), dict(chairs[1], occurrence=1)]),
            reg, catalog_ids(d)) is not None,
      "two identical chairs same occurrence refused (r7)")
    t(check(dict(base, assets=[dict(chairs[0], occurrence=0)]),
            reg, catalog_ids(d)) is not None, "occurrence 0 refused (r7)")
    cyc = [{"id": "a1", "medium": "video", "role": "x", "cite": "p1.1",
            "producer": "VID-EDIT", "depends": "a2"},
           {"id": "a2", "medium": "video", "role": "y", "cite": "p1.2",
            "producer": "VID-EDIT", "depends": "a1"}]
    t(check(dict(base, assets=cyc), reg, catalog_ids(d)) is not None,
      "modifier depends cycle a1<->a2 refused (r7)")
    t(check(dict(good, registry_sha="d"), reg, catalog_ids(d)) is not None,
      "one-character registry_sha prefix refused (r7)")
    bnd = {"pdf_pages": 4, "panels_per_page": 6, "beat_ids": {"B057"}}
    t(check(dict(base, assets=[{"id": "r1", "medium": "image", "role": "x",
            "cite": "p999.999", "producer": "IMG-GENERATE"}]),
            reg, catalog_ids(d), bounds=bnd) is not None,
      "cite p999.999 outside PDF bounds refused (r7)")
    t(check(dict(base, assets=[{"id": "r1", "medium": "audio", "role": "cue",
            "cite": "cue:no-such-beat", "reuse": "a1"}]),
            reg, catalog_ids(d), bounds=bnd) is not None,
      "cue:no-such-beat refused (r7)")
    t(check(good, reg, catalog_ids(d), bounds=bnd) is None,
      "cites inside bounds accepted (r7)")
    note = os.path.join(d, "note.md")
    open(note, "w").write("instance: I1\nrows: 2\nresult: plan written ok\n")
    t(note_rows(note, 2) is None, "note rows exact accepted (r7)")
    open(note, "w").write("instance: I1\nrows: 2 extra\nresult: plan written ok\n")
    t(note_rows(note, 2) is not None, "note rows 2 extra refused (r7)")
    open(note, "w").write("instance: I1\nrows: 999\nresult: plan written ok\n")
    t(note_rows(note, 2) is not None, "note rows 999 refused (r7)")
    pdf = os.path.join(d, "unit.pdf"); open(pdf, "wb").write(b"%PDF-real")
    tr = os.path.join(d, "transcript.txt"); open(tr, "w").write("B057 hi\n")
    pdf_sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()[:12]
    tr_sha = hashlib.sha256(open(tr, "rb").read()).hexdigest()[:12]
    t(bind_file_sha(pdf, pdf_sha, "pdf_sha") is None
      and bind_file_sha(tr, tr_sha, "transcript_sha") is None,
      "real pdf/transcript sha prefixes accepted (r8)")
    t(bind_file_sha(pdf, "aaaaaaaaaaaa", "pdf_sha") is not None,
      "fake twelve-hex pdf_sha refused (Noema ASSET-PLAN r8)")
    t(bind_file_sha(tr, "bbbbbbbbbbbb", "transcript_sha") is not None,
      "fake twelve-hex transcript_sha refused (r8)")
    # r9/r10: claimed_head bound to claim commit; front matter only
    subprocess.run(["git", "-C", d, "init", "-q"], capture_output=True)
    def commit(msg, when=None):
        env = dict(os.environ)
        if when:
            env["GIT_AUTHOR_DATE"] = env["GIT_COMMITTER_DATE"] = when
        subprocess.run(["git", "-C", d, "-c", "user.email=t@t", "-c", "user.name=t",
                        "commit", "-q", "--allow-empty", "-m", msg],
                       capture_output=True, env=env)
        return subprocess.run(["git", "-C", d, "rev-parse", "HEAD"],
                              capture_output=True, text=True).stdout.strip()
    _old = (datetime.datetime.now(datetime.timezone.utc)
            - datetime.timedelta(hours=2)).isoformat()
    root = commit("root", _old); commit("mid1", _old); head = commit("head", _old)
    job = os.path.join(d, "job.md")
    def write_job(head_sha, by='"w"', at=None, body=""):
        # r12: claimed_at must not predate the claimed_head commit, so the
        # honest fixture stamps now (after the head commit), never a fixed
        # past time.
        if at is None:
            at = '"' + datetime.datetime.now(
                datetime.timezone.utc).isoformat() + '"'
        open(job, "w").write(f'---\nclaimed_by: {by}\nclaimed_at: {at}\n'
                             f'claimed_head: "{head_sha}"\n---\n{body}')
    def commit_job(msg):
        subprocess.run(["git", "-C", d, "add", "job.md"], capture_output=True)
        subprocess.run(["git", "-C", d, "-c", "user.email=t@t", "-c", "user.name=t",
                        "commit", "-q", "-m", msg], capture_output=True)
    write_job(head); commit_job("claim")
    t(claimed_head_error(job, head) is None,
      "claimed_head parent of claim commit accepted (r9/r10)")
    fake = "a" * 40
    write_job(fake)
    t(claimed_head_error(job, fake) is not None,
      "fake claimed_head aaaa... equality refused, not a commit (r9)")
    t(claimed_head_error(job, "def456def456") is not None,
      "claimed_head mismatch/short refused (r8)")
    open(job, "w").write('---\nclaimed_by: "w"\n---\n')
    t(claimed_head_error(job, head) is not None,
      "claimed_head missing from job file refused (r8)")
    _now = datetime.datetime.now(datetime.timezone.utc).isoformat()
    open(job, "w").write(f"---\nclaimed_by: w\nclaimed_at: {_now}\nclaimed_head: {head}\nclaimed_head: {head}\n---\n")
    t(claimed_head_error(job, head) is not None,
      "duplicate claimed_head lines refused (r8)")
    # r10 plants: stale ancestor (root, claim commit parent is head)
    write_job(root); commit_job("stale claim")
    t(claimed_head_error(job, root) is not None,
      "stale root ancestor claimed_head refused (r10)")
    # TLDR-1232 honest batch plant: claimed_head fresh at claimed_at,
    # three unrelated batch commits land before the claim commit --
    # great-grandparent distance must pass (ASSET-PLAN-U4-ravi-R2).
    hb2 = commit("batch head")
    write_job(hb2)
    commit("batch1"); commit("batch2"); commit("batch3")
    commit_job("batch claim")
    t(claimed_head_error(job, hb2) is None,
      "batch-delayed honest claimed_head accepted (TLDR-1232)")
    # watchdog1308 (r-1078): API-sync layout -- job file under a plans/
    # tree with no .git ancestor, clone is a sibling named by SZ_GIT_ROOT.
    # The claim commit lives in the clone at section-zero/jobs/plans/...;
    # the synced copy must verify against it, and each broken route
    # (no env, env without .git, path outside plans/) must refuse.
    _sync = tempfile.mkdtemp()
    _sjob_dir = os.path.join(_sync, "plans", "job_instances")
    os.makedirs(_sjob_dir)
    _repo_job_dir = os.path.join(d, "section-zero", "jobs", "plans",
                                 "job_instances")
    os.makedirs(_repo_job_dir, exist_ok=True)
    _hs = commit("sync-layout head")
    _at = '"' + datetime.datetime.now(datetime.timezone.utc).isoformat() + '"'
    _claim = (f'---\nclaimed_by: "w"\nclaimed_at: {_at}\n'
              f'claimed_head: "{_hs}"\n---\n')
    open(os.path.join(_repo_job_dir, "syncjob.md"), "w").write(_claim)
    subprocess.run(["git", "-C", d, "add", "-A"], capture_output=True)
    subprocess.run(["git", "-C", d, "-c", "user.email=t@t", "-c",
                    "user.name=t", "commit", "-q", "-m", "sync claim"],
                   capture_output=True)
    _sjob = os.path.join(_sjob_dir, "syncjob.md")
    open(_sjob, "w").write(_claim)
    _saved_root = os.environ.get("SZ_GIT_ROOT")
    try:
        os.environ.pop("SZ_GIT_ROOT", None)
        t(claimed_head_error(_sjob, _hs) is not None,
          "sync-layout job without SZ_GIT_ROOT refused naming the route (r-1078)")
        os.environ["SZ_GIT_ROOT"] = d
        t(claimed_head_error(_sjob, _hs) is None,
          "sync-layout job verified via SZ_GIT_ROOT sibling clone (r-1078)")
        # tldr1313: clone checked out on an unrelated HEAD (main), jobs
        # branch only fetched -- FETCH_HEAD carries the claim history.
        _branch = subprocess.run(["git", "-C", d, "branch", "--show-current"],
                                 capture_output=True, text=True).stdout.strip()
        _tip = subprocess.run(["git", "-C", d, "rev-parse", "HEAD"],
                              capture_output=True, text=True).stdout.strip()
        open(os.path.join(d, ".git", "FETCH_HEAD"), "w").write(_tip + "\n")
        subprocess.run(["git", "-C", d, "checkout", "-q", "--orphan", "other"],
                       capture_output=True)
        subprocess.run(["git", "-C", d, "-c", "user.email=t@t", "-c",
                        "user.name=t", "commit", "-q", "--allow-empty",
                        "-m", "unrelated"], capture_output=True)
        t(claimed_head_error(_sjob, _hs) is None,
          "claimed_head verified via FETCH_HEAD when HEAD is another branch (tldr1313)")
        subprocess.run(["git", "-C", d, "checkout", "-q", _branch],
                       capture_output=True)
        os.remove(os.path.join(d, ".git", "FETCH_HEAD"))
        os.environ["SZ_GIT_ROOT"] = _sync
        t(claimed_head_error(_sjob, _hs) is not None,
          "SZ_GIT_ROOT without .git refused (r-1078)")
        os.environ["SZ_GIT_ROOT"] = d
        _outside = os.path.join(_sync, "elsewhere.md")
        open(_outside, "w").write(_claim)
        t(claimed_head_error(_outside, _hs) is not None,
          "job outside plans/ and outside SZ_GIT_ROOT refused, no mapping (r-1078)")
    finally:
        if _saved_root is None:
            os.environ.pop("SZ_GIT_ROOT", None)
        else:
            os.environ["SZ_GIT_ROOT"] = _saved_root
    # body-line claimed_head (front matter has none)
    open(job, "w").write(f'---\nclaimed_by: "w"\nclaimed_at: "{_now}"\n---\nclaimed_head: "{head}"\n')
    t(claimed_head_error(job, head) is not None,
      "body-line claimed_head refused, front matter only (r10)")
    write_job(head, by='" "', at='" "')
    t(claimed_head_error(job, head) is not None,
      "quoted-space claimed_by/claimed_at refused (r10)")
    # r11 plants: post-claim rewrite, banana / naive / future claimed_at
    write_job(head, by='"other"', at='"2020-01-01T00:00:00-05:00"')
    t(claimed_head_error(job, head) is not None,
      "claimed_by/claimed_at rewritten after claim commit refused (r11)")
    for at, label in [('"banana"', "claimed_at banana refused (r11)"),
                      ('"2026-12-15T10:00:00"', "claimed_at without timezone refused (r11)"),
                      ('"2999-01-01T00:00:00-05:00"', "claimed_at in the future refused (r11)")]:
        hb = commit("head for " + label)
        write_job(hb, at=at); commit_job("claim " + label)
        t(claimed_head_error(job, hb) is not None, label)
    pdf2 = os.path.join(d, "two.pdf")
    open(pdf2, "wb").write(b"%PDF-1.4\n1 0 obj<</Type/Pages/Count 2/Kids[2 0 R 3 0 R]>>endobj\n"
                           b"2 0 obj<</Type/Page>>endobj\n3 0 obj<</Type/Page>>endobj\n")
    t(pdf_pages_error(pdf2, 2) is None, "pdf_pages equals actual page count accepted (r9)")
    t(pdf_pages_error(pdf2, 999) is not None,
      "inflated mint pdf_pages refused against actual PDF (r9)")
    t(pdf_pages_error(pdf, 1) is not None,
      "pdf with no countable pages refused (r9)")
    pdfc = os.path.join(d, "comment.pdf")
    open(pdfc, "wb").write(b"%PDF-1.4\n% /Type /Page comment plant\n"
                           b"1 0 obj<</Type/Pages/Count 2/Kids[2 0 R 3 0 R]>>endobj\n"
                           b"2 0 obj<</Type/Page>>endobj\n3 0 obj<</Type/Page>>endobj\n"
                           b"4 0 obj<</Length 20>>stream\n/Type /Page content\nendstream endobj\n")
    t(pdf_pages_error(pdfc, 2) is None and pdf_pages_error(pdfc, 3) is not None,
      "PDF comment/content /Type /Page not counted as page (r10)")
    pdfo = os.path.join(d, "orphan.pdf")
    open(pdfo, "wb").write(b"%PDF-1.4\n1 0 obj<</Type/Pages/Count 2/Kids[2 0 R 3 0 R]>>endobj\n"
                           b"2 0 obj<</Type/Page>>endobj\n3 0 obj<</Type/Page>>endobj\n"
                           b"99 0 obj<</Type/Page>>endobj\n")
    t(pdf_pages_error(pdfo, 2) is None and pdf_pages_error(pdfo, 3) is not None,
      "orphan /Type/Page outside Kids not counted, 2-page PDF stays 2 (r11)")
    pdfn = os.path.join(d, "nested.pdf")
    open(pdfn, "wb").write(b"%PDF-1.4\n5 0 obj<</Type/Catalog/Pages 1 0 R>>endobj\n"
                           b"1 0 obj<</Type/Pages/Count 3/Kids[4 0 R 3 0 R]>>endobj\n"
                           b"4 0 obj<</Type/Pages/Count 2/Kids[2 0 R 6 0 R]>>endobj\n"
                           b"2 0 obj<</Type/Page>>endobj\n6 0 obj<</Type/Page>>endobj\n"
                           b"3 0 obj<</Type/Page>>endobj\ntrailer<</Root 5 0 R>>\n")
    t(pdf_pages_error(pdfn, 3) is None, "nested Kids page tree counted via /Root (r11)")
    open(pdfn, "wb").write(open(pdfn, "rb").read().replace(b"/Count 3", b"/Count 4"))
    t(pdf_pages_error(pdfn, 4) is not None,
      "root /Count inflated against Kids leaves refused (r11)")
    # r10: beat_ids bound to transcript, panels bound to standards
    tr2 = os.path.join(d, "tr.txt"); open(tr2, "w").write("| B001 | hello |\n")
    t(beat_ids_error(tr2, {"B001"}) is None, "beat id present in transcript accepted (r10)")
    t(beat_ids_error(tr2, {"B001", "FAKE99"}) is not None,
      "mint-invented beat FAKE99 absent from transcript refused (r10)")
    stdf = os.path.join(d, "std.json")
    open(stdf, "w").write(json.dumps({
        "visual": [{"key": "panels_per_page", "value": 4}],
        "audio": [{"id": "A3"}], "structure": [{"id": "S1"}]}))
    t(panels_error(stdf, 4) is None, "panels_per_page equals standards value accepted (r10)")
    t(panels_error(stdf, 999) is not None,
      "inflated panels_per_page 999 vs standards refused (r10)")
    # r11: strict JSON + main actually executing beat/panels/standards
    dupf = os.path.join(d, "dup.json")
    for body, label in [
        ('{"assets": [], "assets": [{"id": "r1"}]}', "duplicate assets key refused strict (r11)"),
        ('{"pdf_sha": "aaaaaaaaaaaa", "pdf_sha": "bbbbbbbbbbbb"}', "duplicate pdf_sha key refused strict (r11)"),
        ('{"unit": "wrong", "unit": "unit-06"}', "duplicate unit key refused strict (r11)"),
        ('{"entries": [{"id": "a1", "id": "a2"}]}', "nested duplicate registry key refused strict (r11)")]:
        open(dupf, "w").write(body)
        try:
            load_strict(dupf); t(False, label)
        except DupKey:
            t(True, label)
    hb = commit("head for main"); write_job(hb); commit_job("claim main")
    regf = os.path.join(d, "registry.json")
    open(regf, "w").write(json.dumps({"entries": [
        {"id": "a1", "status": "approved", "medium": "audio", "role": "cue"}]}))
    trf = os.path.join(d, "tr-main.txt"); open(trf, "w").write("| B001 | hi |\n| B002 | yo |\n")
    planf = os.path.join(d, "plan.json")
    def sha12(path):
        return hashlib.sha256(open(path, "rb").read()).hexdigest()[:12]
    open(planf, "w").write(json.dumps({
        "unit": "unit-06", "pdf_sha": sha12(pdf2), "registry_sha": sha12(regf),
        "transcript_sha": sha12(trf), "assets": [
            {"id": "r1", "medium": "image", "role": "hero", "cite": "p1.1",
             "producer": "IMG-GENERATE"},
            {"id": "r2", "medium": "audio", "role": "cue", "cite": "cue:B001",
             "reuse": "a1"}]}))
    open(note, "w").write("instance: I1\nrows: 2\nresult: plan written ok\n")
    argv = [planf, regf, d, "--pdf-pages", "2", "--panels-per-page", "4",
            "--beat-ids", "B001,B002", "--pdf-file", pdf2,
            "--transcript-file", trf, "--job-file", job,
            "--claimed-head", hb, "--standards-file", stdf, "--note", note]
    t(main(argv) == 0, "main honest entries-registry plan accepted (r11)")
    t(main([x if x != "B001,B002" else "B001,FAKE99" for x in argv]) == 3,
      "main cue beat FAKE99 absent from transcript refused (r11)")
    t(main([x if x != "4" else "999" for x in argv]) == 3,
      "main panels_per_page 999 vs standards 4 refused (r11)")
    t(main([x if x != stdf else stdf + ".missing" for x in argv]) == 3,
      "main missing standards file refused (r11)")
    t(main(argv[:-4] + argv[-2:]) == 3,
      "main without --standards-file refused (r11)")
    # r12 plants: panels group shape / exactly-once-visual, distinct
    # Kids leaves, unresolved Kids, claimed_at predating head, heading /
    # capitalised / indented bound lines, occurrence null, AUD producers.
    for body, label in [
        ({"structure": [{"key": "panels_per_page", "value": 4}],
          "visual": [{"id": "V1"}], "audio": [{"id": "A3"}]},
         "structure-only panels_per_page refused (r12)"),
        ({"banana": [{"key": "panels_per_page", "value": 4}],
          "visual": [{"id": "V1"}], "audio": [{"id": "A3"}],
          "structure": [{"id": "S1"}]},
         "banana-group panels_per_page refused (r12)"),
        ({"visual": [{"key": "panels_per_page", "value": 4}],
          "structure": [{"key": "panels_per_page", "value": 4}],
          "audio": [{"id": "A3"}]},
         "duplicate same-value visual+structure panels refused (r12)"),
        ({"visual": "banana", "audio": 123, "structure": True,
          "nested": {"panels_per_page": 4}},
         "scalar groups + nested panels_per_page refused (r12)"),
        ({"visual": [{"key": "panels_per_page", "value": 4}],
          "audio": "banana", "structure": [{"id": "S1"}]},
         "audio group not a group shape refused (r12)")]:
        open(stdf, "w").write(json.dumps(body))
        t(panels_error(stdf, 4) is not None, label)
    open(stdf, "w").write(json.dumps({
        "visual": [{"key": "panels_per_page", "value": 4}],
        "audio": [{"id": "A3"}], "structure": [{"id": "S1"}]}))
    t(panels_error(stdf, 4) is None,
      "visual panels with audio/structure group shapes accepted (r12)")
    pdfd = os.path.join(d, "dupkid.pdf")
    open(pdfd, "wb").write(b"%PDF-1.4\n1 0 obj<</Type/Pages/Count 2/Kids[2 0 R 2 0 R]>>endobj\n"
                           b"2 0 obj<</Type/Page>>endobj\n")
    t(pdf_pages_error(pdfd, 2) is not None,
      "Kids listing same page twice refused, distinct leaves only (r12)")
    pdfu = os.path.join(d, "unresolved.pdf")
    open(pdfu, "wb").write(b"%PDF-1.4\n1 0 obj<</Type/Pages/Count 999/Kids[2 0 R 9 0 R]>>endobj\n"
                           b"2 0 obj<</Type/Page>>endobj\n")
    t(pdf_pages_error(pdfu, 999) is not None
      and pdf_pages_error(pdfu, 2) is not None,
      "unresolved Kids ref refused, root /Count never trusted (r12)")
    hb = commit("head for r12 claimed_at")
    write_job(hb, at='"2020-01-01T00:00:00-05:00"'); commit_job("claim 2020")
    t(claimed_head_error(job, hb) is not None,
      "claimed_at 2020 inside claim commit predates head refused (r12)")
    hb = commit("head for r12 variant lines"); write_job(hb); commit_job("claim variant")
    with open(job) as fh:
        _honest_job = fh.read()
    open(job, "w").write(_honest_job.replace(
        "---\n", "---\nClaimed_head: " + "f" * 40 +
        "\n  claimed_by: mallory\n  claimed_at: banana\n", 1))
    t(claimed_head_error(job, hb) is not None,
      "capitalised Claimed_head + indented claimed_by/at refused (r12)")
    open(job, "w").write(_honest_job)
    t(claimed_head_error(job, hb) is None,
      "honest claimed_head accepted after variant plant (r12)")
    for _variant in ("CLAIMED_HEAD: " + "f" * 40, "claimed_HEAD: " + "f" * 40,
                     "Claimed_By: mallory", "CLAIMED_AT: banana"):
        open(job, "w").write(_honest_job.replace(
            "---\n", "---\n" + _variant + "\n", 1))
        t(claimed_head_error(job, hb) is not None,
          f"capitalisation variant {_variant.split(':')[0]} refused (r12 line, r13)")
    open(job, "w").write(_honest_job)
    t(claimed_head_error(job, hb) is None,
      "honest claimed_head accepted after capitalisation plants (r13)")
    for _variant in ("- claimed_head: " + "f" * 40,
                     "**claimed_head**: " + "f" * 40,
                     "**claimed_head:** " + "f" * 40,
                     "| claimed_head | " + "f" * 40 + " |",
                     "> claimed_by: mallory",
                     "- [ ] claimed_head: " + "f" * 40,
                     "`claimed_head`: " + "f" * 40,
                     "`claimed_head: " + "f" * 40 + "`",
                     "claimed-head: " + "f" * 40,
                     "claimed-by: mallory",
                     "claimed\u200b_head: " + "f" * 40,
                     "\u200bclaimed_by: mallory",
                     "claimed_at\u200b: banana"):
        open(job, "w").write(_honest_job.replace(
            "---\n", "---\n" + _variant + "\n", 1))
        t(claimed_head_error(job, hb) is not None,
          f"markdown/zero-width bound-key variant {_variant[:24]!r} refused (r14)")
    open(job, "w").write(_honest_job)
    t(claimed_head_error(job, hb) is None,
      "honest claimed_head accepted after markdown variant plants (r14)")
    t(claimed_head_error(job, resolve_claimed_head(job, "job")) is None,
      "--claimed-head job reads honest front-matter head (MAIN-1219 v19)")
    open(job, "w").write(_honest_job.replace("claimed_head:", "claimed_hed:", 1))
    t(claimed_head_error(job, resolve_claimed_head(job, "job")) is not None,
      "--claimed-head job with no front-matter head refused (MAIN-1219 v19)")
    open(job, "w").write(_honest_job)
    open(note, "w").write("instance: I1\nrows: 2\n# rows: 999\n"
                          "# result: FAILED nothing planned\n"
                          "# instance: WRONG\nresult: plan written ok\n")
    t(note_rows(note, 2) is not None,
      "heading # rows: 999 beside bound rows refused (r12)")
    open(note, "w").write("instance: I1\nrows: 2\nresult: plan written ok\n")
    t(note_rows(note, 2) is None, "honest note rows accepted after heading plant (r12)")
    _honest_note = "instance: I1\nrows: 2\nresult: plan written ok\n"
    for _extra in ("ro\u200bws: 999\n", "\u200brows: 999\n",
                   "result\u200b: FAILED nothing planned\n",
                   "inst\u200bance: WRONG\n",
                   "[rows](x): 999\n",
                   "[result](x): FAILED nothing planned\n",
                   "[instance](x): WRONG\n"):
        open(note, "w").write(_honest_note + _extra)
        t(note_rows(note, 2) is not None,
          f"zero-width/link note variant {_extra.strip()[:24]!r} refused (r14)")
    open(note, "w").write(_honest_note)
    t(note_rows(note, 2) is None,
      "honest note accepted after zero-width/link plants (r14)")
    _chair = {"id": "c1", "medium": "image", "role": "chair", "cite": "p1.1",
              "producer": "IMG-GENERATE", "occurrence": None}
    t(check(dict(base, assets=[_chair,
            dict(_chair, id="c2", occurrence=1)]),
            reg, catalog_ids(d)) is not None,
      "identical rows occurrence null vs 1 refused (r12)")
    t(check(dict(base, assets=[dict(_chair, occurrence=1),
            dict(_chair, id="c2")]),
            reg, catalog_ids(d)) is not None,
      "identical rows occurrence 1 vs null refused (r12)")
    for prod in ("AUD-VOICE-TAKE", "AUD-WORD-ONSETS"):
        t(check(dict(base, assets=[{"id": "r1", "medium": "audio",
                "role": "voice", "cite": "cue:B1", "producer": prod}]),
                reg, catalog_ids(d)) is not None,
          f"plan row producer {prod} refused, pack never takes it (r12)")
    # IMG-EDIT edit row (r7-2 producer half): modifier + instruction keys.
    _src = {"id": "s1", "medium": "image", "role": "hero src", "cite": "p3.2",
            "producer": "IMG-GENERATE"}
    _edit = {"id": "e1", "medium": "image", "role": "hero", "cite": "p3.2",
             "producer": "IMG-EDIT", "depends": "s1", "operation": "crop",
             "anchor_x": 0.5, "anchor_y": 0.5, "sticker": False}
    t(check(dict(base, assets=[_src, _edit]), reg, catalog_ids(d)) is None,
      "IMG-EDIT modifier row with operation/anchor/sticker accepted (r7-2)")
    t(check(dict(base, assets=[_src, {k: v for k, v in _edit.items()
                                      if k != "sticker"}]),
            reg, catalog_ids(d)) is None,
      "IMG-EDIT row without sticker accepted, absent = false (r7-2)")
    for label, rows in [
        ("IMG-EDIT wrong operation refused (r7-2)",
         [_src, dict(_edit, operation="banana")]),
        ("IMG-EDIT missing operation refused (r7-2)",
         [_src, {k: v for k, v in _edit.items() if k != "operation"}]),
        ("IMG-EDIT anchor_x out of bounds refused (r7-2)",
         [_src, dict(_edit, anchor_x=1.5)]),
        ("IMG-EDIT anchor_y string refused (r7-2)",
         [_src, dict(_edit, anchor_y="0.5")]),
        ("IMG-EDIT sticker non-bool refused (r7-2)",
         [_src, dict(_edit, sticker="yes")]),
        ("IMG-EDIT without depends refused (r7-2)",
         [{k: v for k, v in _edit.items() if k != "depends"}]),
        ("IMG-EDIT depends on non-image row refused (r7-2)",
         [{"id": "s1", "medium": "audio", "role": "cue", "cite": "cue:B1",
           "reuse": "a1"}, _edit]),
        ("edit keys on IMG-GENERATE row refused (r7-2)",
         [dict(_src, operation="crop", anchor_x=0.5, anchor_y=0.5,
               sticker=True)]),
        ("edit keys on reuse row refused (r7-2)",
         [{"id": "r2", "medium": "audio", "role": "cue", "cite": "cue:B057",
           "reuse": "a1", "sticker": True}]),
    ]:
        t(check(dict(base, assets=rows), reg, catalog_ids(d)) is not None, label)
    print(f"plan_check selftest {ok}/145")
    # v20 row-shape unique plants (watchdog1313, r-1081 divergence)
    ub = {"pdf_pages": 1, "panels_per_page": 2, "beat_ids": {"B057"}}
    urow = {"id": "u1", "medium": "image", "role": "chair",
            "cite": ["p1.1", "p1.2"], "producer": "IMG-GENERATE"}
    uplan = dict(base, assets=[urow], panels_walked=["p1.1", "p1.2"],
                 empty_panels=[])
    t(check(uplan, reg, catalog_ids(d), bounds=ub, row_shape="unique") is None,
      "unique row with every occurrence cite + full panel walk accepted (v20)")
    t(check(dict(uplan, assets=[urow, dict(urow, id="u2", cite=["p1.2"])]),
            reg, catalog_ids(d), bounds=ub, row_shape="unique") is not None,
      "second medium+role row refused in unique shape (61-vs-556 divergence)")
    t(check(dict(uplan, assets=[dict(urow, occurrence=1)]),
            reg, catalog_ids(d), bounds=ub, row_shape="unique") is not None,
      "occurrence field refused in unique shape (v20)")
    t(check(dict(uplan, panels_walked=["p1.1"]),
            reg, catalog_ids(d), bounds=ub, row_shape="unique") is not None,
      "panels_walked missing a panel refused (v20)")
    t(check(dict(uplan, assets=[dict(urow, cite=["p1.1"])],
                 empty_panels=[{"panel": "p1.2", "reason": "banana"}]),
            reg, catalog_ids(d), bounds=ub, row_shape="unique") is not None,
      "empty_panels free-text reason refused, closed enum (n-2196)")
    t(check(dict(uplan, empty_panels=[{"panel": "p1.2", "reason": "blank"}]),
            reg, catalog_ids(d), bounds=ub, row_shape="unique") is not None,
      "panel declared empty but cited by a row refused (v20)")
    t(check(dict(uplan, assets=[dict(urow, cite=["p1.1"])]),
            reg, catalog_ids(d), bounds=ub, row_shape="unique") is not None,
      "walked panel uncited and not declared empty refused (v20)")
    t(check(uplan, reg, catalog_ids(d), bounds=ub) is not None,
      "unique-shape header refused under legacy occurrence shape (v20)")
    # D40 flag_reason plants (Hadi 16:24, n-2230)
    t(check(dict(uplan, assets=[dict(urow, cite=["p1.1"],
                                     flag_reason="background-once")],
                 empty_panels=[{"panel": "p1.2", "reason": "blank"}]),
            reg, catalog_ids(d), bounds=ub, row_shape="unique",
            require_flag_reason=True) is None,
      "flag_reason background-once single cite accepted under require (D40, r19)")
    t(check(dict(uplan, assets=[dict(urow, flag_reason="banana")]),
            reg, catalog_ids(d), bounds=ub, row_shape="unique") is not None,
      "flag_reason free-text refused, closed enum (D40)")
    t(check(uplan, reg, catalog_ids(d), bounds=ub, row_shape="unique",
            require_flag_reason=True) is not None,
      "missing flag_reason refused under --require-flag-reason (D40)")
    t(check(dict(uplan, assets=[dict(urow, role="Chair p1.1")]),
            reg, catalog_ids(d), bounds=ub, row_shape="unique") is not None,
      "role with case/space/panel ref refused, canonical slug (v21 n-2245)")
    t(check(dict(uplan, assets=[dict(urow, role="hero-chair")]),
            reg, catalog_ids(d), bounds=ub, row_shape="unique") is None,
      "hyphenated slug role accepted (v21)")
    # r19 plants (Noema review r19, owner-major x4)
    t(check(dict(uplan, assets=[
                dict(urow, role="hero-p1-1", cite=["p1.1"],
                     flag_reason="consistency"),
                dict(urow, id="u2", role="hero-p1-2", cite=["p1.2"],
                     flag_reason="consistency")]),
            reg, catalog_ids(d), bounds=ub, row_shape="unique",
            require_flag_reason=True) is not None,
      "role slug hero-p1-1/hero-p1-2 panel-location split refused (r19-1)")
    t(check(dict(uplan, assets=[dict(urow, role="hero-page-1")]),
            reg, catalog_ids(d), bounds=ub, row_shape="unique") is not None,
      "role slug hero-page-1 panel-location refused (r19-1)")
    t(check(dict(uplan, assets=[dict(urow, role="page-background")]),
            reg, catalog_ids(d), bounds=ub, row_shape="unique") is None,
      "bare page word role page-background accepted, function not location (r19-1)")
    t(check(dict(uplan, assets=[dict(urow, flag_reason="background-once")]),
            reg, catalog_ids(d), bounds=ub, row_shape="unique",
            require_flag_reason=True) is not None,
      "flag_reason background-once citing every panel refused (r19-2)")
    t(check(dict(uplan, assets=[dict(urow, flag_reason="consistency")]),
            reg, catalog_ids(d), bounds=ub, row_shape="unique",
            require_flag_reason=True) is None,
      "flag_reason consistency multi-cite accepted (r19-2)")
    t(check(dict(uplan, assets=[dict(urow, cite=["p1.1"])],
                 empty_panels=[{"panel": "p1.2", "reason": "repeat"}]),
            reg, catalog_ids(d), bounds=ub, row_shape="unique") is not None,
      "empty repeat with no cited original named refused (r19-3)")
    t(check(dict(uplan, assets=[dict(urow, cite=["p1.1"])],
                 empty_panels=[{"panel": "p1.2", "reason": "repeat",
                                "repeats": "p1.1"}]),
            reg, catalog_ids(d), bounds=ub, row_shape="unique") is None,
      "empty repeat bound to cited original panel accepted (r19-3)")
    ub3 = {"pdf_pages": 1, "panels_per_page": 3, "beat_ids": {"B057"}}
    t(check(dict(uplan, assets=[dict(urow, cite=["p1.1"])],
                 panels_walked=["p1.1", "p1.2", "p1.3"],
                 empty_panels=[{"panel": "p1.2", "reason": "repeat",
                                "repeats": "p1.3"},
                               {"panel": "p1.3", "reason": "blank"}]),
            reg, catalog_ids(d), bounds=ub3, row_shape="unique") is not None,
      "empty repeat naming an uncited original panel refused (r19-3)")
    t(check(dict(uplan, assets=[dict(urow, cite=["p1.1"])],
                 empty_panels=[{"panel": "p1.2", "reason": "blank",
                                "repeats": "p1.1"}]),
            reg, catalog_ids(d), bounds=ub, row_shape="unique") is not None,
      "repeats key on non-repeat empty reason refused (r19-3)")
    _reuse = {k: v for k, v in dict(urow, role="hero", cite=["p1.1"]).items()
              if k != "producer"}
    _reuse["reuse"] = "reg1"
    _uplan_reuse = dict(uplan, assets=[_reuse],
                        empty_panels=[{"panel": "p1.2", "reason": "blank"}])
    t(check(_uplan_reuse,
            {"entries": [{"id": "reg1", "status": "approved",
                          "medium": "image", "role": "Hero"}]},
            catalog_ids(d), bounds=ub, row_shape="unique") is not None,
      "reuse registry role Hero non-slug refused, exact slug only (r19-4)")
    t(check(_uplan_reuse,
            {"entries": [{"id": "reg1", "status": "approved",
                          "medium": "image", "role": "hero"}]},
            catalog_ids(d), bounds=ub, row_shape="unique") is None,
      "reuse registry role hero exact canonical slug accepted (r19-4)")
    print(f"plan_check selftest {ok}/170")
    return 0 if ok == 170 else 3


def note_rows(path, n):
    try:
        lines = open(path).read().splitlines()
    except OSError as e:
        return str(e)
    rows = [x for x in lines if x.startswith("rows:")]
    if rows != [f"rows: {n}"]:
        return f"note rows line {rows!r} != exactly 'rows: {n}'"
    # r12: a heading/capitalised/indented rows line beside the bound one
    # ("# rows: 999") was ignored while a human reads two counts.
    # r14 (prior r13-2): zero-width and link-form rows/result/instance
    # lines beside the bound honest note were ignored by this parser
    # too. One exact plain line per bound key; every other spelling
    # (zero-width stripped before matching, [key](url) link form,
    # markdown wrappers) is a contradictory second claim.
    seen = set()
    for x in lines:
        exact = re.match(r"^(rows|result|instance): ", x)
        if exact and exact.group(1) not in seen:
            seen.add(exact.group(1))
            continue
        clean = re.sub(r"[\u200b\u200c\u200d\ufeff\u00ad]", "", x)
        if re.match(
                r"^\s*(?:>\s*)*(?:#{1,6}\s+)?"
                r"(?:[-*+]\s+(?:\[[ xX]\]\s+)?|\[[ xX]\]\s+|\|\s*)?\s*"
                r"(?:\*\*|__|~~|\*|_|`|\"|')?\[?"
                r"(rows|result|instance)"
                r"(?:\]\([^)]*\)|\]\[[^\]]*\])?"
                r"(?:\*\*|__|~~|\*|_|`|\"|')?\s*[:=|]",
                clean, re.I):
            return f"note carries a contradictory variant bound-key line {x!r}"
    return None


def bind_file_sha(path, header_sha, label):
    """None if the file's sha256 starts with header_sha (12-64 hex)."""
    if not re.fullmatch(r"[0-9a-f]{12,64}", str(header_sha)):
        return f"{label} {header_sha!r} is not 12-64 hex chars"
    digest = hashlib.sha256(open(path, "rb").read()).hexdigest()
    if not digest.startswith(str(header_sha)):
        return f"{label} file sha does not match plan header {label}"
    return None


def _front_matter(path):
    return _front_matter_text(open(path).read())


def _front_matter_text(text):
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    fm = {}
    for x in lines[1:]:
        if x.strip() == "---":
            return fm
        m = re.match(r"^([A-Za-z_][A-Za-z0-9_]*):\s*(.*)$", x)
        if m:
            # r13 (prior r12 line): CLAIMED_HEAD / claimed_HEAD / Claimed_By
            # matched the exact-key branch as distinct keys and never
            # reached the variant poison below; any capitalisation of a
            # bound key other than the exact spelling poisons it.
            if m.group(1).casefold() in ("claimed_by", "claimed_at", "claimed_head") \
                    and m.group(1) != m.group(1).casefold():
                fm[m.group(1).casefold()] = None
                continue
            if m.group(1) in fm:
                fm[m.group(1)] = None  # duplicate marker
            else:
                fm[m.group(1)] = m.group(2).strip().strip('"').strip("'").strip()
            continue
        # r12: capitalised/indented/heading bound-key lines beside the
        # bound ones (Claimed_head: <fake>, indented claimed_by: mallory)
        # were ignored; any variant spelling of a bound key poisons it.
        # r14 (prior r13-1): bullet, bold, table, blockquote, checkbox,
        # code-span, hyphenated and zero-width bound-key lines beside
        # the bound ones were still ignored. Strip zero-width/format
        # chars, then match every markdown wrapper around the key.
        clean = re.sub(r"[\u200b\u200c\u200d\ufeff\u00ad]", "", x)
        v = re.match(
            r"^\s*(?:>\s*)*(?:#{1,6}\s+)?"
            r"(?:[-*+]\s+(?:\[[ xX]\]\s+)?|\[[ xX]\]\s+|\|\s*)?\s*"
            r"(?:\*\*|__|~~|\*|_|`|\"|')?"
            r"(claimed[-_](?:by|at|head))"
            r"(?:\*\*|__|~~|\*|_|`|\"|')?\s*[:=|]",
            clean, re.I)
        if v:
            fm["claimed_" + v.group(1).casefold().rsplit("-", 1)[-1]
               .rsplit("_", 1)[-1]] = None
    return None


def claimed_at_error(value):
    """claimed_at must be a timezone-aware instant not in the future
    (r11: claimed_at banana passed; 300 s clock skew allowed)."""
    try:
        dt = datetime.datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        return f"claimed_at {value!r} is not an ISO instant"
    if dt.tzinfo is None:
        return f"claimed_at {value!r} carries no timezone"
    if dt > datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(seconds=300):
        return f"claimed_at {value!r} is in the future"
    return None


def resolve_claimed_head(path, value):
    """MAIN-1219 (ASSET-PLAN v19): the claim head is unknown at mint, so a
    minted check passes the literal `job`; the single front-matter
    claimed_head is then read from the job file and must still pass every
    claimed_head_error binding (40-hex, fresh-at-claim ancestor of the claim
    commit). Any other value is returned unchanged."""
    if value != "job":
        return value
    fm = _front_matter(path)
    return str((fm or {}).get("claimed_head") or "")


def _git_root_and_rel(path):
    """(root, rel-in-repo) for the claimed_head binding, or (None, error).
    Normal layout: a .git ancestor of the job file. API-sync layout
    (r-1078, both sides blocked): plans/ syncs beside the clone, so no
    .git ancestor exists and every ASSET-PLAN check refused exit 3 on
    layout alone. SZ_GIT_ROOT then names the clone root and a job path
    under .../plans/ maps to section-zero/jobs/plans/... in the repo;
    a job path already inside SZ_GIT_ROOT maps by relpath. A mapping
    that escapes the repo, or an SZ_GIT_ROOT with no .git, refuses --
    never a silent pass on an unverifiable head."""
    ap = os.path.abspath(path)
    cur = os.path.dirname(ap)
    while True:
        if os.path.exists(os.path.join(cur, ".git")):
            return cur, os.path.relpath(ap, cur)
        parent = os.path.dirname(cur)
        if parent == cur:
            break
        cur = parent
    env = os.environ.get("SZ_GIT_ROOT") or ""
    if not env:
        return None, ("job file is not in a git repo and SZ_GIT_ROOT is "
                      "unset; claimed_head cannot be verified (set "
                      "SZ_GIT_ROOT to the sibling clone, r-1078)")
    root = os.path.abspath(env)
    if not os.path.exists(os.path.join(root, ".git")):
        return None, f"SZ_GIT_ROOT {env!r} has no .git; claimed_head cannot be verified"
    rel = os.path.relpath(ap, root)
    if rel.startswith(".." + os.sep) or rel == "..":
        marker = os.sep + "plans" + os.sep
        idx = ap.rfind(marker)
        if idx < 0:
            return None, (f"job file {ap} is outside SZ_GIT_ROOT {root} and "
                          "not under a plans/ tree; no repo path mapping")
        rel = os.path.join("section-zero", "jobs", "plans",
                           ap[idx + len(marker):])
    if rel.startswith(".." + os.sep):
        return None, f"mapped job path {rel} escapes SZ_GIT_ROOT {root}"
    return root, rel


def claimed_head_error(path, expect):
    """None iff front-matter claimed_head == expect, claimed_by/at are
    non-blank, expect is a real ancestor of the first commit introducing
    that claimed_head line with no intervening commit predating
    claimed_at (r10/TLDR-1232: stale root
    ancestor, body-line claimed_head and quoted-space claim fields all
    passed r9; same claim-commit binding as json_checks claimed-head)."""
    if not re.fullmatch(r"[0-9a-f]{40}", str(expect)):
        return f"claimed_head {expect!r} is not a full 40-hex sha"
    fm = _front_matter(path)
    if fm is None:
        return "job file has no closed front matter; claimed_head must be a front-matter field"
    if fm.get("claimed_head") != expect:
        return f"job file front-matter claimed_head {fm.get('claimed_head')!r} != claimed_head {expect!r}"
    for k in ("claimed_by", "claimed_at"):
        if not fm.get(k):
            return f"{k} empty/blank beside claimed_head in job file front matter"
    bad = claimed_at_error(fm["claimed_at"])
    if bad:
        return bad
    root, rel = _git_root_and_rel(path)
    if not root:
        return rel
    if subprocess.run(["git", "-C", root, "cat-file", "-e", f"{expect}^{{commit}}"],
                      capture_output=True).returncode:
        return f"claimed_head {expect} is not a commit in {root}"
    # tldr1313: the sibling clone's checked-out HEAD is main, not the
    # jobs branch the claim came from; the fetched branch head is
    # FETCH_HEAD. Ancestor + claim-commit search run against it when it
    # resolves, else HEAD (normal layout, selftest repos).
    _ref = "FETCH_HEAD" if subprocess.run(
        ["git", "-C", root, "rev-parse", "-q", "--verify", "FETCH_HEAD^{commit}"],
        capture_output=True).returncode == 0 else "HEAD"
    if subprocess.run(["git", "-C", root, "merge-base", "--is-ancestor",
                       expect, _ref], capture_output=True).returncode:
        return (f"claimed_head {expect} is not an ancestor of {_ref} in {root} "
                "(not the head this history was claimed from)")
    # r12: claimed_at 2020 inside the claim commit passed; it must not
    # predate the claimed_head commit (120 s skew, as json_checks
    # claimed-head applies).
    head_time = subprocess.run(
        ["git", "-C", root, "show", "-s", "--format=%cI", expect],
        capture_output=True, text=True).stdout.strip()
    try:
        head_at = datetime.datetime.fromisoformat(
            head_time.replace("Z", "+00:00"))
        claimed_at = datetime.datetime.fromisoformat(
            str(fm["claimed_at"]).replace("Z", "+00:00"))
    except ValueError:
        return f"cannot read claimed_head commit time {head_time!r}"
    if claimed_at < head_at - datetime.timedelta(seconds=120):
        return (f"claimed_at {fm['claimed_at']} predates the claimed_head "
                f"commit {head_time} (claimed before that head existed)")
    log = subprocess.run(["git", "-C", root, "log", "--reverse", "--format=%H",
                          _ref, f"-S{expect}", "--", rel], capture_output=True, text=True)
    claim_commit = None
    for commit in log.stdout.split():
        show = subprocess.run(["git", "-C", root, "show", f"{commit}:{rel}"],
                              capture_output=True, text=True)
        if show.returncode == 0 and re.search(
                rf'^claimed_head:\s*"?{expect}"?\s*$', show.stdout, re.M):
            claim_commit = commit; break
    if not claim_commit:
        return (f"no commit introduces claimed_head {expect} into {rel}; "
                "the claim is not committed, so claimed_head is unbound")
    # r11: claimed_by/claimed_at were self-reported after the claim commit;
    # they must equal the values that commit introduced claimed_head with.
    show = subprocess.run(["git", "-C", root, "show", f"{claim_commit}:{rel}"],
                          capture_output=True, text=True)
    cfm = _front_matter_text(show.stdout) if show.returncode == 0 else None
    if not cfm:
        return f"claim commit {claim_commit[:12]} job file has no front matter"
    for k in ("claimed_by", "claimed_at", "claimed_head"):
        if cfm.get(k) != fm.get(k):
            return (f"{k} {fm.get(k)!r} != claim-commit value {cfm.get(k)!r} "
                    "(claim fields rewritten after the claim commit)")
    # TLDR-1232 run evidence (ASSET-PLAN-U4-ravi-R2 BLOCKED): the old
    # parent/grandparent distance rule is arbitrary under the batch
    # pusher -- unrelated lanes' commits land between claimed_head and
    # the claim commit, so an honest claim refused. Freshness is time,
    # not distance: claimed_head must be an ancestor of the claim
    # commit and no intervening commit may predate claimed_at (120 s
    # fetch-to-claim skew, same as the head-time check above); a stale
    # ancestor has intervening commits from before the claim.
    if subprocess.run(["git", "-C", root, "merge-base", "--is-ancestor",
                       expect, claim_commit], capture_output=True).returncode:
        return (f"claimed_head {expect} is not an ancestor of the claim "
                f"commit {claim_commit[:12]} (not the head checked at claim)")
    between = subprocess.run(
        ["git", "-C", root, "rev-list", "--format=%cI",
         f"{expect}..{claim_commit}"], capture_output=True, text=True).stdout
    times = [ln for ln in between.splitlines() if not ln.startswith("commit ")]
    # first time is the claim commit itself (batch delay is not staleness)
    for tline in times[1:]:
        try:
            t = datetime.datetime.fromisoformat(tline.replace("Z", "+00:00"))
        except ValueError:
            return f"cannot read intervening commit time {tline!r}"
        if t < claimed_at - datetime.timedelta(seconds=120):
            return (f"claimed_head {expect} was already superseded before "
                    f"claimed_at {fm['claimed_at']} (intervening commit "
                    f"{tline}; stale ancestor, not the fresh head at claim)")
    return None


def beat_ids_error(transcript_path, beat_ids):
    """Every mint beat_id must appear as a whole token in the sha-bound
    transcript file (r10: cue:FAKE99 with FAKE99 added at mint passed)."""
    text = open(transcript_path, encoding="utf-8", errors="replace").read()
    for b in sorted(beat_ids):
        if not re.search(r"(?<![A-Za-z0-9_-])" + re.escape(b) + r"(?![A-Za-z0-9_-])", text):
            return f"beat_id {b!r} does not appear in the transcript file"
    return None


def panels_error(standards_path, claimed):
    """panels_per_page defined exactly once, in the visual group, of a
    standards file whose named groups (visual/audio/structure, this
    type's standards_groups) are group shapes (r12: structure-only,
    banana-group, duplicate same-value and scalar-group files with a
    nested panels_per_page all passed the anywhere-walk; r10: inflated
    999 widened cite bounds). A group shape is a non-empty object or a
    non-empty entry list of objects. Any panels_per_page definition
    anywhere else (other group, nested, direct key) counts and refuses."""
    doc = load_strict(standards_path)
    if isinstance(doc, dict) and isinstance(doc.get("standards"), dict):
        doc = doc["standards"]
    if not isinstance(doc, dict):
        return "standards file is not an object of named groups (missing standard = STOP)"
    for g in ("visual", "audio", "structure"):
        gv = doc.get(g)
        if not ((isinstance(gv, dict) and gv) or
                (isinstance(gv, list) and gv and
                 all(isinstance(x, dict) for x in gv))):
            return (f"standards group {g!r} missing, empty or not a group "
                    "shape (object/entry list) (missing standard = STOP)")
    defs = []  # (path, value) for every definition anywhere
    def walk(x, path):
        if isinstance(x, dict):
            if "panels_per_page" in x:
                defs.append((path, x["panels_per_page"]))
            if x.get("key") == "panels_per_page":
                defs.append((path, x.get("value")))
            for k, v in x.items():
                walk(v, path + (k,))
        elif isinstance(x, list):
            for i, v in enumerate(x):
                walk(v, path + (i,))
    walk(doc, ())
    def in_visual(path):
        # direct visual definition only: visual.panels_per_page or a
        # visual entry-list item {key: panels_per_page, value: N}
        return path == ("visual",) or (len(path) == 2 and path[0] == "visual" and isinstance(path[1], int))
    if len(defs) != 1 or not in_visual(defs[0][0]):
        return ("panels_per_page must be defined exactly once in the "
                f"visual group, found {defs!r} (missing standard = STOP)")
    val = defs[0][1]
    if isinstance(val, bool) or not isinstance(val, int) or val < 1:
        return f"standards panels_per_page {val!r} is not a positive integer"
    if val != claimed:
        return f"panels_per_page {claimed} != standards value {val}"
    return None


def pdf_page_count(path):
    """Page count from the page tree only (r11: an orphan /Type/Page
    object outside Kids made a 2-page PDF count 3). Root /Pages is found
    via trailer /Root -> catalog /Pages (fallback: the single /Type/Pages
    object); Kids are walked recursively and every /Count is cross-checked
    against the leaves under it. Stream content, % comments and literal
    strings are stripped first (r10). If Kids refs cannot resolve (page
    dicts inside compressed object streams), the root /Count stands.
    None if no page tree / Count mismatch / cycle."""
    data = open(path, "rb").read()
    if not data.startswith(b"%PDF"):
        return None
    data = re.sub(rb"stream\r?\n.*?endstream", b"stream endstream", data, flags=re.S)
    data = re.sub(rb"%[^\r\n]*", b"", data)
    data = re.sub(rb"\((?:\\.|[^\\()])*\)", b"()", data)
    objs = {}
    for m in re.finditer(rb"(\d+)\s+\d+\s+obj\b(.*?)endobj", data, re.S):
        objs[int(m.group(1))] = m.group(2)  # later definition wins (incremental update)
    def ref(body, key):
        m = re.search(rb"/" + key + rb"\s+(\d+)\s+\d+\s+R", body or b"")
        return int(m.group(1)) if m else None
    def is_type(body, name):
        return bool(re.search(rb"/Type\s*/" + name + rb"(?![a-zA-Z])", body or b""))
    root_pages = None
    roots = re.findall(rb"/Root\s+(\d+)\s+\d+\s+R", data)
    if roots:
        root_pages = ref(objs.get(int(roots[-1])), b"Pages")
    if root_pages is None:
        pages_nodes = [n for n, b in objs.items() if is_type(b, b"Pages")]
        if len(pages_nodes) == 1:
            root_pages = pages_nodes[0]
    if root_pages is None or root_pages not in objs:
        return None
    def count_of(body):
        m = re.search(rb"/Count\s+(\d+)", body or b"")
        return int(m.group(1)) if m else None
    def walk(num, seen):
        """Distinct leaves under num; None on mismatch/cycle/duplicate
        kid/unresolved kid (r12: Kids listing the same page twice with
        /Count 2 counted 2 on one distinct page, and one real kid plus
        an unresolved kid trusted /Count 999; the root /Count is never
        trusted over the Kids tree)."""
        if num in seen:
            return None
        seen.add(num)
        body = objs.get(num)
        if body is None:
            return None  # unresolved Kids ref: refuse, never trust /Count
        kids_m = re.search(rb"/Kids\s*\[(.*?)\]", body, re.S)
        if kids_m is None:
            return 1 if is_type(body, b"Page") else None
        kids = [int(x) for x in re.findall(rb"(\d+)\s+\d+\s+R", kids_m.group(1))]
        if not kids or len(set(kids)) != len(kids):
            return None
        total = 0
        for k in kids:
            sub = walk(k, seen)
            if sub is None:
                return None
            total += sub
        declared = count_of(body)
        if declared is not None and declared != total:
            return None
        return total
    leaves = walk(root_pages, set())
    if isinstance(leaves, int):
        return leaves if leaves >= 1 else None
    return None


def pdf_pages_error(path, claimed):
    actual = pdf_page_count(path)
    if actual is None:
        return f"pdf file {path!r} has no countable pages (not a parseable PDF)"
    if actual != claimed:
        return f"pdf_pages {claimed} != actual PDF page count {actual}"
    return None


def main(a):
    if a[:1] == ["--selftest"]:
        return selftest()
    expect, pos, opts = {}, [], {}
    it = iter(a)
    for x in it:
        if x.startswith("--expect-"):
            expect[x[9:].replace("-", "_")] = next(it, "")
        elif x == "--require-flag-reason":
            opts[x] = "1"
        elif x in ("--pdf-pages", "--panels-per-page", "--beat-ids", "--note",
                   "--pdf-file", "--transcript-file", "--job-file",
                   "--claimed-head", "--standards-file", "--row-shape"):
            opts[x] = next(it, "")
        else:
            pos.append(x)
    if len(pos) != 3 or not all(k in opts for k in
                                ("--pdf-pages", "--panels-per-page", "--beat-ids",
                                 "--pdf-file", "--transcript-file",
                                 "--job-file", "--claimed-head")):
        print(__doc__); return 2
    if "--standards-file" not in opts:
        # r11: the standards argument was accepted and ignored; without it
        # panels_per_page is mint-trusted, so its absence refuses.
        print("REFUSED --standards-file required (panels_per_page must bind "
              "to the standards file, never to the mint value alone)")
        return 3
    try:
        bounds = {"pdf_pages": int(opts["--pdf-pages"]),
                  "panels_per_page": int(opts["--panels-per-page"]),
                  "beat_ids": set() if opts["--beat-ids"] == "none"
                  else set(opts["--beat-ids"].split(","))}
        if bounds["pdf_pages"] < 1 or bounds["panels_per_page"] < 1:
            raise ValueError("bounds must be positive")
    except ValueError as e:
        print(f"plan_check: {e}"); return 2
    try:
        plan = load_strict(pos[0]); registry = load_strict(pos[1])
    except DupKey as e:
        print(f"REFUSED {e}"); return 3
    except (OSError, ValueError) as e:
        print(f"plan_check: {e}"); return 2
    if not isinstance(plan, dict):
        print("REFUSED plan is not an object"); return 3
    try:
        for path, key in ((pos[1], "registry_sha"),
                          (opts["--pdf-file"], "pdf_sha"),
                          (opts["--transcript-file"], "transcript_sha")):
            bad = bind_file_sha(path, plan.get(key, ""), key)
            if bad:
                print("REFUSED " + bad); return 3
    except OSError as e:
        print(f"plan_check: {e}"); return 2
    try:
        bad = pdf_pages_error(opts["--pdf-file"], bounds["pdf_pages"])
    except OSError as e:
        print(f"plan_check: {e}"); return 2
    if not bad:
        # r11: beat_ids_error / panels_error existed but main never called
        # them, so cue:FAKE99, cite p1.999 under an inflated mint
        # panels_per_page, and a nonexistent standards file all exited 0.
        try:
            bad = beat_ids_error(opts["--transcript-file"], bounds["beat_ids"])
        except OSError as e:
            print(f"REFUSED transcript file unreadable: {e}"); return 3
    if not bad:
        try:
            bad = panels_error(opts["--standards-file"], bounds["panels_per_page"])
        except (OSError, ValueError) as e:
            print(f"REFUSED standards file missing/unreadable: {e}"); return 3
    if not bad:
        bad = check(plan, registry, catalog_ids(pos[2]), expect or None, bounds,
                    row_shape=opts.get("--row-shape", "occurrence"),
                    require_flag_reason="--require-flag-reason" in opts)
    if not bad and "--note" in opts:
        bad = note_rows(opts["--note"], len(plan["assets"]))
    if not bad:
        try:
            bad = claimed_head_error(opts["--job-file"], resolve_claimed_head(opts["--job-file"], opts["--claimed-head"]))
        except OSError as e:
            print(f"plan_check: {e}"); return 2
    print(("REFUSED " + bad) if bad else
          f"OK plan {plan.get('unit')} {len(plan['assets'])} rows")
    return 3 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
