#!/usr/bin/env python3
"""composite_check — close proof for composite parents (UNIT-PDF, ASSET-PACK).

Noema r2 2026-12-15: jobs.py children counts CANCELLED/INVALIDATED as
finished and reads neither scope, source sha, duplicates nor done_at order;
the pdfscore jq inverted the final gate (approved failed, stale stamped
passed); the ASSET-PACK coverage jq passed an empty plan and stale reuse.
This checker derives the expected child set, binds unit/source/plan/pdf
shas, and refuses extras beyond named redos (redo_of -> DONE replacement).

Usage (exit 0 ok, 3 refused with reason, 2 usage/unreadable):
  composite_check.py children --instance ID --unit U --source-sha S
      --expect-types A,B,C [--stage close|mint]
  composite_check.py status --instance ID --unit U --status FILE
  composite_check.py pdf-final --unit U --status FILE   (pdfscore JSON on stdin)
  composite_check.py note --note FILE --unit U --children N/N --status FILE
  composite_check.py asset-children --instance ID --unit U --plan FILE
  composite_check.py coverage --plan FILE --registry FILE --unit U
      --pdf-sha S --plan-sha S
  composite_check.py asset-note --note FILE --unit U --plan FILE --plan-sha S
  composite_check.py one-open --type T --unit U --instance ID
  composite_check.py --selftest
Instances: $JOBS_INST_DIR or plans/job_instances (same convention as jobs.py).
Status file lines: `- <child_id> <TYPE> <LIFECYCLE>`, header `unit: U`,
`final_pdf_sha256: <64hex>`. Producer/register children name their plan row
in objective as `plan_row: <id>`. Registry entry: {id, status: approved,
unit, pdf_sha, asset_sha256} (+ reuse_approved_for: [plan_sha] for reuse).
"""
import glob, hashlib, json, os, re, sys

INST = os.environ.get("JOBS_INST_DIR", "plans/job_instances")
DONE = ("DONE", "LANDED", "CONDENSED")
OPEN = ("PLANNED", "PENDING", "HELD", "FROZEN", "CLAIMABLE", "CLAIMED",
        "RUNNING", "BLOCKED", "SUBMITTED", "SEALED", "IN_REVIEW")
HEX64 = re.compile(r"^[0-9a-f]{64}$")


def refuse(msg):
    print(f"COMPOSITE REFUSED: {msg}"); return 3


def read_inst(path):
    t = open(path).read()
    m = re.match(r"^---\n(.*?)\n---\n?(.*)$", t, re.S)
    if not m:
        raise ValueError(f"{path}: no front matter")
    import yaml
    return yaml.safe_load(m.group(1)) or {}


def all_inst():
    return [read_inst(p) for p in sorted(glob.glob(os.path.join(INST, "*.md")))]


def kids_of(iid):
    return [fm for fm in all_inst() if fm.get("parent_instance") == iid]


def unit_of(fm):
    return str((fm.get("scope") or {}).get("unit", ""))


def check_scope_source(kids, unit, source_sha=None):
    for k in kids:
        if unit_of(k) != str(unit):
            return f"child {k.get('instance_id')} scope.unit {unit_of(k)!r} != {unit!r}"
        if source_sha and not any(source_sha in str(s) for s in (k.get("source") or [])):
            return f"child {k.get('instance_id')} source does not pin sha {source_sha}"
    return None


def named_redo_dead(kids):
    """CANCELLED/INVALIDATED/REJECTED children are allowed only as named
    redos: a DONE child whose redo_of names them. Returns (dead_ids, error)."""
    done_ids = {k["instance_id"] for k in kids if k.get("lifecycle") in DONE}
    replaced = {k.get("redo_of") for k in kids
                if k.get("lifecycle") in DONE and k.get("redo_of")}
    dead = set()
    for k in kids:
        if k.get("lifecycle") in ("CANCELLED", "INVALIDATED", "REJECTED", "FAILED", "KILLED"):
            if k["instance_id"] not in replaced:
                return None, (f"child {k['instance_id']} ({k.get('type_id')}) is "
                              f"{k.get('lifecycle')} with no DONE redo naming it")
            dead.add(k["instance_id"])
    return dead, None


