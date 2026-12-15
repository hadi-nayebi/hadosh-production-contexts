#!/usr/bin/env python3
"""plan_check — validate one asset plan against registry + catalog (Noema ASSET-PLAN r1).

Usage: plan_check.py PLAN REGISTRY CATALOG_DIR --pdf-pages N
  --panels-per-page M --beat-ids id,id,...|none --pdf-file UNIT_PDF
  --transcript-file UNIT_TRANSCRIPT --job-file JOB_INSTANCE_MD
  --claimed-head SHA [--expect-unit U]
  [--expect-pdf-sha S] [--expect-registry-sha S] [--expect-transcript-sha S]
  [--note SUBMIT_NOTE]  (note rows line must be exactly `rows: <plan rows>`)
Plan JSON: {unit, pdf_sha, registry_sha, transcript_sha, assets:[{id, medium,
  role, cite, producer XOR reuse}]}. depends is modifier-producer-only, never
  on a reuse row (Noema ASSET-PLAN r6). Medium: audio|image|video|blender|motion|data.
Cite shape: p<page>.<panel> canonical (p3.2, never p03.02) or cue:<beat_id>
for a sound cue with no panel. Producer must be on the explicit per-medium
whitelist below (asset-group producing types only). Reuse must name a
registry asset with status approved and matching medium and role.
Registry JSON: {assets:[{id, status, medium, role}]}. The registry file's
sha256 must start with the plan header registry_sha (Noema ASSET-PLAN r4);
header shas are 12-64 hex chars, so a 1-char prefix cannot bind (r7).
pdf_sha and transcript_sha bind the same way to the --pdf-file and
--transcript-file bytes, never only to mint-supplied expect arguments, and
--job-file must carry exactly one claimed_head front-matter line equal to
--claimed-head (r8).
Repeated identical elements are separate rows distinguished by an integer
occurrence field (r7); depends cycles refuse (r7); cites must exist inside
the PDF page/panel bounds and transcript beat ids given on the CLI (r7).
Exit: 0 ok · 3 refused (printed) · 2 usage/unreadable.
"""
import hashlib, json, os, re, subprocess, sys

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
ROW_KEYS = {"id", "medium", "role", "cite", "producer", "reuse", "depends", "occurrence"}
MODIFIERS = {"AUD-WORD-ONSETS", "BL-MATERIAL", "BL-LIGHT-CAMERA", "BL-ANIMATE", "VID-EDIT", "MG-RIG"}
def norm_role(x): return " ".join(str(x).strip().casefold().split())