def cmd_children(a):
    kids = kids_of(a["instance"])
    if not kids:
        return refuse(f"no children of {a['instance']}")
    err = check_scope_source(kids, a["unit"], a.get("source-sha"))
    if err:
        return refuse(err)
    expect = [t for t in a["expect-types"].split(",") if t]
    dead, err = named_redo_dead(kids)
    if err:
        return refuse(err)
    live = [k for k in kids if k["instance_id"] not in dead]
    extra = [k for k in live if k.get("type_id") not in expect]
    if extra:
        return refuse("extra children beyond expected types: " +
                      ", ".join(f"{k['instance_id']}({k.get('type_id')})" for k in extra))
    for t in expect:
        same = [k for k in live if k.get("type_id") == t]
        if a.get("stage", "close") == "mint":
            if len(same) != 1:
                return refuse(f"mint stage: {len(same)} live {t} children, want exactly 1")
        else:
            done = [k for k in same if k.get("lifecycle") in DONE]
            if len(done) != 1 or len(same) != 1:
                return refuse(f"{t}: {len(done)} DONE of {len(same)} live, want exactly 1 DONE")
    print(f"COMPOSITE CHILDREN OK {len(expect)}/{len(expect)} types, unit {a['unit']}")
    return 0


def parse_status(path):
    txt = open(path).read()
    if not txt.strip():
        raise ValueError("status file empty")
    unit = re.search(r"^unit:\s*(\S+)\s*$", txt, re.M)
    sha = re.search(r"^final_pdf_sha256:\s*([0-9a-f]{64})\s*$", txt, re.M)
    rows = re.findall(r"^-\s+(\S+)\s+(\S+)\s+(\S+)\s*$", txt, re.M)
    return (unit.group(1) if unit else None,
            sha.group(1) if sha else None, rows, txt)


def cmd_status(a):
    try:
        unit, sha, rows, _ = parse_status(a["status"])
    except (OSError, ValueError) as e:
        return refuse(str(e))
    if unit != str(a["unit"]):
        return refuse(f"status unit {unit!r} != {a['unit']!r}")
    if not sha:
        return refuse("status has no final_pdf_sha256 (64 hex)")
    kids = {k["instance_id"]: k for k in kids_of(a["instance"])}
    if not rows:
        return refuse("status lists no children")
    seen = set()
    for cid, typ, life in rows:
        k = kids.get(cid)
        if k is None:
            return refuse(f"status child {cid} is not a child of {a['instance']}")
        if k.get("type_id") != typ or k.get("lifecycle") != life:
            return refuse(f"status stale for {cid}: says {typ} {life}, "
                          f"instance is {k.get('type_id')} {k.get('lifecycle')}")
        seen.add(cid)
    missing = set(kids) - seen
    if missing:
        return refuse(f"status omits children: {sorted(missing)}")
    print(f"COMPOSITE STATUS OK {len(rows)} children, unit {unit}")
    return 0


def cmd_pdf_final(a):
    try:
        score = json.load(sys.stdin)
        unit, sha, _, _ = parse_status(a["status"])
    except (OSError, ValueError) as e:
        return refuse(f"unreadable score/status: {e}")
    if unit != str(a["unit"]):
        return refuse(f"status unit {unit!r} != {a['unit']!r}")
    if not sha:
        return refuse("status has no final_pdf_sha256 (64 hex)")
    if score.get("pdf_sha256") != sha:
        return refuse(f"status final_pdf_sha256 {sha} != pdfscore pdf_sha256 "
                      f"{score.get('pdf_sha256')!r} (score is for another PDF)")
    if score.get("score") != 100:
        return refuse(f"score {score.get('score')!r} != 100 (label {score.get('label')!r})")
    approved = score.get("label") == "approved"
    stamped_fresh = (score.get("stamped") is True and score.get("fresh") == "PASS"
                     and score.get("fresh_same_pdf") is True)
    if not (approved or stamped_fresh):
        return refuse(f"final gate not met: label {score.get('label')!r} "
                      f"stamped {score.get('stamped')!r} fresh {score.get('fresh')!r} "
                      f"fresh_same_pdf {score.get('fresh_same_pdf')!r}")
    print(f"COMPOSITE PDF-FINAL OK label {score.get('label')} score 100 sha {sha[:12]}")
    return 0


def note_text(path):
    txt = open(path).read()
    if not re.search(r"\S", txt):
        raise ValueError("note is empty/whitespace-only")
    return txt


def cmd_note(a):
    try:
        txt = note_text(a["note"])
        _, sha, _, _ = parse_status(a["status"])
    except (OSError, ValueError) as e:
        return refuse(str(e))
    for want in (f"unit: {a['unit']}", f"children: {a['children']}",
                 f"final_pdf_sha256: {sha}"):
        if want not in txt:
            return refuse(f"note missing {want!r}")
    print("COMPOSITE NOTE OK")
    return 0


def load_plan(path):
    plan = json.load(open(path))
    rows = plan.get("assets") if isinstance(plan, dict) else None
    if not isinstance(rows, list) or not rows:
        raise ValueError("plan assets is not a non-empty list")
    return plan, rows


def row_of(k):
    m = re.search(r"plan_row:\s*(\S+)", str(k.get("objective", "")))
    return m.group(1) if m else None


def cmd_asset_children(a):
    try:
        plan, rows = load_plan(a["plan"])
    except (OSError, ValueError) as e:
        return refuse(str(e))
    if str(plan.get("unit")) != str(a["unit"]):
        return refuse(f"plan unit {plan.get('unit')!r} != {a['unit']!r}")
    kids = kids_of(a["instance"])
    if not kids:
        return refuse(f"no children of {a['instance']}")
    err = check_scope_source(kids, a["unit"])
    if err:
        return refuse(err)
    dead, err = named_redo_dead(kids)
    if err:
        return refuse(err)
    live = [k for k in kids if k["instance_id"] not in dead]
    produced = [r for r in rows if not r.get("reuse")]
    expected = []  # (type, plan_row or None)
    for r in produced:
        expected.append((r.get("producer"), r["id"]))
        expected.append(("ASSET-REGISTER", r["id"]))
    expected.append(("ASSET-PACK-REVIEW", None))
    got = [(k.get("type_id"), row_of(k)) for k in live]
    for want in expected:
        n = got.count(want)
        if n != 1:
            return refuse(f"expected exactly 1 child {want}, found {n}")
    extra = [g for g in got if g not in expected]
    if extra:
        return refuse(f"extra children beyond plan-derived set: {extra}")
    for k in live:
        if k.get("lifecycle") not in DONE:
            return refuse(f"child {k['instance_id']} ({k.get('type_id')}) "
                          f"is {k.get('lifecycle')}, not DONE")
    review = [k for k in live if k.get("type_id") == "ASSET-PACK-REVIEW"][0]
    others = [str(k.get("done_at", "")) for k in live if k is not review]
    if not review.get("done_at") or (others and str(review["done_at"]) < max(others)):
        return refuse(f"ASSET-PACK-REVIEW done_at {review.get('done_at')!r} is not "
                      f"last (latest other {max(others) if others else None!r})")
    print(f"COMPOSITE ASSET-CHILDREN OK {len(live)}/{len(live)} "
          f"({len(produced)} produced rows), review last")
    return 0