def check(plan, registry, catalog_ids, expect=None, bounds=None):
    if not isinstance(plan, dict):
        return "plan is not an object"
    for k in ("unit", "pdf_sha", "registry_sha", "transcript_sha"):
        if not str(plan.get(k, "")).strip():
            return f"plan header missing {k}"
        if expect and expect.get(k) and plan[k] != expect[k]:
            return f"plan header {k} {plan[k]!r} != expected {expect[k]!r}"
        if k.endswith("_sha") and not re.fullmatch(r"[0-9a-f]{12,64}", str(plan[k])):
            return f"plan header {k} {plan[k]!r} is not 12-64 hex chars"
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
            if bounds and (int(page) > bounds["pdf_pages"]
                           or int(panel) > bounds["panels_per_page"]):
                return f"{rid}: cite {cite} outside PDF bounds {bounds['pdf_pages']} pages x {bounds['panels_per_page']} panels"
        elif r["medium"] != "audio":
            return f"{rid}: cue cite on a {r['medium']} row (cue is audio-only)"
        elif bounds is not None and cite[4:] not in bounds["beat_ids"]:
            return f"{rid}: cue cite {cite} names no transcript beat"
        occ = r.get("occurrence")
        if occ is not None and (not isinstance(occ, int) or isinstance(occ, bool) or occ < 1):
            return f"{rid}: occurrence {occ!r} is not a positive integer"
        key = (cite, norm_role(r["role"]), r["medium"], occ)
        if key in seen_cites:
            return f"{rid}: duplicate cite+role+medium+occurrence row {key} (repeated identical elements need distinct occurrence)"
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
    reg = {"assets": [{"id": "a1", "status": "approved",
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
    # r9: claimed_head must be a real ancestor commit, pdf_pages the real count
    subprocess.run(["git", "-C", d, "init", "-q"], capture_output=True)
    subprocess.run(["git", "-C", d, "-c", "user.email=t@t", "-c", "user.name=t",
                    "commit", "-q", "--allow-empty", "-m", "head"], capture_output=True)
    head = subprocess.run(["git", "-C", d, "rev-parse", "HEAD"],
                          capture_output=True, text=True).stdout.strip()
    job = os.path.join(d, "job.md")
    open(job, "w").write(f'---\nclaimed_by: "w"\nclaimed_at: "2026-12-15T10:00:00-05:00"\n'
                         f'claimed_head: "{head}"\n---\n')
    t(claimed_head_error(job, head) is None,
      "claimed_head real ancestor commit accepted (r9)")
    fake = "a" * 40
    open(job, "w").write(f'---\nclaimed_by: "w"\nclaimed_at: "2026-12-15T10:00:00-05:00"\n'
                         f'claimed_head: "{fake}"\n---\n')
    t(claimed_head_error(job, fake) is not None,
      "fake claimed_head aaaa... equality refused, not a commit (r9)")
    t(claimed_head_error(job, "def456def456") is not None,
      "claimed_head mismatch/short refused (r8)")
    open(job, "w").write('---\nclaimed_by: "w"\n---\n')
    t(claimed_head_error(job, head) is not None,
      "claimed_head missing from job file refused (r8)")
    open(job, "w").write(f"claimed_head: {head}\nclaimed_head: {head}\n")
    t(claimed_head_error(job, head) is not None,
      "duplicate claimed_head lines refused (r8)")
    pdf2 = os.path.join(d, "two.pdf")
    open(pdf2, "wb").write(b"%PDF-1.4\n1 0 obj<</Type/Pages/Count 2>>endobj\n"
                           b"2 0 obj<</Type/Page>>endobj\n3 0 obj<</Type/Page>>endobj\n")
    t(pdf_pages_error(pdf2, 2) is None, "pdf_pages equals actual page count accepted (r9)")
    t(pdf_pages_error(pdf2, 999) is not None,
      "inflated mint pdf_pages refused against actual PDF (r9)")
    t(pdf_pages_error(pdf, 1) is not None,
      "pdf with no countable pages refused (r9)")
    print(f"plan_check selftest {ok}/57")
    return 0 if ok == 57 else 3


def note_rows(path, n):
    try:
        lines = open(path).read().splitlines()
    except OSError as e:
        return str(e)
    rows = [x for x in lines if x.startswith("rows:")]
    if rows != [f"rows: {n}"]:
        return f"note rows line {rows!r} != exactly 'rows: {n}'"
    return None


def bind_file_sha(path, header_sha, label):
    """None if the file's sha256 starts with header_sha (12-64 hex)."""
    if not re.fullmatch(r"[0-9a-f]{12,64}", str(header_sha)):
        return f"{label} {header_sha!r} is not 12-64 hex chars"
    digest = hashlib.sha256(open(path, "rb").read()).hexdigest()
    if not digest.startswith(str(header_sha)):
        return f"{label} file sha does not match plan header {label}"
    return None


def claimed_head_error(path, expect):
    """None if job file has exactly one claimed_head line == expect AND
    expect is a real commit ancestor of HEAD (r9: fake aaaaaaaaaaaa written
    in both job file and resolve passed equality; same proof as
    json_checks claimed-head for ASSET-RELINK)."""
    if not re.fullmatch(r"[0-9a-f]{40}", str(expect)):
        return f"claimed_head {expect!r} is not a full 40-hex sha"
    text = open(path).read().splitlines()
    lines = [x for x in text if x.startswith("claimed_head:")]
    if len(lines) != 1:
        return f"job file claimed_head lines {lines!r} != exactly one"
    m = re.fullmatch(r'claimed_head:\s*"?([0-9a-f]{40})"?\s*', lines[0])
    if not m or m.group(1) != expect:
        return f"job file {lines[0]!r} != claimed_head {expect!r}"
    for k in ("claimed_by", "claimed_at"):
        if not any(re.match(rf"{k}:\s*\S", x) and not re.match(rf'{k}:\s*""?\s*$', x)
                   for x in text):
            return f"{k} empty beside claimed_head in job file"
    root, cur = None, os.path.dirname(os.path.abspath(path))
    while True:
        if os.path.exists(os.path.join(cur, ".git")):
            root = cur; break
        parent = os.path.dirname(cur)
        if parent == cur:
            break
        cur = parent
    if not root:
        return "job file is not in a git repo; claimed_head cannot be verified"
    if subprocess.run(["git", "-C", root, "cat-file", "-e", f"{expect}^{{commit}}"],
                      capture_output=True).returncode:
        return f"claimed_head {expect} is not a commit in {root}"
    if subprocess.run(["git", "-C", root, "merge-base", "--is-ancestor",
                       expect, "HEAD"], capture_output=True).returncode:
        return (f"claimed_head {expect} is not an ancestor of HEAD in {root} "
                "(not the head this history was claimed from)")
    return None


def pdf_page_count(path):
    """Page count from the PDF bytes: /Type /Page objects, else the
    /Type /Pages /Count. None if neither is present (r9: pdf_pages was
    mint-counted, an inflated value widened cite bounds unchecked)."""
    data = open(path, "rb").read()
    if not data.startswith(b"%PDF"):
        return None
    n = len(re.findall(rb"/Type\s*/Page(?![a-zA-Z])", data))
    if n:
        return n
    counts = [int(c) for c in re.findall(rb"/Type\s*/Pages\b[^>]*?/Count\s+(\d+)", data, re.S)]
    counts += [int(c) for c in re.findall(rb"/Count\s+(\d+)[^>]*?/Type\s*/Pages\b", data, re.S)]
    return max(counts) if counts else None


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
        elif x in ("--pdf-pages", "--panels-per-page", "--beat-ids", "--note",
                   "--pdf-file", "--transcript-file", "--job-file",
                   "--claimed-head"):
            opts[x] = next(it, "")
        else:
            pos.append(x)
    if len(pos) != 3 or not all(k in opts for k in
                                ("--pdf-pages", "--panels-per-page", "--beat-ids",
                                 "--pdf-file", "--transcript-file",
                                 "--job-file", "--claimed-head")):
        print(__doc__); return 2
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
        plan = json.load(open(pos[0])); registry = json.load(open(pos[1]))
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
        bad = check(plan, registry, catalog_ids(pos[2]), expect or None, bounds)
    if not bad and "--note" in opts:
        bad = note_rows(opts["--note"], len(plan["assets"]))
    if not bad:
        try:
            bad = claimed_head_error(opts["--job-file"], opts["--claimed-head"])
        except OSError as e:
            print(f"plan_check: {e}"); return 2
    print(("REFUSED " + bad) if bad else
          f"OK plan {plan.get('unit')} {len(plan['assets'])} rows")
    return 3 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