def cmd_coverage(a):
    try:
        plan, rows = load_plan(a["plan"])
        registry = json.load(open(a["registry"]))
        plan_bytes = open(a["plan"], "rb").read()
    except (OSError, ValueError) as e:
        return refuse(str(e))
    if hashlib.sha256(plan_bytes).hexdigest() != a["plan-sha"]:
        return refuse("plan file sha256 != pinned plan-sha (plan moved since mint)")
    if str(plan.get("unit")) != str(a["unit"]):
        return refuse(f"plan unit {plan.get('unit')!r} != {a['unit']!r}")
    if plan.get("pdf_sha") != a["pdf-sha"]:
        return refuse(f"plan pdf_sha {plan.get('pdf_sha')!r} != final PDF sha {a['pdf-sha']!r}")
    reg = {}
    for e in registry.get("assets") or []:
        if isinstance(e, dict) and e.get("id"):
            if e["id"] in reg:
                return refuse(f"duplicate registry id {e['id']}")
            reg[e["id"]] = e
    for r in rows:
        want = r.get("reuse") or r["id"]
        e = reg.get(want)
        if e is None:
            return refuse(f"plan row {r['id']}: {want} not in registry")
        if e.get("status") != "approved":
            return refuse(f"plan row {r['id']}: registry {want} status "
                          f"{e.get('status')!r} != approved")
        if not HEX64.match(str(e.get("asset_sha256", ""))):
            return refuse(f"plan row {r['id']}: registry {want} has no asset_sha256")
        if r.get("reuse"):
            bound = (str(e.get("unit")) == str(a["unit"])
                     and e.get("pdf_sha") == a["pdf-sha"]) or \
                    a["plan-sha"] in (e.get("reuse_approved_for") or [])
            if not bound:
                return refuse(f"reuse row {r['id']}: {want} approved elsewhere "
                              f"(unit {e.get('unit')!r}, pdf_sha {e.get('pdf_sha')!r}), "
                              f"not for this unit/plan")
        else:
            if str(e.get("unit")) != str(a["unit"]) or e.get("pdf_sha") != a["pdf-sha"]:
                return refuse(f"plan row {r['id']}: registry entry bound to unit "
                              f"{e.get('unit')!r} pdf_sha {e.get('pdf_sha')!r}, "
                              f"want unit {a['unit']!r} pdf_sha {a['pdf-sha']!r}")
            if r.get("sha256") and e["asset_sha256"] != r["sha256"]:
                return refuse(f"plan row {r['id']}: asset_sha256 != plan sha256")
    print(f"COMPOSITE COVERAGE OK {len(rows)}/{len(rows)} rows, unit {a['unit']}")
    return 0


def cmd_asset_note(a):
    try:
        txt = note_text(a["note"])
        _, rows = load_plan(a["plan"])
    except (OSError, ValueError) as e:
        return refuse(str(e))
    for want in (f"unit: {a['unit']}", f"coverage: {len(rows)}/{len(rows)}",
                 f"plan_sha256: {a['plan-sha']}"):
        if want not in txt:
            return refuse(f"note missing {want!r}")
    print("COMPOSITE NOTE OK")
    return 0


def cmd_one_open(a):
    for fm in all_inst():
        if (fm.get("type_id") == a["type"] and unit_of(fm) == str(a["unit"])
                and fm.get("instance_id") != a["instance"]
                and fm.get("lifecycle") in OPEN):
            return refuse(f"another open {a['type']} for unit {a['unit']}: "
                          f"{fm['instance_id']} ({fm.get('lifecycle')})")
    print(f"COMPOSITE ONE-OPEN OK {a['type']} unit {a['unit']}")
    return 0


CMDS = {"children": cmd_children, "status": cmd_status, "pdf-final": cmd_pdf_final,
        "note": cmd_note, "asset-children": cmd_asset_children,
        "coverage": cmd_coverage, "asset-note": cmd_asset_note,
        "one-open": cmd_one_open}
REQUIRED = {"children": ("instance", "unit", "source-sha", "expect-types"),
            "status": ("instance", "unit", "status"),
            "pdf-final": ("unit", "status"),
            "note": ("note", "unit", "children", "status"),
            "asset-children": ("instance", "unit", "plan"),
            "coverage": ("plan", "registry", "unit", "pdf-sha", "plan-sha"),
            "asset-note": ("note", "unit", "plan", "plan-sha"),
            "one-open": ("type", "unit", "instance")}


def selftest():
    import io, shutil, tempfile
    global INST
    t = tempfile.mkdtemp(); INST = os.path.join(t, "inst"); os.makedirs(INST)
    ok = [0, 0]

    def inst(iid, typ, life="DONE", parent="P1", unit="7", src="tx@abc123",
              obj="", redo="", done_at="2026-12-15T10:00:00+00:00"):
        with open(os.path.join(INST, iid + ".md"), "w") as f:
            f.write(f"---\ninstance_id: {iid}\ntype_id: {typ}\nlifecycle: {life}\n"
                    f"parent_instance: {parent}\nscope: {{unit: '{unit}'}}\n"
                    f"source: ['{src}']\nobjective: '{obj}'\nredo_of: '{redo}'\n"
                    f"done_at: '{done_at}'\n---\n")

    def run(fn, a, want, label, stdin=None):
        old = sys.stdin
        if stdin is not None:
            sys.stdin = io.StringIO(stdin)
        try:
            got = fn(a)
        finally:
            sys.stdin = old
        ok[1] += 1
        if got == want:
            ok[0] += 1
        else:
            print(f"SELFTEST FAIL {label}: exit {got} want {want}")

    TYPES = "PDF-SEGMENT,PDF-FINAL100"
    base = {"instance": "P1", "unit": "7", "source-sha": "abc123",
            "expect-types": TYPES}
    inst("C1", "PDF-SEGMENT"); inst("C2", "PDF-FINAL100")
    run(cmd_children, base, 0, "good children")
    inst("C3", "PDF-FINAL100", life="CANCELLED")  # r2: extra CANCELLED passed 13/13
    run(cmd_children, base, 3, "extra cancelled, no redo")
    os.remove(os.path.join(INST, "C3.md"))
    inst("C3", "PDF-SEGMENT", life="CANCELLED"); inst("C1R", "PDF-SEGMENT", redo="C3")
    os.remove(os.path.join(INST, "C1.md"))
    run(cmd_children, base, 0, "named redo replaces cancelled")
    inst("C9", "IMG-FIND")
    run(cmd_children, base, 3, "extra type")
    os.remove(os.path.join(INST, "C9.md"))
    inst("C2", "PDF-FINAL100", unit="8")
    run(cmd_children, base, 3, "wrong-unit child")
    inst("C2", "PDF-FINAL100", src="tx@zzz")
    run(cmd_children, base, 3, "wrong source sha")
    inst("C2", "PDF-FINAL100", life="CANCELLED")
    run(cmd_children, base, 3, "final cancelled")
    inst("C2", "PDF-FINAL100")
    run(cmd_children, dict(base, stage="mint"), 0, "mint stage ok")

    sha = "a" * 64
    status = os.path.join(t, "STATUS.md")
    rows = "- C1R PDF-SEGMENT DONE\n- C3 PDF-SEGMENT CANCELLED\n- C2 PDF-FINAL100 DONE\n"
    open(status, "w").write(f"unit: 7\nfinal_pdf_sha256: {sha}\n{rows}")
    sa = {"instance": "P1", "unit": "7", "status": status}
    run(cmd_status, sa, 0, "good status")
    open(status, "w").write("")
    run(cmd_status, sa, 3, "empty status")
    open(status, "w").write(f"unit: 7\nfinal_pdf_sha256: {sha}\n- C2 PDF-FINAL100 DONE\n")
    run(cmd_status, sa, 3, "status omits children")
    open(status, "w").write(f"unit: 7\nfinal_pdf_sha256: {sha}\n" +
                            rows.replace("C2 PDF-FINAL100 DONE", "C2 PDF-FINAL100 HELD"))
    run(cmd_status, sa, 3, "stale status lifecycle")
    open(status, "w").write(f"unit: 7\nfinal_pdf_sha256: {sha}\n{rows}")

    fa = {"unit": "7", "status": status}
    run(cmd_pdf_final, fa, 0, "approved final (r2 genuine case)",
        stdin=json.dumps({"label": "approved", "score": 100, "stamped": False,
                          "fresh": None, "pdf_sha256": sha}))
    run(cmd_pdf_final, fa, 3, "stamped stale (r2 planted pass)",
        stdin=json.dumps({"label": "stamped", "score": 100, "stamped": True,
                          "fresh": "stale (other PDF)", "fresh_same_pdf": False,
                          "pdf_sha256": sha}))
    run(cmd_pdf_final, fa, 0, "stamped fresh same pdf",
        stdin=json.dumps({"label": "real-99", "score": 100, "stamped": True,
                          "fresh": "PASS", "fresh_same_pdf": True,
                          "pdf_sha256": sha}))
    run(cmd_pdf_final, fa, 3, "score for another pdf sha",
        stdin=json.dumps({"label": "approved", "score": 100, "pdf_sha256": "b" * 64}))

    note = os.path.join(t, "note.md")
    na = {"note": note, "unit": "7", "children": "2/2", "status": status}
    open(note, "w").write(f"unit: 7\nchildren: 2/2\nfinal_pdf_sha256: {sha}\n")
    run(cmd_note, na, 0, "good note")
    open(note, "w").write("x\n")
    run(cmd_note, na, 3, "one-char note")
    open(note, "w").write("  \n")
    run(cmd_note, na, 3, "whitespace note")

    inst("P1", "UNIT-PDF", life="RUNNING", parent="")
    run(cmd_one_open, {"type": "UNIT-PDF", "unit": "7", "instance": "P1"}, 0, "one open ok")
    inst("P2", "UNIT-PDF", life="CLAIMABLE", parent="")
    run(cmd_one_open, {"type": "UNIT-PDF", "unit": "7", "instance": "P1"}, 3, "second open parent")
    os.remove(os.path.join(INST, "P2.md"))

    # ASSET-PACK: plan 2 produced + 1 reuse
    plan = {"unit": "7", "pdf_sha": "pdfsha1", "registry_sha": "r",
            "assets": [{"id": "a1", "medium": "image", "role": "hero",
                        "cite": "p1.1", "producer": "IMG-FIND"},
                       {"id": "a2", "medium": "audio", "role": "music",
                        "cite": "cue:B1", "producer": "AUD-MUSIC-FIND"},
                       {"id": "a3", "medium": "image", "role": "bg",
                        "cite": "p1.2", "reuse": "old1"}]}
    plan_p = os.path.join(t, "plan.json"); json.dump(plan, open(plan_p, "w"))
    plan_sha = hashlib.sha256(open(plan_p, "rb").read()).hexdigest()
    for f in glob.glob(os.path.join(INST, "C*.md")):
        os.remove(f)
    inst("K1", "IMG-FIND", obj="plan_row: a1")
    inst("K2", "ASSET-REGISTER", obj="plan_row: a1")
    inst("K3", "AUD-MUSIC-FIND", obj="plan_row: a2")
    inst("K4", "ASSET-REGISTER", obj="plan_row: a2")
    inst("K5", "ASSET-PACK-REVIEW", done_at="2026-12-15T11:00:00+00:00")
    aa = {"instance": "P1", "unit": "7", "plan": plan_p}
    run(cmd_asset_children, aa, 0, "good asset children")
    inst("K1", "IMG-FIND", life="CANCELLED", obj="plan_row: a1")  # r2: 1/1 pass
    run(cmd_asset_children, aa, 3, "cancelled producer")
    inst("K1", "IMG-FIND", obj="plan_row: a1")
    os.remove(os.path.join(INST, "K4.md"))
    run(cmd_asset_children, aa, 3, "missing register child")
    inst("K4", "ASSET-REGISTER", obj="plan_row: a2")
    inst("K5", "ASSET-PACK-REVIEW", done_at="2026-12-15T09:00:00+00:00")
    run(cmd_asset_children, aa, 3, "review done first")
    inst("K5", "ASSET-PACK-REVIEW", done_at="2026-12-15T11:00:00+00:00")
    inst("K9", "VID-FIND", obj="plan_row: a1")
    run(cmd_asset_children, aa, 3, "extra producer")
    os.remove(os.path.join(INST, "K9.md"))

    reg = {"assets": [
        {"id": "a1", "status": "approved", "unit": "7", "pdf_sha": "pdfsha1",
         "asset_sha256": "c" * 64},
        {"id": "a2", "status": "approved", "unit": "7", "pdf_sha": "pdfsha1",
         "asset_sha256": "d" * 64},
        {"id": "old1", "status": "approved", "unit": "3", "pdf_sha": "old",
         "asset_sha256": "e" * 64, "reuse_approved_for": [plan_sha]}]}
    reg_p = os.path.join(t, "reg.json"); json.dump(reg, open(reg_p, "w"))
    ca = {"plan": plan_p, "registry": reg_p, "unit": "7",
          "pdf-sha": "pdfsha1", "plan-sha": plan_sha}
    run(cmd_coverage, ca, 0, "good coverage")
    empty_p = os.path.join(t, "empty.json")
    json.dump({"unit": "7", "pdf_sha": "pdfsha1", "assets": []}, open(empty_p, "w"))
    run(cmd_coverage, dict(ca, plan=empty_p,
        **{"plan-sha": hashlib.sha256(open(empty_p, "rb").read()).hexdigest()}),
        3, "empty plan + registry (r2 planted pass)")
    reg["assets"][2].pop("reuse_approved_for")
    json.dump(reg, open(reg_p, "w"))
    run(cmd_coverage, ca, 3, "reuse approved in another unit, stale sha (r2)")
    reg["assets"][2]["reuse_approved_for"] = [plan_sha]
    reg["assets"][0]["pdf_sha"] = "stale"
    json.dump(reg, open(reg_p, "w"))
    run(cmd_coverage, ca, 3, "produced entry stale pdf sha")
    reg["assets"][0]["pdf_sha"] = "pdfsha1"; reg["assets"][0]["status"] = "pending"
    json.dump(reg, open(reg_p, "w"))
    run(cmd_coverage, ca, 3, "produced entry not approved")
    reg["assets"][0]["status"] = "approved"
    json.dump(reg, open(reg_p, "w"))
    run(cmd_coverage, dict(ca, **{"plan-sha": "f" * 64}), 3, "plan sha moved")

    open(note, "w").write(f"unit: 7\ncoverage: 3/3\nplan_sha256: {plan_sha}\n")
    run(cmd_asset_note, {"note": note, "unit": "7", "plan": plan_p,
                         "plan-sha": plan_sha}, 0, "good asset note")
    open(note, "w").write(" \n")
    run(cmd_asset_note, {"note": note, "unit": "7", "plan": plan_p,
                         "plan-sha": plan_sha}, 3, "whitespace asset note (r2)")
    shutil.rmtree(t)
    print(f"composite_check selftest {ok[0]}/{ok[1]}")
    return 0 if ok[0] == ok[1] else 1


if __name__ == "__main__":
    argv = sys.argv[1:]
    if argv == ["--selftest"]:
        sys.exit(selftest())
    if not argv or argv[0] not in CMDS:
        print(__doc__); sys.exit(2)
    cmd, rest, a = argv[0], argv[1:], {}
    while rest:
        if not rest[0].startswith("--") or len(rest) < 2:
            print(f"usage: composite_check.py {cmd} --key value ..."); sys.exit(2)
        a[rest[0][2:]] = rest[1]; rest = rest[2:]
    missing = [k for k in REQUIRED[cmd] if k not in a]
    if missing:
        print(f"missing --{', --'.join(missing)}"); sys.exit(2)
    try:
        sys.exit(CMDS[cmd](a))
    except (OSError, ValueError, KeyError) as e:
        print(f"COMPOSITE REFUSED: unreadable input: {e}"); sys.exit(3)
