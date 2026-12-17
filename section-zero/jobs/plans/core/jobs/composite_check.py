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
  composite_check.py asset-children --instance ID --unit U --plan FILE --plan-sha S [--type-file ASSET-PACK.md]
  composite_check.py coverage --plan FILE --registry FILE --unit U
      --pdf-sha S --plan-sha S [--max-rows 12]
  composite_check.py asset-note --note FILE --unit U --plan FILE --plan-sha S
  composite_check.py one-open --type T --unit U --instance ID
  composite_check.py --selftest
Instances: $JOBS_INST_DIR or plans/job_instances (same convention as jobs.py).
Status file lines: `- <child_id> <TYPE> <LIFECYCLE>`, header `unit: U`,
`final_pdf_sha256: <64hex>`. Producer/register children name their plan row
in objective as `plan_row: <id>`. Registry: canonical {entries: [{id, status: approved, medium, role,
unit, pdf_sha, asset_path, asset_sha256}]} (+ reuse_approved_for: [plan_sha]
for reuse); coverage opens asset_path and hashes it (Noema ASSET-PACK r4:
sixty-four repeated letters passed as asset_sha256). done_at values are
compared as instants, never strings (r4: 10:30+02:00 passed as after 09:30Z).
"""
import glob, hashlib, json, os, re, sys, unicodedata
from datetime import datetime, timezone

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
    # Noema ASSET-PACK r9: duplicate YAML keys were last-wins (child
    # lifecycle RUNNING-then-DONE, second pack type_id ASSET-PACK-then-
    # OTHER both passed). Refuse any duplicated mapping key, any depth.
    def walk(node):
        if isinstance(node, yaml.MappingNode):
            seen = set()
            for k, v in node.value:
                kv = k.value if isinstance(k, yaml.ScalarNode) else None
                if kv is not None:
                    if kv in seen:
                        raise ValueError(f"{path}: duplicate front-matter key {kv!r}")
                    seen.add(kv)
                walk(v)
        elif isinstance(node, yaml.SequenceNode):
            for v in node.value:
                walk(v)
    walk(yaml.compose(m.group(1)))
    return yaml.safe_load(m.group(1)) or {}


def _strict_pairs(pairs):
    out = {}
    for k, v in pairs:
        if k in out:
            raise ValueError(f"duplicate JSON key {k!r}")
        out[k] = v
    return out


def load_json_strict(path):
    """Noema ASSET-PACK r9: duplicate JSON keys were last-wins (registry
    status draft-then-approved, plan producer AUD-VOICE-TAKE-then-
    AUD-MUSIC-FIND passed). Strict at every nesting level."""
    with open(path) as f:
        return json.load(f, object_pairs_hook=_strict_pairs)


def _norm_id(v):
    """Identity normalisation (r10): strip zero-width/format chars, casefold."""
    return "".join(c for c in str(v or "")
                   if unicodedata.category(c) != "Cf").strip().casefold()


# Instance front-matter keys (template); a spelling variant of one of
# these (Lifecycle, claimed-by, TYPE_ID) is a contradictory duplicate
# the YAML engine reads as a different key (r10).
KNOWN_INST_KEYS = {
    "type_id", "title", "group", "subgroup", "version", "status", "kind",
    "children", "owner", "default_lane", "side_chats", "filter_tags",
    "ready_when", "pick_when", "do_not_pick_when", "inputs", "output",
    "estimated_minutes", "size_bucket", "kill_at_minutes", "reviewer",
    "review_method", "film_or_system", "skills_to_load", "standards_groups",
    "instance_fill", "info_flow", "compartment", "deliverables",
    "hadi_verdict", "git_schema", "written_by", "reviewed_by",
    "instance_id", "type_version", "lifecycle", "held_on", "objective",
    "source", "scope", "target_files", "target_paths", "may_create_paths",
    "depends_on_instances", "parent_instance", "redo_of", "deadline",
    "claimed_by", "claimed_at", "claimed_head", "maker_run", "held_since",
    "held_minutes", "done_at", "own_minutes", "attempts", "lane",
    "shape_record", "resolve", "frozen", "blockers"}


def _key_norm(k):
    return re.sub(r"[^a-z0-9]", "", _norm_id(k))


def record_key_error(fm, label):
    """r10: case-variant/extra contradictory keys beside the bound ones
    (child Lifecycle: FAILED / status: FAILED beside lifecycle DONE, a
    CANCELLED pack carrying Lifecycle: RUNNING) sealed exit 0."""
    known = {_key_norm(k): k for k in KNOWN_INST_KEYS}
    for k, v in fm.items():
        if not isinstance(k, str):
            return f"{label}: non-string front-matter key {k!r}"
        if _key_norm(k) in ("status", "verdict", "winner", "result") and \
                k != "status":
            return f"{label}: contradictory extra key {k!r}: {v!r}"
        if k == "status" and _norm_id(v) in (
                "failed", "failure", "rejected", "killed", "banana"):
            return f"{label}: status {v!r} contradicts lifecycle {fm.get('lifecycle')!r}"
        want = known.get(_key_norm(k))
        if want is not None and k != want:
            return (f"{label}: key {k!r} is a spelling variant of {want!r} "
                    f"({v!r} beside {fm.get(want)!r})")
    return None


def all_inst():
    # r10: discovery was top-level *.md only; a second pack as P2.MD or
    # inst/sub/P2.md and an extra BANANA child in K9.MD / inst/sub/K9.md
    # were invisible. Walk recursively, any .md case, follow symlinks,
    # dedupe by realpath so a symlinked alias is not a second instance.
    paths, seen = [], set()
    for root, dirs, files in os.walk(INST, followlinks=True):
        dirs.sort()
        for fn in sorted(files):
            if fn.casefold().endswith((".md", ".markdown")):
                fp = os.path.join(root, fn)
                rp = os.path.realpath(fp)
                if rp not in seen:
                    seen.add(rp); paths.append(fp)
    return [read_inst(p) for p in sorted(paths)]


def kids_of(iid):
    return [fm for fm in all_inst() if fm.get("parent_instance") == iid]


def unit_of(fm):
    return str((fm.get("scope") or {}).get("unit", ""))


TERMINAL_ALL = ("DONE", "LANDED", "CONDENSED", "CANCELLED", "INVALIDATED",
                "REJECTED", "FAILED", "KILLED", "ESCALATED")


def prove_parent(insts, instance, typ, unit):
    """UNIT-PDF r8: children/status/one-open never read the named parent,
    so a missing parent and a BANANA FAILED parent sealed exit 0. The
    named instance must exist once (normalised id too), be this type and
    unit, carry no contradictory variant keys, and be non-terminal."""
    same = [fm for fm in insts
            if _norm_id(fm.get("instance_id")) == _norm_id(instance)]
    if not same:
        return f"parent instance {instance} does not exist"
    if len(same) > 1:
        return (f"instance_id {instance} found {len(same)} times "
                "(duplicate parent identity refused)")
    par = same[0]
    err = record_key_error(par, f"parent {instance}")
    if err:
        return err
    if canon_type(par.get("type_id")) != canon_type(typ):
        return (f"parent {instance} type {par.get('type_id')!r} "
                f"!= {typ!r}")
    if canon_unit(unit_of(par)) != canon_unit(unit):
        return (f"parent {instance} scope.unit {unit_of(par)!r} "
                f"!= {unit!r}")
    if par.get("lifecycle") in TERMINAL_ALL or not par.get("lifecycle"):
        return (f"parent {instance} lifecycle {par.get('lifecycle')!r} "
                "is terminal/empty, not a live parent")
    return None


def unique_kid_error(kids):
    """UNIT-PDF r8: twelve children sharing instance_id C1 collapsed in
    the status dict and sealed with a one-row status."""
    ids = [_norm_id(k.get("instance_id")) for k in kids]
    dup = sorted({i for i in ids if ids.count(i) > 1})
    if dup or "" in ids:
        return f"child instance_ids not unique/non-empty: {dup or ['<empty>']}"
    for k in kids:
        err = record_key_error(k, f"child {k.get('instance_id')}")
        if err:
            return err
    return None


def check_scope_source(kids, unit, source_sha=None, source_name=None):
    for k in kids:
        if unit_of(k) != str(unit):
            return f"child {k.get('instance_id')} scope.unit {unit_of(k)!r} != {unit!r}"
        # Noema UNIT-PDF r3 d1: substring `in` passed tx@abc1234evil and prose mentioning the sha; exact @sha token only
        # r4 d1: hyphen/dot-suffixed ref (tx@abc123-evil) and prose @token
        # ("notes @abc123 not-a-source-pin") passed. A pin is a source entry
        # ENDING in @<sha> (optional " (TYPE)" producer tag), sha followed by
        # no word/hyphen/dot char.
        # UNIT-PDF r8: banana @<sha> pinned the sha on no transcript at
        # all; when source_name is named the pin must sit on that file.
        named = (r"(?:^|[\s'\"])(?:\S*/)?" + re.escape(source_name) + r"\s*"
                 if source_name else r"")
        if source_sha and not any(re.search(named + r"@\s*" + re.escape(source_sha) +
                                  r"(?![0-9A-Za-z_.-])(\s+\([A-Z0-9-]+\))?\s*$", str(s))
                                  for s in (k.get("source") or [])):
            return (f"child {k.get('instance_id')} source does not pin "
                    f"{source_name or 'sha'} @{source_sha}")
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
    try:
        insts = all_inst()
    except ValueError as e:
        return refuse(str(e))
    err = prove_parent(insts, a["instance"], "UNIT-PDF", a["unit"])
    if err:
        return refuse(err)
    kids = [fm for fm in insts if fm.get("parent_instance") == a["instance"]]
    if not kids:
        return refuse(f"no children of {a['instance']}")
    err = unique_kid_error(kids)
    if err:
        return refuse(err)
    err = check_scope_source(kids, a["unit"], a.get("source-sha"),
                             source_name="TRANSCRIPT_LOCKED.md")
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
    # r4 d3: duplicate contradictory header lines read first-match only and
    # malformed rows were ignored. Any duplicate/malformed header or row refuses.
    for key in ("unit", "final_pdf_sha256"):
        hits = re.findall(r"^" + key + r":.*$", txt, re.M)
        if len(hits) > 1:
            raise ValueError(f"status has {len(hits)} {key}: lines, want exactly 1")
    unit = re.search(r"^unit:\s*(\S+)\s*$", txt, re.M)
    sha = re.search(r"^final_pdf_sha256:\s*([0-9a-f]{64})\s*$", txt, re.M)
    if re.search(r"^unit:", txt, re.M) and not unit:
        raise ValueError("status unit: line malformed")
    if re.search(r"^final_pdf_sha256:", txt, re.M) and not sha:
        raise ValueError("status final_pdf_sha256: line malformed (want 64 hex)")
    # UNIT-PDF r8: decorated duplicate headers (**unit:** 8, _unit_: 8,
    # ## unit: 8, blockquote sha) and result: FAILED / verdict: REJECTED /
    # score: 0 / approved_by: maker sealed beside the honest header.
    # Strict format: every non-empty line is an exact header or child row.
    rows = []
    for ln in txt.splitlines():
        if not ln.strip():
            continue
        if re.fullmatch(r"unit: \S+", ln) or \
                re.fullmatch(r"final_pdf_sha256: [0-9a-f]{64}", ln):
            continue
        m = re.fullmatch(r"- (\S+) (\S+) (\S+)", ln)
        if not m:
            raise ValueError(
                f"status line {ln.strip()[:80]!r} is not an exact header "
                "or '- <child> <TYPE> <LIFECYCLE>' row (strict status "
                "format; decorated/extra/FAILED lines refused)")
        rows.append(m.groups())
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
    try:
        insts = all_inst()
    except ValueError as e:
        return refuse(str(e))
    err = prove_parent(insts, a["instance"], "UNIT-PDF", a["unit"])
    if err:
        return refuse(err)
    kid_list = [fm for fm in insts
                if fm.get("parent_instance") == a["instance"]]
    err = unique_kid_error(kid_list)
    if err:
        return refuse(err)
    kids = {k["instance_id"]: k for k in kid_list}
    if len(rows) != len(kids):
        return refuse(f"status lists {len(rows)} rows for {len(kids)} "
                      "children (rows must equal the child set)")
    if not rows:
        return refuse("status lists no children")
    seen = set()
    dup = sorted({r[0] for r in rows if [x[0] for x in rows].count(r[0]) > 1})
    if dup:  # Noema UNIT-PDF r3 d3: C1 listed twice sealed as "3 children for two instances"
        return refuse(f"status lists children more than once: {dup}")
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
        # UNIT-PDF r8: duplicate JSON keys last-wins (label rejected-then-
        # approved, score 0-then-100) sealed; strict at every level.
        score = json.load(sys.stdin, object_pairs_hook=_strict_pairs)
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
    if not isinstance(score, dict):
        return refuse("pdfscore stdin is not a JSON object")
    # r8: score record bound to this unit (unit: 8 sealed); verdict/result
    # contradictions refuse. Score must be integral 100: pdfscore honestly
    # emits 100.0 for approved, so int-only would refuse the honest gate.
    if canon_unit(score.get("unit")) != canon_unit(a["unit"]):
        return refuse(f"pdfscore unit {score.get('unit')!r} != {a['unit']!r} "
                      "(score record is for another unit)")
    for k in ("verdict", "result"):
        if k in score and _norm_id(score[k]) not in (
                "approved", "pass", "done", "ok", "complete"):
            return refuse(f"pdfscore {k} {score[k]!r} contradicts the final gate")
    sc = score.get("score")
    if isinstance(sc, bool) or not isinstance(sc, (int, float)) or sc != 100:
        return refuse(f"score {sc!r} != 100 (label {score.get('label')!r})")
    # Decision (Noema UNIT-PDF r3 d2): label approved SUPERSEDES fresh. pdfscore labels approved only when the
    # unit's APPROVED-v*.pdf exists (Hadi's 100, written by PDF-FINAL100 under his verdict), and pdf_sha256 is
    # that file's sha, already required equal to the status final_pdf_sha256 above. Hadi's own verdict on these
    # exact bytes outranks the internal fresh checker; the fresh gate applies only to the stamped (non-approved) branch.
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


def has_line(txt, key, val):
    """whole-line match `key: val` (Noema UNIT-PDF r3 d4 / ASSET-PACK r3 d3: substring passed unit: 70)."""
    # r9: key spelling canonicalised (case, indent, space before colon);
    # Result:/unit :/Unit: beside the good lines escaped exact-lowercase.
    return re.search(r"^\s*(?i:" + re.escape(key) + r")\s*:\s*" + re.escape(str(val)) + r"\s*$", txt, re.M) is not None


def dup_keys(txt, keys):
    """r4 d4: note carrying both unit: 7 and unit: 70 passed (has_line found
    the good one). Any key: line repeated refuses, contradictory or not."""
    return [k for k in keys if len(re.findall(r"^\s*(?i:" + re.escape(k) + r")\s*:", txt, re.M)) > 1]


def cmd_note(a):
    try:
        txt = note_text(a["note"])
        _, sha, _, _ = parse_status(a["status"])
    except (OSError, ValueError) as e:
        return refuse(str(e))
    # UNIT-PDF r8: **unit:** 70, ## children: 0/12, [unit](x): 70,
    # unit=70, ~~children~~: 0/12, result: FAILED sealed beside the honest
    # lines. Strict format, exact key set, each key once (as asset-note).
    seen = {}
    for ln in txt.splitlines():
        if not ln.strip():
            continue
        m = re.fullmatch(r"([a-z][a-z0-9_]*): (\S+)", ln)
        if not m or m.group(1) not in ("unit", "children", "final_pdf_sha256"):
            return refuse(f"note line {ln.strip()[:80]!r} is not an exact "
                          "known-key line (strict note format; markdown-"
                          "variant/extra/FAILED lines refused)")
        if m.group(1) in seen:
            return refuse(f"note repeats key line {m.group(1)!r} "
                          "(contradictory duplicates refused)")
        seen[m.group(1)] = m.group(2)
    for k, v in (("unit", str(a["unit"])), ("children", a["children"]),
                 ("final_pdf_sha256", sha)):
        if seen.get(k) != v:
            return refuse(f"note {k} {seen.get(k)!r} != {v!r}")
    print("COMPOSITE NOTE OK")
    return 0


def load_plan(path):
    plan = load_json_strict(path)
    rows = plan.get("assets") if isinstance(plan, dict) else None
    if not isinstance(rows, list) or not rows:
        raise ValueError("plan assets is not a non-empty list")
    ids = [r.get("id") if isinstance(r, dict) else None for r in rows]
    dup = sorted({i for i in ids if ids.count(i) > 1}, key=str)
    if dup:  # Noema ASSET-PACK r3 d2: one registry entry satisfied two rows with the same id
        raise ValueError(f"plan row ids not unique: {dup}")
    if None in ids or "" in ids:
        raise ValueError("plan row without id")
    for r in rows:  # producer XOR reuse (Noema ASSET-PACK r4: both set passed, no producer child)
        if bool(r.get("producer")) == bool(r.get("reuse")):
            raise ValueError(f"plan row {r['id']}: producer XOR reuse, got "
                             f"producer={r.get('producer')!r} reuse={r.get('reuse')!r}")
        # Noema ASSET-PACK r6: rows with no medium/role/cite passed coverage.
        for f in ("medium", "role", "cite"):
            if not str(r.get(f) or "").strip():
                raise ValueError(f"plan row {r['id']}: missing {f}")
        if r["medium"] not in MEDIA_EXT:
            raise ValueError(f"plan row {r['id']}: medium {r['medium']!r} not in {sorted(MEDIA_EXT)}")
        # Noema ASSET-PACK r7: an audio row produced by IMG-FIND with a
        # banana cite closed exit 0 in children and coverage; load_plan
        # checked non-empty only. Mirror plan_check.py PRODUCERS/CITE
        # exactly (per-medium whitelist, canonical cite, cue audio-only).
        if r.get("producer") and r["producer"] not in PRODUCERS[r["medium"]]:
            extra = (" (voice/onsets rows belong to UNIT-AUDIO-PASS, never "
                     "an ASSET-PACK child)" if r["producer"] in
                     ("AUD-VOICE-TAKE", "AUD-WORD-ONSETS") else "")
            raise ValueError(f"plan row {r['id']}: producer {r['producer']!r} is not a "
                             f"whitelisted {r['medium']} producing type {sorted(PRODUCERS[r['medium']])}{extra}")
        if not CITE.match(str(r["cite"])):
            raise ValueError(f"plan row {r['id']}: cite {r['cite']!r} is not "
                             "p<page>.<panel> (canonical) or cue:<beat>")
        if str(r["cite"]).startswith("cue:") and r["medium"] != "audio":
            raise ValueError(f"plan row {r['id']}: cue cite on a {r['medium']} row (cue is audio-only)")
        dep = r.get("depends")
        if dep is not None:
            if r.get("reuse"):
                raise ValueError(f"plan row {r['id']}: depends only for modifier producers, never on a reuse row")
            if not isinstance(dep, str) or dep == r["id"] or dep not in ids:
                raise ValueError(f"plan row {r['id']}: depends {dep!r} does not name another plan row")
    graph = {r["id"]: r["depends"] for r in rows if r.get("depends")}
    for start in graph:  # depends cycle can never be ordered (r7)
        path, cur = [], start
        while cur in graph:
            if cur in path:
                raise ValueError(f"plan depends cycle: {' -> '.join(path + [cur])}")
            path.append(cur); cur = graph[cur]
    return plan, rows


# Per-medium producer whitelist + cite shape (Noema ASSET-PACK r7/r8).
# AUD-VOICE-TAKE and AUD-WORD-ONSETS are NOT pack producers: they require
# a UNIT-AUDIO-PASS parent and are not ASSET-PACK children, so a voice or
# onsets row refuses in load_plan — coverage and asset-children alike,
# never coverage exit 0 on a pack that can never close (r8). plan_check.py
# still whitelists them at plan time; the pack ready/close gate refuses.
PRODUCERS = {
    "audio": {"AUD-MUSIC-FIND", "AUD-SFX-FIND", "AUD-EDIT"},
    "image": {"IMG-GENERATE", "IMG-EDIT", "IMG-FIND", "BL-STILL"},
    "video": {"VID-BLENDER-RENDER", "VID-FIND", "VID-EDIT"},
    "blender": {"BL-MODEL", "BL-MATERIAL", "BL-LIGHT-CAMERA",
                "BL-ANIMATE", "BL-STILL"},
    "motion": {"MG-ELEMENT", "MG-LABEL", "MG-RIG", "MG-EFFECT"},
    "data": {"DATA-FIND"}}
CITE = re.compile(r"^(p[1-9]\d*\.[1-9]\d*|cue:[A-Za-z0-9_.-]+)$")


# medium -> asset_path extensions coverage accepts (Noema ASSET-PACK r6:
# the same one-byte file covered an image row and an audio row; medium and
# size were never read). Media set mirrors plan_check.py MEDIA.
MEDIA_EXT = {"audio": {".mp3", ".wav", ".m4a", ".ogg", ".flac", ".aac", ".opus"},
             "image": {".png", ".jpg", ".jpeg", ".webp", ".gif", ".svg", ".avif"},
             "video": {".mp4", ".webm", ".mov", ".mkv"},
             "blender": {".blend", ".glb", ".gltf", ".obj", ".fbx", ".png"},
             "motion": {".json", ".html", ".svg", ".mp4", ".webm"},
             "data": {".json", ".csv", ".txt", ".md"}}


def parse_instant(v):
    """done_at as an instant; naive or unparseable refuses (returns None)."""
    if isinstance(v, datetime):
        dt = v
    elif isinstance(v, str) and v.strip():
        try:
            dt = datetime.fromisoformat(v.strip().replace("Z", "+00:00"))
        except ValueError:
            return None
    else:
        return None
    return dt if dt.tzinfo is not None else None


def producers_of(type_file):
    """ASSET-PACK children list minus register/review = the allowed producer types (Noema ASSET-PACK r3 d1)."""
    t = open(type_file).read()
    m = re.search(r"^children:\s*(\[.*\])\s*$", t, re.M)
    if not m:
        raise ValueError(f"{type_file}: no children list")
    return [c for c in json.loads(m.group(1)) if c not in ("ASSET-REGISTER", "ASSET-PACK-REVIEW")]


def row_of(k):
    # r9: "plan_row: a1 plan_row: a2" passed on the first match; exactly
    # one token or the child binds no row (expected-set mismatch refuses).
    obj = str(k.get("objective", ""))
    toks = list(re.finditer(r"plan_row:\s*(\S+)", obj))
    if len(toks) != 1:
        return None
    # r10: objective "not plan_row: a1" bound row a1; a negated token is
    # not a positive claim on the row.
    if re.search(r"\b(not|no|never|without|isn't|isnt|don't|dont|non)\b[^.;]*$",
                 obj[:toks[0].start()], re.I):
        return None
    return toks[0].group(1)


def cmd_asset_children(a):
    try:
        plan, rows = load_plan(a["plan"])
    except (OSError, ValueError) as e:
        return refuse(str(e))
    if str(plan.get("unit")) != str(a["unit"]):
        return refuse(f"plan unit {plan.get('unit')!r} != {a['unit']!r}")
    if a.get("plan-sha") and hashlib.sha256(open(a["plan"], "rb").read()).hexdigest() != a["plan-sha"]:
        return refuse("plan file sha256 != pinned plan-sha (plan moved since mint)")
    try:
        kids = kids_of(a["instance"])
    except ValueError as e:
        return refuse(str(e))
    if not kids:
        return refuse(f"no children of {a['instance']}")
    for k in kids:  # r10 contradictory extra keys on child records
        err = record_key_error(k, f"child {k.get('instance_id')}")
        if err:
            return refuse(err)
    # Noema r4: a producer child sourced from a stale plan (oldsha999) passed;
    # every child source must pin this plan sha.
    err = check_scope_source(kids, a["unit"], a.get("plan-sha"))
    if err:
        return refuse(err)
    # Noema r6: a child source "banana @<plan_sha>" passed — the pin must
    # name the asset plan path (full given path or a path suffix of it).
    plan_path = a["plan"].replace(os.sep, "/")
    for k in kids:
        named = False
        for s in (k.get("source") or []):
            m = re.match(r"^\s*(\S+)\s*@\s*" + re.escape(a.get("plan-sha") or "") +
                         r"(?![0-9A-Za-z_.-])(\s+\([A-Z0-9-]+\))?\s*$", str(s))
            if m and (plan_path == m.group(1) or plan_path.endswith("/" + m.group(1))):
                named = True
        if not named:
            return refuse(f"child {k.get('instance_id')} source does not name the "
                          f"asset plan path {a['plan']!r} at the plan sha")
    dead, err = named_redo_dead(kids)
    if err:
        return refuse(err)
    live = [k for k in kids if k["instance_id"] not in dead]
    produced = [r for r in rows if not r.get("reuse")]
    try:
        allowed = producers_of(a.get("type-file", "plans/job_types/asset/ASSET-PACK.md"))
    except (OSError, ValueError) as e:
        return refuse(f"cannot read the ASSET-PACK children list: {e}")
    bad = [(r["id"], r.get("producer")) for r in produced if r.get("producer") not in allowed]
    if bad:
        return refuse(f"plan rows name producers outside the ASSET-PACK children list: {bad}")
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
    # strictly after every other child, as INSTANTS (r3: a tie passed as last;
    # r4: string compare let 10:30+02:00 = 08:30Z pass as after 09:30Z)
    r_at = parse_instant(review.get("done_at"))
    if r_at is None:
        return refuse(f"ASSET-PACK-REVIEW done_at {review.get('done_at')!r} is not an "
                      "ISO instant with a timezone offset")
    for k in live:
        if k is review:
            continue
        k_at = parse_instant(k.get("done_at"))
        if k_at is None:
            return refuse(f"child {k['instance_id']} done_at {k.get('done_at')!r} is not an "
                          "ISO instant with a timezone offset")
        if r_at <= k_at:
            return refuse(f"ASSET-PACK-REVIEW done_at {review.get('done_at')!r} is not strictly "
                          f"last (child {k['instance_id']} done_at {k.get('done_at')!r})")
    # Noema r6 sequence/provenance plants, all previously exit 0:
    at = {k["instance_id"]: parse_instant(k.get("done_at")) for k in live}
    now = datetime.now(timezone.utc)
    for k in live:  # done_at in year 2999 passed
        if at[k["instance_id"]] > now:
            return refuse(f"child {k['instance_id']} done_at {k.get('done_at')!r} is in the future")
    by_row = {}
    for k in live:
        by_row.setdefault(row_of(k), []).append(k)
    for r in produced:  # register DONE two hours before its producer passed
        prod = [k for k in by_row.get(r["id"], []) if k.get("type_id") == r.get("producer")][0]
        reg = [k for k in by_row.get(r["id"], []) if k.get("type_id") == "ASSET-REGISTER"][0]
        if at[reg["instance_id"]] <= at[prod["instance_id"]]:
            return refuse(f"ASSET-REGISTER {reg['instance_id']} done_at {reg.get('done_at')!r} "
                          f"is not after its producer {prod['instance_id']} {prod.get('done_at')!r} (plan_row {r['id']})")
    chain = ["BL-MODEL", "BL-MATERIAL", "BL-LIGHT-CAMERA", "BL-ANIMATE", "BL-STILL"]
    # r9: consecutive pairs in a stage-sorted list skipped same-stage
    # pairs, so a late BL-MODEL done after BL-MATERIAL passed whenever
    # its filename sorted first. Compare every earlier/later stage pair.
    bl = [k for k in live if k.get("type_id") in chain]
    for x in bl:
        for y in bl:
            if chain.index(x["type_id"]) < chain.index(y["type_id"]) and \
                    at[y["instance_id"]] <= at[x["instance_id"]]:
                return refuse(f"Blender chain order: {y['type_id']} {y['instance_id']} done_at "
                              f"{y.get('done_at')!r} is not after {x['type_id']} {x['instance_id']} {x.get('done_at')!r}")
    # Noema ASSET-PACK r7: empty producer maker_run/claimed_by made the
    # non-maker comparison vacuous, review sharing a REGISTER child's
    # maker passed, and done_at before claimed_at passed. Every child
    # carries non-empty provenance, claimed_at parses as an instant not
    # after done_at, and the review differs from register children too.
    for k in live:
        for f in ("maker_run", "claimed_by"):
            if not str(k.get(f) or "").strip():
                return refuse(f"child {k['instance_id']} ({k.get('type_id')}) has no {f} "
                              "(provenance unproved)")
        c_at = parse_instant(k.get("claimed_at"))
        if c_at is None:
            return refuse(f"child {k['instance_id']} claimed_at {k.get('claimed_at')!r} "
                          "is not an ISO instant with a timezone offset")
        if c_at > at[k["instance_id"]]:
            return refuse(f"child {k['instance_id']} claimed_at {k.get('claimed_at')!r} "
                          f"is after its done_at {k.get('done_at')!r}")
    # Noema ASSET-PACK r7: a modifier producer (IMG-EDIT) DONE before the
    # producer of the plan row named in depends passed; the depends field
    # was never read. Order it after that row's producer (a reuse base is
    # already approved, so it imposes no producer order).
    row_by_id = {r["id"]: r for r in rows}
    prod_of = {}
    for r in produced:
        prod_of[r["id"]] = [k for k in by_row.get(r["id"], [])
                            if k.get("type_id") == r.get("producer")][0]
    for r in produced:
        dep = r.get("depends")
        if dep and dep in prod_of:
            mod, base = prod_of[r["id"]], prod_of[dep]
            if at[mod["instance_id"]] <= at[base["instance_id"]]:
                return refuse(f"modifier {mod['type_id']} {mod['instance_id']} done_at "
                              f"{mod.get('done_at')!r} is not after producer "
                              f"{base['instance_id']} {base.get('done_at')!r} of depends "
                              f"row {dep} (plan_row {r['id']})")
    for f in ("maker_run", "claimed_by"):  # review sharing a producer's maker passed
        rv = _norm_id(review.get(f))  # r9 casefold; r10 zero-width strip
        for k in live:
            if k is review:
                continue
            if _norm_id(k.get(f)) == rv:
                return refuse(f"ASSET-PACK-REVIEW {f} {rv!r} equals child "
                              f"{k['instance_id']} ({k.get('type_id')}) {f} "
                              "(reviewer must be non-maker)")
    # Noema ASSET-PACK r8: review sharing the parent pack's own
    # maker_run/claimed_by passed (parent not in the compared child set);
    # the lead who minted the pack then approves its registry. The parent
    # instance must exist and differ on both fields.
    try:
        parents = [fm for fm in all_inst()
                   if fm.get("instance_id") == a["instance"]]
    except ValueError as e:
        return refuse(str(e))
    if len(parents) != 1:
        return refuse(f"parent pack instance {a['instance']} found "
                      f"{len(parents)} times, want exactly 1 "
                      "(review non-maker vs parent unproved)")
    # Noema ASSET-PACK r9: the parent record itself was unbound — type_id
    # BANANA, scope.unit 8, lifecycle FAILED closed a unit-7 pack, so the
    # non-maker-vs-parent proof could rest on an unrelated record. Bind
    # canonical type, canonical unit, and a non-terminal lifecycle.
    par = parents[0]
    err = record_key_error(par, f"parent pack {a['instance']}")
    if err:
        return refuse(err)
    if canon_type(par.get("type_id")) != canon_type("ASSET-PACK"):
        return refuse(f"parent instance {a['instance']} type_id "
                      f"{par.get('type_id')!r} is not ASSET-PACK")
    if canon_unit(unit_of(par)) != canon_unit(a["unit"]):
        return refuse(f"parent pack {a['instance']} scope.unit "
                      f"{unit_of(par)!r} != unit {a['unit']!r}")
    # r10: parent lifecycle BANANA / lowercase running closed; only a
    # known non-terminal lifecycle can close.
    if par.get("lifecycle") not in OPEN:
        return refuse(f"parent pack {a['instance']} lifecycle "
                      f"{par.get('lifecycle')!r} is not a known non-terminal "
                      f"lifecycle {OPEN}, it cannot close")
    for f in ("maker_run", "claimed_by"):
        pv = str(parents[0].get(f) or "").strip()
        if not pv:
            return refuse(f"parent pack {a['instance']} has no {f} "
                          "(provenance unproved)")
        if _norm_id(pv) == _norm_id(review.get(f)):  # r9 casefold, r10 Cf
            return refuse(f"ASSET-PACK-REVIEW {f} {pv!r} equals parent pack "
                          f"{a['instance']} {f} (reviewer must be non-maker "
                          "vs the parent too)")
    print(f"COMPOSITE ASSET-CHILDREN OK {len(live)}/{len(live)} "
          f"({len(produced)} produced rows), review last")
    return 0


def cmd_coverage(a):
    try:
        plan, rows = load_plan(a["plan"])
        registry = load_json_strict(a["registry"])
        plan_bytes = open(a["plan"], "rb").read()
    except (OSError, ValueError) as e:
        return refuse(str(e))
    if hashlib.sha256(plan_bytes).hexdigest() != a["plan-sha"]:
        return refuse("plan file sha256 != pinned plan-sha (plan moved since mint)")
    if str(plan.get("unit")) != str(a["unit"]):
        return refuse(f"plan unit {plan.get('unit')!r} != {a['unit']!r}")
    cap = int(a.get("max-rows", 12))
    if len(rows) > cap:  # Noema ASSET-PACK r3 d2: 13-row plan passed; ready_when caps a pack at 12 rows
        return refuse(f"plan has {len(rows)} rows > {cap} (split into two packs)")
    if plan.get("pdf_sha") != a["pdf-sha"]:
        return refuse(f"plan pdf_sha {plan.get('pdf_sha')!r} != final PDF sha {a['pdf-sha']!r}")
    # Noema ASSET-PACK r8: canonical registry key is entries (the shape
    # ASSET-REGISTER writes and ASSET-PACK-REVIEW flips to approved);
    # coverage read assets, so an entries registry refused every row.
    if not isinstance(registry, dict) or not isinstance(registry.get("entries"), list) \
            or "assets" in registry:
        return refuse("registry is not the canonical entries shape "
                      "{entries: [...]} written by ASSET-REGISTER/"
                      "ASSET-PACK-REVIEW")
    # r10: exact registry record — banana top-level key, entry extra
    # approved: false / status2: draft, case-variant duplicate id A1
    # draft entry all sealed. Known key sets only, every entry checked.
    if set(registry) != {"entries"}:
        return refuse(f"registry top-level keys {sorted(registry)} != "
                      "['entries'] (unknown/extra keys refused)")
    ENTRY_KEYS = {"id", "plan_row", "status", "medium", "role", "unit",
                  "pdf_sha", "plan_sha", "asset_path", "asset_sha256",
                  "producer_instance", "register_instance", "provenance",
                  "measured", "reason", "reuse_approved_for"}
    reg = {}
    for e in registry.get("entries") or []:
        if not isinstance(e, dict) or not isinstance(e.get("id"), str) \
                or not e["id"].strip():
            return refuse(f"registry entry without a string id: {e!r}")
        extra = set(e) - ENTRY_KEYS
        if extra:
            return refuse(f"registry entry {e['id']} has unknown keys "
                          f"{sorted(extra)} (exact entry key set refused)")
        if _norm_id(e["id"]) in reg:
            return refuse(f"duplicate registry id {e['id']} "
                          "(case/format-insensitive)")
        reg[_norm_id(e["id"])] = e
    seen_path, seen_sha = {}, {}  # Noema r6: one file covered two produced rows
    for r in rows:
        want = r.get("reuse") or r["id"]
        e = reg.get(_norm_id(want))
        if e is not None and e["id"] != want:
            return refuse(f"plan row {r['id']}: registry id {e['id']!r} "
                          f"is only a case/format variant of {want!r}")
        if e is None:
            return refuse(f"plan row {r['id']}: {want} not in registry")
        if e.get("status") != "approved":
            return refuse(f"plan row {r['id']}: registry {want} status "
                          f"{e.get('status')!r} != approved")
        # Noema ASSET-PACK r8: registry medium/role were unbound to the
        # plan row (medium audio role banana approved the image hero row).
        if e.get("medium") != r["medium"] or \
                " ".join(str(e.get("role") or "").strip().casefold().split()) != \
                " ".join(str(r["role"]).strip().casefold().split()):
            return refuse(f"plan row {r['id']}: registry {want} medium/role "
                          f"{e.get('medium')!r}/{e.get('role')!r} != plan row "
                          f"{r['medium']!r}/{r['role']!r}")
        if not HEX64.match(str(e.get("asset_sha256", ""))):
            return refuse(f"plan row {r['id']}: registry {want} has no asset_sha256")
        # Noema r4: asset_sha256 of 64 repeated letters passed, no file opened.
        apath = e.get("asset_path")  # r10: path fallback sealed
        if not apath:
            return refuse(f"plan row {r['id']}: registry {want} has no asset_path to open")
        cand = [apath, os.path.join(os.path.dirname(os.path.abspath(a["registry"])), apath)]
        real = next((c for c in cand if os.path.isfile(c)), None)
        if real is None:
            return refuse(f"plan row {r['id']}: registered asset {apath!r} does not exist")
        real = os.path.realpath(real)
        # Noema ASSET-PACK r9: a data row whose registered asset was the
        # plan file itself (sha = plan_sha) covered with no produced
        # asset behind it; the registry file itself likewise refuses.
        # r10: a hardlink to the plan file has a different realpath but
        # the same inode; samefile catches it.
        if real in (os.path.realpath(a["plan"]), os.path.realpath(a["registry"])) or \
                os.path.samefile(real, a["plan"]) or \
                os.path.samefile(real, a["registry"]):
            return refuse(f"plan row {r['id']}: asset_path {apath!r} resolves "
                          "to the plan or registry file itself, not a "
                          "produced asset")
        # Noema r6: asset_path absolute outside the repo tree (in /tmp) passed.
        # Tree = cwd (checker runs from plans/ or repo root) or the registry's
        # own directory tree; anything else is outside.
        def tree_root(d):
            d = os.path.realpath(d)
            cur = d
            while True:
                if os.path.exists(os.path.join(cur, ".git")):
                    return cur
                parent = os.path.dirname(cur)
                if parent == cur:
                    return d
                cur = parent
        roots = [tree_root(os.getcwd()),
                 tree_root(os.path.dirname(os.path.abspath(a["registry"])))]
        if not any(real == root or real.startswith(root + os.sep) for root in roots):
            return refuse(f"plan row {r['id']}: asset_path {apath!r} is outside the repo tree")
        if os.path.getsize(real) == 0:  # r6: zero-byte asset passed
            return refuse(f"plan row {r['id']}: registered asset {apath!r} is zero-byte")
        ext = os.path.splitext(real)[1].lower()
        if ext not in MEDIA_EXT[r["medium"]]:  # r6: image file covered an audio row
            return refuse(f"plan row {r['id']}: asset {apath!r} extension {ext!r} "
                          f"does not match medium {r['medium']!r}")
        # Noema ASSET-PACK r8: a reuse row sharing a produced row's
        # asset_path/sha passed (uniqueness was produced-only). One file,
        # one row, reuse included.
        if real in seen_path:
            return refuse(f"plan rows {seen_path[real]} and {r['id']} share the same "
                          f"asset_path {apath!r}")
        if e["asset_sha256"] in seen_sha:
            return refuse(f"plan rows {seen_sha[e['asset_sha256']]} and {r['id']} share "
                          "the same asset_sha256")
        seen_path[real] = r["id"]; seen_sha[e["asset_sha256"]] = r["id"]
        digest = hashlib.sha256(open(real, "rb").read()).hexdigest()
        if digest != e["asset_sha256"]:
            return refuse(f"plan row {r['id']}: asset file sha256 {digest[:12]} != registry "
                          f"asset_sha256 {e['asset_sha256'][:12]}")
        if r.get("reuse"):
            raf = e.get("reuse_approved_for")
            # Noema r6: a NOT-approved string containing the plan sha passed
            # by substring; it must be a list containing plan_sha exactly.
            if raf is not None and not isinstance(raf, list):
                return refuse(f"reuse row {r['id']}: reuse_approved_for is not a list")
            # r10: reuse_approved_for naming another plan sealed when
            # unit/pdf happened to match; a present list that does not
            # name this plan is an approval for elsewhere, full stop.
            if raf is not None and a["plan-sha"] not in raf:
                return refuse(f"reuse row {r['id']}: reuse_approved_for "
                              f"{raf!r} does not name this plan "
                              f"{a['plan-sha'][:12]} (approved for another plan)")
            bound = (str(e.get("unit")) == str(a["unit"])
                     and e.get("pdf_sha") == a["pdf-sha"]) or \
                    a["plan-sha"] in (raf or [])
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
        plan_bytes = open(a["plan"], "rb").read()
    except (OSError, ValueError) as e:
        return refuse(str(e))
    if hashlib.sha256(plan_bytes).hexdigest() != a["plan-sha"]:
        return refuse("plan file sha256 != pinned plan-sha (plan moved since mint)")
    # r10 strict known-key note: heading/table/checkbox/bold/blockquote/
    # equals/quoted/hyphenated duplicates, status: FAILED, extra banana
    # keys and FAILED prose all sealed beside the good lines, and a
    # multi-token or negated result passed the single-token gate. Every
    # non-empty line must be exactly `key: value` with a known key.
    allowed = {"instance", "unit", "coverage", "plan_sha256", "result"}
    seen = {}
    for ln in txt.splitlines():
        if not ln.strip():
            continue
        m = re.fullmatch(r"([a-z][a-z0-9_]*): (\S+)", ln)
        if not m or m.group(1) not in allowed:
            return refuse(f"note line {ln.strip()[:80]!r} is not an exact "
                          f"known-key line {sorted(allowed)} (strict note "
                          "format; markdown-variant/extra/FAILED lines refused)")
        if m.group(1) in seen:
            return refuse(f"note repeats key line {m.group(1)!r} "
                          "(contradictory duplicates refused)")
        seen[m.group(1)] = m.group(2)
    for k, v in (("unit", str(a["unit"])),
                 ("coverage", f"{len(rows)}/{len(rows)}"),
                 ("plan_sha256", a["plan-sha"])):
        if seen.get(k) != v:
            return refuse(f"note {k} {seen.get(k)!r} != {v!r}")
    if a.get("instance"):
        if seen.get("instance") != a["instance"]:
            return refuse(f"note instance {seen.get('instance')!r} != "
                          f"{a['instance']!r} (a note naming another pack "
                          "is refused)")
    if "result" in seen and seen["result"] not in (
            "DONE", "SUBMITTED", "COMPLETE", "OK", "PASS"):
        return refuse(f"note result {seen['result']!r} is not a positive "
                      "single-token result for a completed pack")
    print("COMPOSITE NOTE OK")
    return 0


TERMINAL_OK = ("CANCELLED", "INVALIDATED", "REJECTED")  # redo predecessors


def canon_unit(v):
    """Canonical unit spelling: '7', '07', '7 ', 'unit-07', 7 and '7.0'
    are one unit (Noema ASSET-PACK r7: a second RUNNING pack with unit
    empty, 07 or '7 ' escaped one-open). Empty -> '' (unbound)."""
    # UNIT-PDF r8: fullwidth unit and zero-width-suffixed unit escaped
    # one-open; NFKC folds fullwidth, Cf strip removes zero-width.
    s = unicodedata.normalize("NFKC", str(v if v is not None else ""))
    s = "".join(c for c in s
                if unicodedata.category(c) != "Cf").strip().casefold()
    m = re.fullmatch(r"(?:unit[-_ \u2010-\u2015]?)?0*(\d+)(?:\.0+)?", s)
    return m.group(1) if m else s


def canon_type(v):
    """Canonical type spelling: 'asset-pack', 'Asset_Pack', ' ASSET-PACK '
    are one type (Noema ASSET-PACK r8: lowercase type_id escaped one-open
    beside the real pack, as scope.unit spellings did at r7)."""
    # r10: ASSET.PACK / ASSET--PACK / ASSETPACK escaped; every
    # separator spelling is one type.
    return re.sub(r"[^a-z0-9]", "", _norm_id(v))


def _side_of(fm):
    s = str(fm.get("side") or "").strip().casefold()
    return s if s in ("ravi", "noema") else ""


def cmd_one_open(a):
    want = canon_unit(a["unit"])
    try:
        insts = all_inst()
    except ValueError as e:
        return refuse(str(e))
    # UNIT-PDF v11 (side-named targets): one-open counts per side for
    # UNIT-PDF test copies — the ravi and noema copies of one round are
    # two parents by design, each sealing into its own instance folder.
    # A copy with no side (production/pool) counts against every side,
    # and every other composite type keeps the per-unit rule.
    named = [fm for fm in insts if fm.get("instance_id") == a["instance"]]
    my_side = _side_of(named[0]) if named else ""
    per_side = canon_type(a["type"]) == canon_type("UNIT-PDF") and bool(my_side)

    def other_side(fm):
        return per_side and _side_of(fm) not in ("", my_side)
    # r10: a second pack reusing instance_id P1 was excluded by the
    # != instance filter; duplicate identity refuses outright.
    # UNIT-PDF r8: the named instance itself was never read (missing /
    # BANANA FAILED parent passed); prove it exists, typed, bound, live.
    err = prove_parent(insts, a["instance"], a["type"], a["unit"])
    if err:
        return refuse(err)
    for fm in insts:
        if canon_type(fm.get("type_id")) == canon_type(a["type"]) and \
                fm.get("instance_id") != a["instance"]:
            # r10: CANCELLED pack carrying Lifecycle: RUNNING beside it
            err = record_key_error(fm, f"instance {fm.get('instance_id')}")
            if err and canon_unit(unit_of(fm)) in (want, "") \
                    and not (other_side(fm) and canon_unit(unit_of(fm)) == want):
                return refuse(err)
        if (canon_type(fm.get("type_id")) == canon_type(a["type"])
                and fm.get("instance_id") != a["instance"]
                and fm.get("lifecycle") not in TERMINAL_OK):
            # empty lifecycle = half-minted, counts as open (Noema ASSET-PACK r3 step 1)
            # r4 d5: a second parent already DONE also refuses — two parents
            # that both closed for one unit must not pass the close re-proof.
            # r6: ESCALATED/KILLED/FAILED and unknown or lowercase lifecycle
            # values passed as closed; only the named terminal set is closed.
            # r7: compare canonical unit spellings; an empty-unit instance
            # is half-minted and unbound, so it could be this unit and
            # refuses for every unit until bound or terminally closed.
            got = canon_unit(unit_of(fm))
            if (got == want and not other_side(fm)) or not got:
                return refuse(f"another open-or-done {a['type']} for unit {a['unit']}: "
                              f"{fm['instance_id']} ({fm.get('lifecycle')}, "
                              f"scope.unit {unit_of(fm)!r})")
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
            "asset-children": ("instance", "unit", "plan", "plan-sha"),
            "coverage": ("plan", "registry", "unit", "pdf-sha", "plan-sha"),
            "asset-note": ("note", "unit", "plan", "plan-sha"),
            "one-open": ("type", "unit", "instance")}


def selftest():
    import io, shutil, tempfile
    global INST
    t = tempfile.mkdtemp(); INST = os.path.join(t, "inst"); os.makedirs(INST)
    ok = [0, 0]

    def inst(iid, typ, life="DONE", parent="P1", unit="7",
             src="plans/context/units/unit-07/TRANSCRIPT_LOCKED.md @abc123",
              obj="", redo="", done_at=None, maker=None, claimed=None,
              claimed_at="2026-12-15T09:00:00+00:00", side=""):
        if done_at is None:  # register after producer, review last (r6 sequence)
            done_at = {"ASSET-REGISTER": "2026-12-15T10:30:00+00:00",
                       "ASSET-PACK-REVIEW": "2026-12-15T11:00:00+00:00"}.get(
                           typ, "2026-12-15T10:00:00+00:00")
        with open(os.path.join(INST, iid + ".md"), "w") as f:
            f.write(f"---\ninstance_id: {iid}\ntype_id: {typ}\nlifecycle: {life}\n"
                    f"parent_instance: {parent}\nscope: {{unit: '{unit}'}}\n"
                    f"source: ['{src}']\nobjective: '{obj}'\nredo_of: '{redo}'\n"
                    f"claimed_by: '{claimed if claimed is not None else 'worker-' + iid}'\n"
                    f"claimed_at: '{claimed_at}'\n"
                    f"maker_run: '{maker if maker is not None else 'run-' + iid}'\n"
                    f"done_at: '{done_at}'\n"
                    + (f"side: {side}\n" if side else "") + "---\n")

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

    inst("P1", "UNIT-PDF", life="RUNNING", parent="")  # r8: parent proved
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
        stdin=json.dumps({"unit": 7, "label": "approved", "score": 100, "stamped": False,
                          "fresh": None, "pdf_sha256": sha}))
    run(cmd_pdf_final, fa, 3, "stamped stale (r2 planted pass)",
        stdin=json.dumps({"unit": 7, "label": "stamped", "score": 100, "stamped": True,
                          "fresh": "stale (other PDF)", "fresh_same_pdf": False,
                          "pdf_sha256": sha}))
    run(cmd_pdf_final, fa, 0, "stamped fresh same pdf",
        stdin=json.dumps({"unit": 7, "label": "real-99", "score": 100, "stamped": True,
                          "fresh": "PASS", "fresh_same_pdf": True,
                          "pdf_sha256": sha}))
    run(cmd_pdf_final, fa, 3, "score for another pdf sha",
        stdin=json.dumps({"unit": 7, "label": "approved", "score": 100, "pdf_sha256": "b" * 64}))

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
    # v11 per-side one-open plants: other-side test copy is clean,
    # same-side second and side-less (pool) copies still refuse, and a
    # non-UNIT-PDF composite keeps the per-unit rule.
    inst("P1", "UNIT-PDF", life="RUNNING", parent="", side="ravi")
    inst("P2", "UNIT-PDF", life="CLAIMABLE", parent="", side="noema")
    run(cmd_one_open, {"type": "UNIT-PDF", "unit": "7", "instance": "P1"}, 0,
        "v11 other-side UNIT-PDF copy clean")
    run(cmd_one_open, {"type": "UNIT-PDF", "unit": "7", "instance": "P2"}, 0,
        "v11 other-side UNIT-PDF copy clean (mirror)")
    inst("P3", "UNIT-PDF", life="CLAIMABLE", parent="", side="ravi")
    run(cmd_one_open, {"type": "UNIT-PDF", "unit": "7", "instance": "P1"}, 3,
        "v11 same-side second UNIT-PDF refused")
    os.remove(os.path.join(INST, "P3.md"))
    inst("P3", "UNIT-PDF", life="CLAIMABLE", parent="")
    run(cmd_one_open, {"type": "UNIT-PDF", "unit": "7", "instance": "P1"}, 3,
        "v11 side-less pool UNIT-PDF counts against a side")
    os.remove(os.path.join(INST, "P3.md"))
    os.remove(os.path.join(INST, "P2.md"))
    inst("P1", "UNIT-PDF", life="RUNNING", parent="")

    inst("P1", "ASSET-PACK", life="RUNNING", parent="")  # r9: parent binds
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
    tf = os.path.join(t, "ASSET-PACK.md")
    open(tf, "w").write('---\nkind: composite\nchildren: ["ASSET-REGISTER", "ASSET-PACK-REVIEW", "IMG-FIND", "AUD-MUSIC-FIND", "VID-FIND"]\n---\n')
    for iid, typ, obj in (("K1", "IMG-FIND", "plan_row: a1"), ("K2", "ASSET-REGISTER", "plan_row: a1"),
                          ("K3", "AUD-MUSIC-FIND", "plan_row: a2"), ("K4", "ASSET-REGISTER", "plan_row: a2")):
        inst(iid, typ, obj=obj, src=f"plan.json @{plan_sha}")
    inst("K5", "ASSET-PACK-REVIEW", done_at="2026-12-15T11:00:00+00:00", src=f"plan.json @{plan_sha}")
    aa = {"instance": "P1", "unit": "7", "plan": plan_p, "plan-sha": plan_sha, "type-file": tf}
    run(cmd_asset_children, aa, 0, "good asset children")
    inst("K1", "IMG-FIND", life="CANCELLED", obj="plan_row: a1", src=f"plan.json @{plan_sha}")  # r2: 1/1 pass
    run(cmd_asset_children, aa, 3, "cancelled producer")
    inst("K1", "IMG-FIND", obj="plan_row: a1", src=f"plan.json @{plan_sha}")
    os.remove(os.path.join(INST, "K4.md"))
    run(cmd_asset_children, aa, 3, "missing register child")
    inst("K4", "ASSET-REGISTER", obj="plan_row: a2", src=f"plan.json @{plan_sha}")
    inst("K5", "ASSET-PACK-REVIEW", done_at="2026-12-15T09:00:00+00:00", src=f"plan.json @{plan_sha}")
    run(cmd_asset_children, aa, 3, "review done first")
    inst("K5", "ASSET-PACK-REVIEW", done_at="2026-12-15T11:00:00+00:00", src=f"plan.json @{plan_sha}")
    inst("K9", "VID-FIND", obj="plan_row: a1", src=f"plan.json @{plan_sha}")
    run(cmd_asset_children, aa, 3, "extra producer")
    os.remove(os.path.join(INST, "K9.md"))

    def asset_file(name):
        fp = os.path.join(t, name); open(fp, "wb").write(name.encode())
        return fp, hashlib.sha256(name.encode()).hexdigest()
    a1p, a1s = asset_file("a1.png"); a2p, a2s = asset_file("a2.mp3"); oldp, olds = asset_file("old1.png")
    reg = {"entries": [
        {"id": "a1", "status": "approved", "unit": "7", "pdf_sha": "pdfsha1",
         "medium": "image", "role": "hero",
         "asset_path": a1p, "asset_sha256": a1s},
        {"id": "a2", "status": "approved", "unit": "7", "pdf_sha": "pdfsha1",
         "medium": "audio", "role": "music",
         "asset_path": a2p, "asset_sha256": a2s},
        {"id": "old1", "status": "approved", "unit": "3", "pdf_sha": "old",
         "medium": "image", "role": "bg",
         "asset_path": oldp, "asset_sha256": olds, "reuse_approved_for": [plan_sha]}]}
    reg_p = os.path.join(t, "reg.json"); json.dump(reg, open(reg_p, "w"))
    ca = {"plan": plan_p, "registry": reg_p, "unit": "7",
          "pdf-sha": "pdfsha1", "plan-sha": plan_sha}
    run(cmd_coverage, ca, 0, "good coverage")
    empty_p = os.path.join(t, "empty.json")
    json.dump({"unit": "7", "pdf_sha": "pdfsha1", "assets": []}, open(empty_p, "w"))
    run(cmd_coverage, dict(ca, plan=empty_p,
        **{"plan-sha": hashlib.sha256(open(empty_p, "rb").read()).hexdigest()}),
        3, "empty plan + registry (r2 planted pass)")
    reg["entries"][2].pop("reuse_approved_for")
    json.dump(reg, open(reg_p, "w"))
    run(cmd_coverage, ca, 3, "reuse approved in another unit, stale sha (r2)")
    reg["entries"][2]["reuse_approved_for"] = [plan_sha]
    reg["entries"][0]["pdf_sha"] = "stale"
    json.dump(reg, open(reg_p, "w"))
    run(cmd_coverage, ca, 3, "produced entry stale pdf sha")
    reg["entries"][0]["pdf_sha"] = "pdfsha1"; reg["entries"][0]["status"] = "pending"
    json.dump(reg, open(reg_p, "w"))
    run(cmd_coverage, ca, 3, "produced entry not approved")
    reg["entries"][0]["status"] = "approved"
    json.dump(reg, open(reg_p, "w"))
    run(cmd_coverage, dict(ca, **{"plan-sha": "f" * 64}), 3, "plan sha moved")

    open(note, "w").write(f"unit: 7\ncoverage: 3/3\nplan_sha256: {plan_sha}\n")
    run(cmd_asset_note, {"note": note, "unit": "7", "plan": plan_p,
                         "plan-sha": plan_sha}, 0, "good asset note")
    open(note, "w").write(" \n")
    run(cmd_asset_note, {"note": note, "unit": "7", "plan": plan_p,
                         "plan-sha": plan_sha}, 3, "whitespace asset note (r2)")
    # ---- Noema r3 planted cases (UNIT-PDF r3, ASSET-PACK r3) ----
    open(note, "w").write(f"unit: 70\ncoverage: 3/30\nplan_sha256: {plan_sha}\n")
    run(cmd_asset_note, {"note": note, "unit": "7", "plan": plan_p,
                         "plan-sha": plan_sha}, 3, "asset note unit: 70 / coverage 3/30 refused (whole-line)")
    open(note, "w").write(f"unit: 70\nchildren: 2/20\nfinal_pdf_sha256: {sha}\n")
    run(cmd_note, na, 3, "pdf note unit: 70 / children 2/20 refused (whole-line)")
    # producer outside the ASSET-PACK children list (UNIT-PDF as a plan producer)
    bp = json.loads(json.dumps(plan)); bp["assets"][0]["producer"] = "UNIT-PDF"
    bp_p = os.path.join(t, "bp.json"); json.dump(bp, open(bp_p, "w"))
    inst("K1", "UNIT-PDF", obj="plan_row: a1", src=f"plan.json @{plan_sha}")
    run(cmd_asset_children, dict(aa, plan=bp_p), 3, "plan producer UNIT-PDF refused (not an ASSET-PACK child)")
    inst("K1", "IMG-FIND", obj="plan_row: a1", src=f"plan.json @{plan_sha}")
    inst("K5", "ASSET-PACK-REVIEW", done_at="2026-12-15T10:00:00+00:00", src=f"plan.json @{plan_sha}")
    run(cmd_asset_children, aa, 3, "review done_at tied with a producer refused (strictly last)")
    inst("K5", "ASSET-PACK-REVIEW", done_at="2026-12-15T11:00:00+00:00", src=f"plan.json @{plan_sha}")
    run(cmd_asset_children, aa, 0, "good asset children after restore")
    big = {"unit": "7", "pdf_sha": "pdfsha1", "assets": [
        {"id": f"r{i}", "medium": "image", "role": "x", "cite": "p", "producer": "IMG-FIND"} for i in range(13)]}
    big_p = os.path.join(t, "big.json"); json.dump(big, open(big_p, "w"))
    run(cmd_coverage, dict(ca, plan=big_p, **{"plan-sha": hashlib.sha256(open(big_p, "rb").read()).hexdigest()}),
        3, "13-row plan refused (cap 12)")
    dp = json.loads(json.dumps(plan)); dp["assets"][1]["id"] = "a1"; dp["assets"][1]["producer"] = "IMG-FIND"
    dp_p = os.path.join(t, "dp.json"); json.dump(dp, open(dp_p, "w"))
    run(cmd_coverage, dict(ca, plan=dp_p, **{"plan-sha": hashlib.sha256(open(dp_p, "rb").read()).hexdigest()}),
        3, "duplicate plan row id refused")
    # ---- Noema ASSET-PACK r4 planted cases ----
    inst("K5", "ASSET-PACK-REVIEW", done_at="2026-12-15T10:30:00+02:00", src=f"plan.json @{plan_sha}")
    run(cmd_asset_children, aa, 3, "review 10:30+02:00 (=08:30Z) before 10:00Z children refused (r4 instant compare)")
    inst("K5", "ASSET-PACK-REVIEW", done_at="2026-12-15T11:00:00+00:00", src=f"plan.json @{plan_sha}")
    inst("K1", "IMG-FIND", obj="plan_row: a1", src="plan.json @oldsha999")
    run(cmd_asset_children, aa, 3, "producer child sourced from stale plan sha refused (r4)")
    inst("K1", "IMG-FIND", obj="plan_row: a1", src=f"plan.json @{plan_sha}")
    both = json.loads(json.dumps(plan)); both["assets"][2]["producer"] = "IMG-FIND"
    both_p = os.path.join(t, "both.json"); json.dump(both, open(both_p, "w"))
    run(cmd_asset_children, dict(aa, plan=both_p,
        **{"plan-sha": hashlib.sha256(open(both_p, "rb").read()).hexdigest()}),
        3, "plan row with both reuse and producer refused (r4)")
    fake = json.loads(json.dumps(reg))
    for e, ch in zip(fake["entries"], "abc"):
        e["asset_sha256"] = ch * 64
    json.dump(fake, open(reg_p, "w"))
    run(cmd_coverage, ca, 3, "registry asset_sha256 of 64 repeated letters refused, file opened (r4)")
    json.dump(reg, open(reg_p, "w"))
    open(note, "w").write(f"unit: 7\ncoverage: 3/3\nplan_sha256: {plan_sha}\ncoverage: 0/3\nunit: 99\n")
    run(cmd_asset_note, {"note": note, "unit": "7", "plan": plan_p, "plan-sha": plan_sha},
        3, "asset note contradictory duplicate unit/coverage lines refused (r4)")
    # one-open: empty lifecycle counts as open
    inst("P3", "ASSET-PACK", life="''", parent="")
    run(cmd_one_open, {"type": "ASSET-PACK", "unit": "7", "instance": "P1"}, 3, "half-minted pack (empty lifecycle) counts as open")
    os.remove(os.path.join(INST, "P3.md"))
    run(cmd_one_open, {"type": "ASSET-PACK", "unit": "7", "instance": "P1"}, 0, "no other pack open")
    # UNIT-PDF children: exact @sha token
    inst("P1", "UNIT-PDF", life="RUNNING", parent="")  # r8: parent proved
    for f in glob.glob(os.path.join(INST, "K*.md")):
        os.remove(f)
    inst("C1", "PDF-SEGMENT", src="tx@abc1234evil"); inst("C2", "PDF-FINAL100")
    run(cmd_children, base, 3, "source tx@abc1234evil refused for pin abc123 (exact token)")
    inst("C1", "PDF-SEGMENT", src="transcript locked, see abc123 in prose")
    run(cmd_children, base, 3, "source merely mentioning abc123 refused")
    inst("C1", "PDF-SEGMENT", src="plans/context/units/unit-07/TRANSCRIPT_LOCKED.md @abc123")
    run(cmd_children, base, 0, "source 'path @abc123' accepted")
    # status duplicate row
    inst("C1R", "PDF-SEGMENT"); inst("C3", "PDF-SEGMENT", life="CANCELLED")
    open(status, "w").write(f"unit: 7\nfinal_pdf_sha256: {sha}\n- C1 PDF-SEGMENT DONE\n- C1 PDF-SEGMENT DONE\n- C2 PDF-FINAL100 DONE\n")
    for f in ("C1R", "C3"):
        os.remove(os.path.join(INST, f + ".md"))
    run(cmd_status, sa, 3, "status listing C1 twice refused")
    open(status, "w").write(f"unit: 7\nfinal_pdf_sha256: {sha}\n- C1 PDF-SEGMENT DONE\n- C2 PDF-FINAL100 DONE\n")
    run(cmd_status, sa, 0, "status with each child once accepted")
    # documented decision: approved supersedes fresh (Hadi's verdict on the same bytes)
    run(cmd_pdf_final, fa, 0, "approved + stale fresh on the same pdf sha passes by decision (approved supersedes fresh)",
        stdin=json.dumps({"unit": 7, "label": "approved", "score": 100, "stamped": True, "fresh": "stale",
                          "fresh_same_pdf": False, "pdf_sha256": sha}))
    run(cmd_pdf_final, fa, 3, "approved label for another pdf sha still refused",
        stdin=json.dumps({"unit": 7, "label": "approved", "score": 100, "stamped": True, "pdf_sha256": "c" * 64}))
    # ---- Noema UNIT-PDF r4 planted cases ----
    inst("C1", "PDF-SEGMENT", src="tx@abc123-evil")
    run(cmd_children, base, 3, "source tx@abc123-evil refused (hyphen-suffixed ref, r4 d1)")
    inst("C1", "PDF-SEGMENT", src="tx@abc123.txt")
    run(cmd_children, base, 3, "source tx@abc123.txt refused (dot-suffixed ref, r4 d1)")
    inst("C1", "PDF-SEGMENT", src="notes @abc123 not-a-source-pin")
    run(cmd_children, base, 3, "prose @abc123 entry refused, pin must end the entry (r4 d1)")
    inst("C1", "PDF-SEGMENT", src="plans/x/TRANSCRIPT_LOCKED.md @abc123 (TX-AMEND)")
    run(cmd_children, base, 0, "source 'path @abc123 (TX-AMEND)' accepted")
    inst("C1", "PDF-SEGMENT")
    good_status = f"unit: 7\nfinal_pdf_sha256: {sha}\n- C1 PDF-SEGMENT DONE\n- C2 PDF-FINAL100 DONE\n"
    open(status, "w").write(good_status + "unit: 70\n")
    run(cmd_status, sa, 3, "status duplicate unit: 7 + unit: 70 refused (r4 d3)")
    open(status, "w").write(good_status + f"final_pdf_sha256: {'b' * 64}\n")
    run(cmd_status, sa, 3, "status two final_pdf_sha256 lines refused (r4 d3)")
    open(status, "w").write(good_status + "- C99\n")
    run(cmd_status, sa, 3, "status malformed extra row - C99 refused (r4 d3)")
    open(status, "w").write(good_status)
    run(cmd_status, sa, 0, "status clean again accepted")
    open(note, "w").write(f"unit: 7\nunit: 70\nchildren: 2/2\nchildren: 0/2\nfinal_pdf_sha256: {sha}\nfinal_pdf_sha256: {'b' * 64}\n")
    run(cmd_note, na, 3, "note contradictory duplicate unit/children/sha lines refused (r4 d4)")
    open(note, "w").write(f"unit: 7\nchildren: 2/2\nfinal_pdf_sha256: {sha}\n")
    run(cmd_note, na, 0, "note single lines accepted again")
    inst("P2", "UNIT-PDF", life="DONE", parent="")
    run(cmd_one_open, {"type": "UNIT-PDF", "unit": "7", "instance": "P1"}, 3,
        "second DONE parent refused at close re-proof (r4 d5)")
    inst("P2", "UNIT-PDF", life="CANCELLED", parent="")
    run(cmd_one_open, {"type": "UNIT-PDF", "unit": "7", "instance": "P1"}, 0,
        "cancelled predecessor parent allowed (redo path)")
    os.remove(os.path.join(INST, "P2.md"))
    # ---- Noema UNIT-PDF r8 planted cases ----
    run(cmd_children, dict(base, instance="NOPE"), 3,
        "missing parent instance refused (r8)")
    inst("P1", "BANANA", life="FAILED", parent="")
    run(cmd_children, base, 3, "BANANA FAILED parent refused (r8)")
    run(cmd_status, sa, 3, "BANANA FAILED parent refused in status (r8)")
    run(cmd_one_open, {"type": "UNIT-PDF", "unit": "7", "instance": "P1"}, 3,
        "BANANA FAILED named parent refused in one-open (r8)")
    run(cmd_one_open, {"type": "UNIT-PDF", "unit": "7", "instance": "NOPE"}, 3,
        "missing named parent refused in one-open (r8)")
    inst("P1", "UNIT-PDF", life="RUNNING", parent="")
    inst("C1dup", "PDF-FINAL100")  # file C1dup.md, instance_id rewritten below
    dup_p = os.path.join(INST, "C1dup.md")
    dup_txt = open(dup_p).read().replace("instance_id: C1dup", "instance_id: C1")
    open(dup_p, "w").write(dup_txt)
    run(cmd_children, base, 3, "duplicate child instance_id C1 refused (r8)")
    run(cmd_status, sa, 3, "duplicate child instance_id refused in status (r8)")
    os.remove(dup_p)
    c1_p = os.path.join(INST, "C1.md")
    c1_txt = open(c1_p).read().replace(
        "\n---\n", "\nLifecycle: FAILED\nverdict: REJECTED\n---\n")
    open(c1_p, "w").write(c1_txt)
    run(cmd_children, base, 3,
        "child Lifecycle: FAILED beside lifecycle DONE refused (r8)")
    inst("C1", "PDF-SEGMENT")
    inst("C1", "PDF-SEGMENT", src="banana @abc123")
    run(cmd_children, base, 3, "banana source pin (no transcript path) refused (r8)")
    inst("C1", "PDF-SEGMENT")
    run(cmd_children, base, 0, "r8 good children after plants")
    open(status, "w").write(good_status + "**unit:** 8\n_unit_: 8\n"
                            "## unit: 8\nresult: FAILED\nverdict: REJECTED\n"
                            "score: 0\napproved_by: maker\n")
    run(cmd_status, sa, 3, "decorated/FAILED status lines refused (r8)")
    open(status, "w").write(good_status + f"> final_pdf_sha256: {'b' * 64}\n")
    run(cmd_status, sa, 3, "blockquote duplicate sha status line refused (r8)")
    open(status, "w").write(good_status)
    run(cmd_status, sa, 0, "r8 good status after plants")
    open(note, "w").write(f"unit: 7\nchildren: 2/2\nfinal_pdf_sha256: {sha}\n"
                          "**unit:** 70\n## children: 0/12\nunit=70\n"
                          "result: FAILED\nverdict: REJECTED\nscore: 0\n")
    run(cmd_note, na, 3, "decorated/FAILED note lines refused (r8)")
    open(note, "w").write(f"unit: 7\nchildren: 2/2\nfinal_pdf_sha256: {sha}\n")
    run(cmd_note, na, 0, "r8 good note after plants")
    run(cmd_pdf_final, fa, 3, "duplicate JSON keys in pdfscore stdin refused (r8)",
        stdin='{"unit": 7, "label": "rejected", "label": "approved", '
              '"score": 0, "score": 100, "pdf_sha256": "' + "b" * 64 +
              '", "pdf_sha256": "' + sha + '"}')
    run(cmd_pdf_final, fa, 3, "pdfscore unit 8 refused (r8)",
        stdin=json.dumps({"unit": 8, "label": "approved", "score": 100,
                          "pdf_sha256": sha}))
    run(cmd_pdf_final, fa, 3, "pdfscore 100.0 for unit 8 refused (r8)",
        stdin=json.dumps({"unit": 8, "label": "approved", "score": 100.0,
                          "pdf_sha256": sha}))
    run(cmd_pdf_final, fa, 3, "pdfscore verdict REJECTED refused (r8)",
        stdin=json.dumps({"unit": 7, "label": "approved", "score": 100,
                          "verdict": "REJECTED", "pdf_sha256": sha}))
    run(cmd_pdf_final, fa, 0, "honest pdfscore 100.0 approved unit 7 passes (r8)",
        stdin=json.dumps({"unit": 7, "label": "approved", "score": 100.0,
                          "pdf_sha256": sha}))
    for typ, unt in (("UNIT\u200b-PDF", "7"), ("UNIT\u2013PDF", "7"),
                     ("UNIT.PDF", "7"), ("UNIT-PDF", "\uff17"),
                     ("UNIT-PDF", "7\u200b")):
        inst("P2", typ, life="DONE", parent="", unit=unt)
        run(cmd_one_open, {"type": "UNIT-PDF", "unit": "7", "instance": "P1"},
            3, f"second DONE parent {typ!r} unit {unt!r} refused (r8)")
    os.remove(os.path.join(INST, "P2.md"))
    run(cmd_one_open, {"type": "UNIT-PDF", "unit": "7", "instance": "P1"}, 0,
        "r8 one-open good after plants")
    inst("P1", "ASSET-PACK", life="RUNNING", parent="")  # restore for r6+
    # ---- Noema ASSET-PACK r6 planted cases ----
    for f in glob.glob(os.path.join(INST, "C*.md")):
        os.remove(f)
    for iid, typ, obj in (("K1", "IMG-FIND", "plan_row: a1"), ("K2", "ASSET-REGISTER", "plan_row: a1"),
                          ("K3", "AUD-MUSIC-FIND", "plan_row: a2"), ("K4", "ASSET-REGISTER", "plan_row: a2")):
        inst(iid, typ, obj=obj, src=f"plan.json @{plan_sha}")
    inst("K5", "ASSET-PACK-REVIEW", src=f"plan.json @{plan_sha}")
    run(cmd_asset_children, aa, 0, "r6 good asset children (register after producer)")
    inst("K2", "ASSET-REGISTER", obj="plan_row: a1", src=f"plan.json @{plan_sha}",
         done_at="2026-12-15T08:00:00+00:00")
    run(cmd_asset_children, aa, 3, "register DONE before its producer refused (r6)")
    inst("K2", "ASSET-REGISTER", obj="plan_row: a1", src=f"plan.json @{plan_sha}")
    inst("K1", "IMG-FIND", obj="plan_row: a1", src=f"banana @{plan_sha}")
    run(cmd_asset_children, aa, 3, "child source banana at plan sha refused, plan path unnamed (r6)")
    inst("K1", "IMG-FIND", obj="plan_row: a1", src=f"plan.json @{plan_sha}")
    inst("K5", "ASSET-PACK-REVIEW", src=f"plan.json @{plan_sha}", maker="run-K1")
    run(cmd_asset_children, aa, 3, "review sharing a producer maker_run refused (r6)")
    inst("K5", "ASSET-PACK-REVIEW", src=f"plan.json @{plan_sha}", claimed="worker-K3")
    run(cmd_asset_children, aa, 3, "review sharing a producer claimed_by refused (r6)")
    inst("K5", "ASSET-PACK-REVIEW", src=f"plan.json @{plan_sha}",
         done_at="2999-01-01T00:00:00+00:00")
    run(cmd_asset_children, aa, 3, "done_at in year 2999 refused (r6)")
    inst("K5", "ASSET-PACK-REVIEW", src=f"plan.json @{plan_sha}")
    # Blender chain order
    plan_b = {"unit": "7", "pdf_sha": "pdfsha1", "assets": [
        {"id": "b1", "medium": "blender", "role": "model", "cite": "p1.1", "producer": "BL-MODEL"},
        {"id": "b2", "medium": "blender", "role": "material", "cite": "p1.1", "producer": "BL-MATERIAL"}]}
    plan_bp = os.path.join(t, "plan_b.json"); json.dump(plan_b, open(plan_bp, "w"))
    plan_b_sha = hashlib.sha256(open(plan_bp, "rb").read()).hexdigest()
    tf2 = os.path.join(t, "ASSET-PACK2.md")
    open(tf2, "w").write('---\nchildren: ["ASSET-REGISTER", "ASSET-PACK-REVIEW", "BL-MODEL", "BL-MATERIAL"]\n---\n')
    for iid, typ, obj, dat in (("B1", "BL-MODEL", "plan_row: b1", "2026-12-15T10:00:00+00:00"),
                               ("B2", "ASSET-REGISTER", "plan_row: b1", "2026-12-15T10:30:00+00:00"),
                               ("B3", "BL-MATERIAL", "plan_row: b2", "2026-12-15T09:00:00+00:00"),
                               ("B4", "ASSET-REGISTER", "plan_row: b2", "2026-12-15T10:30:00+00:00"),
                               ("B5", "ASSET-PACK-REVIEW", "", "2026-12-15T11:00:00+00:00")):
        inst(iid, typ, parent="P7", obj=obj, src=f"plan_b.json @{plan_b_sha}", done_at=dat)
    inst("P7", "ASSET-PACK", life="RUNNING", parent="")
    ba = {"instance": "P7", "unit": "7", "plan": plan_bp, "plan-sha": plan_b_sha, "type-file": tf2}
    run(cmd_asset_children, ba, 3, "Blender material DONE before model refused (r6 chain order)")
    inst("B3", "BL-MATERIAL", parent="P7", obj="plan_row: b2",
         src=f"plan_b.json @{plan_b_sha}", done_at="2026-12-15T10:15:00+00:00")
    run(cmd_asset_children, ba, 0, "Blender chain in order accepted (r6)")
    os.remove(os.path.join(INST, "P7.md"))
    # coverage r6 plants
    json.dump(reg, open(reg_p, "w"))
    run(cmd_coverage, ca, 0, "r6 good coverage")
    plan_c = json.loads(json.dumps(plan)); plan_c["assets"][1]["medium"] = "image"
    plan_cp = os.path.join(t, "plan_c.json"); json.dump(plan_c, open(plan_cp, "w"))
    reg2 = json.loads(json.dumps(reg))
    reg2["entries"][1]["asset_path"] = a1p; reg2["entries"][1]["asset_sha256"] = a1s
    json.dump(reg2, open(reg_p, "w"))
    run(cmd_coverage, dict(ca, plan=plan_cp,
        **{"plan-sha": hashlib.sha256(open(plan_cp, "rb").read()).hexdigest()}),
        3, "same asset_path/sha covering two produced rows refused (r6)")
    reg2 = json.loads(json.dumps(reg)); reg2["entries"][1]["asset_path"] = a1p
    reg2["entries"][1]["asset_sha256"] = a1s
    json.dump(reg2, open(reg_p, "w"))
    run(cmd_coverage, ca, 3, "image file covering an audio row refused by medium (r6)")
    zp = os.path.join(t, "zero.png"); open(zp, "wb").write(b"")
    reg2 = json.loads(json.dumps(reg)); reg2["entries"][0]["asset_path"] = zp
    reg2["entries"][0]["asset_sha256"] = hashlib.sha256(b"").hexdigest()
    json.dump(reg2, open(reg_p, "w"))
    run(cmd_coverage, ca, 3, "zero-byte asset refused (r6)")
    outside = os.path.join(os.path.dirname(t), f"composite-outside-{os.getpid()}.png")
    open(outside, "wb").write(b"outside")
    reg2 = json.loads(json.dumps(reg)); reg2["entries"][0]["asset_path"] = outside
    reg2["entries"][0]["asset_sha256"] = hashlib.sha256(b"outside").hexdigest()
    json.dump(reg2, open(reg_p, "w"))
    run(cmd_coverage, ca, 3, "asset_path outside the repo tree refused (r6)")
    os.remove(outside)
    plan_d = json.loads(json.dumps(plan)); del plan_d["assets"][0]["role"]
    plan_dp = os.path.join(t, "plan_d.json"); json.dump(plan_d, open(plan_dp, "w"))
    json.dump(reg, open(reg_p, "w"))
    run(cmd_coverage, dict(ca, plan=plan_dp,
        **{"plan-sha": hashlib.sha256(open(plan_dp, "rb").read()).hexdigest()}),
        3, "plan row without role refused (r6)")
    reg2 = json.loads(json.dumps(reg))
    reg2["entries"][2]["reuse_approved_for"] = f"NOT-approved {plan_sha}"
    json.dump(reg2, open(reg_p, "w"))
    run(cmd_coverage, ca, 3, "reuse_approved_for string containing plan sha refused (r6)")
    json.dump(reg, open(reg_p, "w"))
    # asset-note r6 plants
    na6 = {"note": note, "unit": "7", "plan": plan_p, "plan-sha": plan_sha, "instance": "P1"}
    open(note, "w").write(f"instance: P1\nunit: 7\ncoverage: 3/3\nplan_sha256: {plan_sha}\nresult: DONE\n")
    run(cmd_asset_note, na6, 0, "r6 good asset note with instance line")
    open(note, "w").write(f"instance: P1\nunit: 7\ncoverage: 3/3\nplan_sha256: {'f' * 64}\n")
    run(cmd_asset_note, dict(na6, **{"plan-sha": "f" * 64}), 3,
        "asset note bogus plan_sha256 refused, plan file hashed (r6)")
    open(note, "w").write(f"instance: OTHER-PACK-99\nunit: 7\ncoverage: 3/3\nplan_sha256: {plan_sha}\n")
    run(cmd_asset_note, na6, 3, "asset note naming another pack refused (r6)")
    open(note, "w").write(f"instance: P1\nunit: 7\ncoverage: 3/3\nplan_sha256: {plan_sha}\nresult: FAILED\n")
    run(cmd_asset_note, na6, 3, "asset note result FAILED refused (r6)")
    # one-open r6 plants
    for life in ("ESCALATED", "KILLED", "FAILED", "running"):
        inst("P4", "ASSET-PACK", life=life, parent="")
        run(cmd_one_open, {"type": "ASSET-PACK", "unit": "7", "instance": "P1"}, 3,
            f"second pack lifecycle {life} refused by one-open (r6)")
    inst("P4", "ASSET-PACK", life="CANCELLED", parent="")
    run(cmd_one_open, {"type": "ASSET-PACK", "unit": "7", "instance": "P1"}, 0,
        "cancelled predecessor pack allowed by one-open (r6 terminal set)")
    os.remove(os.path.join(INST, "P4.md"))
    # ---- Noema ASSET-PACK r7 planted cases ----
    run(cmd_asset_children, aa, 0, "r7 good asset children (provenance present)")
    inst("K1", "IMG-FIND", obj="plan_row: a1", src=f"plan.json @{plan_sha}", maker="")
    run(cmd_asset_children, aa, 3, "producer empty maker_run refused (r7 vacuous non-maker)")
    inst("K1", "IMG-FIND", obj="plan_row: a1", src=f"plan.json @{plan_sha}", claimed="")
    run(cmd_asset_children, aa, 3, "producer empty claimed_by refused (r7)")
    inst("K1", "IMG-FIND", obj="plan_row: a1", src=f"plan.json @{plan_sha}",
         claimed_at="2026-12-15T10:05:00+00:00")
    run(cmd_asset_children, aa, 3, "producer claimed_at after done_at refused (r7)")
    inst("K1", "IMG-FIND", obj="plan_row: a1", src=f"plan.json @{plan_sha}",
         claimed_at="banana")
    run(cmd_asset_children, aa, 3, "producer claimed_at banana refused (r7)")
    inst("K1", "IMG-FIND", obj="plan_row: a1", src=f"plan.json @{plan_sha}")
    inst("K5", "ASSET-PACK-REVIEW", src=f"plan.json @{plan_sha}", maker="run-K2")
    run(cmd_asset_children, aa, 3, "review sharing a register maker_run refused (r7)")
    inst("K5", "ASSET-PACK-REVIEW", src=f"plan.json @{plan_sha}", claimed="worker-K2")
    run(cmd_asset_children, aa, 3, "review sharing a register claimed_by refused (r7)")
    inst("K5", "ASSET-PACK-REVIEW", src=f"plan.json @{plan_sha}")
    # depends ordering: IMG-EDIT depends on a1, DONE before its base producer
    plan_e = {"unit": "7", "pdf_sha": "pdfsha1", "assets": [
        {"id": "a1", "medium": "image", "role": "hero", "cite": "p1.1",
         "producer": "IMG-GENERATE"},
        {"id": "a2", "medium": "image", "role": "hero-edit", "cite": "p1.2",
         "producer": "IMG-EDIT", "depends": "a1"}]}
    plan_ep = os.path.join(t, "plan_e.json"); json.dump(plan_e, open(plan_ep, "w"))
    plan_e_sha = hashlib.sha256(open(plan_ep, "rb").read()).hexdigest()
    tf3 = os.path.join(t, "ASSET-PACK3.md")
    open(tf3, "w").write('---\nchildren: ["ASSET-REGISTER", "ASSET-PACK-REVIEW", "IMG-GENERATE", "IMG-EDIT"]\n---\n')
    for iid, typ, obj, dat in (("E1", "IMG-GENERATE", "plan_row: a1", "2026-12-15T10:00:00+00:00"),
                               ("E2", "ASSET-REGISTER", "plan_row: a1", "2026-12-15T10:30:00+00:00"),
                               ("E3", "IMG-EDIT", "plan_row: a2", "2026-12-15T09:30:00+00:00"),
                               ("E4", "ASSET-REGISTER", "plan_row: a2", "2026-12-15T10:30:00+00:00"),
                               ("E5", "ASSET-PACK-REVIEW", "", "2026-12-15T11:00:00+00:00")):
        inst(iid, typ, parent="P8", obj=obj, src=f"plan_e.json @{plan_e_sha}", done_at=dat)
    inst("P8", "ASSET-PACK", life="RUNNING", parent="")
    ea = {"instance": "P8", "unit": "7", "plan": plan_ep, "plan-sha": plan_e_sha, "type-file": tf3}
    run(cmd_asset_children, ea, 3, "IMG-EDIT DONE before depends base producer refused (r7)")
    inst("E3", "IMG-EDIT", parent="P8", obj="plan_row: a2",
         src=f"plan_e.json @{plan_e_sha}", done_at="2026-12-15T10:15:00+00:00")
    run(cmd_asset_children, ea, 0, "IMG-EDIT DONE after depends base producer accepted (r7)")
    os.remove(os.path.join(INST, "P8.md"))
    # producer whitelist + cite shape in load_plan (children and coverage)
    plan_f = json.loads(json.dumps(plan))
    plan_f["assets"][1].update(producer="IMG-FIND", role="banana", cite="banana")
    plan_fp = os.path.join(t, "plan_f.json"); json.dump(plan_f, open(plan_fp, "w"))
    plan_f_sha = hashlib.sha256(open(plan_fp, "rb").read()).hexdigest()
    json.dump(reg, open(reg_p, "w"))
    run(cmd_coverage, dict(ca, plan=plan_fp, **{"plan-sha": plan_f_sha}), 3,
        "audio row producer IMG-FIND banana cite refused in coverage (r7 whitelist)")
    run(cmd_asset_children, dict(aa, plan=plan_fp, **{"plan-sha": plan_f_sha}), 3,
        "audio row producer IMG-FIND banana cite refused in asset-children (r7)")
    plan_g = json.loads(json.dumps(plan)); plan_g["assets"][0]["cite"] = "banana"
    plan_gp = os.path.join(t, "plan_g.json"); json.dump(plan_g, open(plan_gp, "w"))
    run(cmd_coverage, dict(ca, plan=plan_gp,
        **{"plan-sha": hashlib.sha256(open(plan_gp, "rb").read()).hexdigest()}), 3,
        "banana cite with whitelisted producer refused (r7 cite shape)")
    plan_h = json.loads(json.dumps(plan)); plan_h["assets"][0]["cite"] = "cue:B1"
    plan_hp = os.path.join(t, "plan_h.json"); json.dump(plan_h, open(plan_hp, "w"))
    run(cmd_coverage, dict(ca, plan=plan_hp,
        **{"plan-sha": hashlib.sha256(open(plan_hp, "rb").read()).hexdigest()}), 3,
        "cue cite on image row refused (r7)")
    # one-open canonical unit spellings
    for unit in ("", "07", "7 ", "unit-07"):
        inst("P4", "ASSET-PACK", life="RUNNING", parent="", unit=unit)
        run(cmd_one_open, {"type": "ASSET-PACK", "unit": "7", "instance": "P1"}, 3,
            f"second RUNNING pack scope.unit {unit!r} refused by one-open (r7)")
    inst("P4", "ASSET-PACK", life="RUNNING", parent="", unit="8")
    run(cmd_one_open, {"type": "ASSET-PACK", "unit": "7", "instance": "P1"}, 0,
        "pack for unit 8 allowed beside unit 7 (r7)")
    inst("P4", "ASSET-PACK", life="CANCELLED", parent="", unit="")
    run(cmd_one_open, {"type": "ASSET-PACK", "unit": "7", "instance": "P1"}, 0,
        "cancelled empty-unit pack allowed by one-open (r7 terminal set)")
    os.remove(os.path.join(INST, "P4.md"))
    # ---- Noema ASSET-PACK r8 planted cases ----
    run(cmd_asset_children, aa, 0, "r8 good asset children (parent P1 differs)")
    inst("K5", "ASSET-PACK-REVIEW", src=f"plan.json @{plan_sha}", maker="run-P1")
    run(cmd_asset_children, aa, 3, "review sharing parent pack maker_run refused (r8)")
    inst("K5", "ASSET-PACK-REVIEW", src=f"plan.json @{plan_sha}", claimed="worker-P1")
    run(cmd_asset_children, aa, 3, "review sharing parent pack claimed_by refused (r8)")
    inst("K5", "ASSET-PACK-REVIEW", src=f"plan.json @{plan_sha}")
    run(cmd_asset_children, aa, 0, "r8 good asset children after restore")
    for prod in ("AUD-VOICE-TAKE", "AUD-WORD-ONSETS"):
        plan_v = json.loads(json.dumps(plan)); plan_v["assets"][1]["producer"] = prod
        plan_vp = os.path.join(t, "plan_v.json"); json.dump(plan_v, open(plan_vp, "w"))
        plan_v_sha = hashlib.sha256(open(plan_vp, "rb").read()).hexdigest()
        json.dump(reg, open(reg_p, "w"))
        run(cmd_coverage, dict(ca, plan=plan_vp, **{"plan-sha": plan_v_sha}), 3,
            f"{prod} row refused in coverage (r8 UNIT-AUDIO-PASS, not pack)")
        run(cmd_asset_children, dict(aa, plan=plan_vp, **{"plan-sha": plan_v_sha}), 3,
            f"{prod} row refused in asset-children (r8)")
    for typ in ("asset-pack", "Asset_Pack", " ASSET-PACK "):
        inst("P4", typ, life="RUNNING", parent="", unit="7")
        run(cmd_one_open, {"type": "ASSET-PACK", "unit": "7", "instance": "P1"}, 3,
            f"second RUNNING pack type_id {typ!r} refused by one-open (r8)")
    os.remove(os.path.join(INST, "P4.md"))
    json.dump(reg, open(reg_p, "w"))
    run(cmd_coverage, ca, 0, "r8 good coverage (entries registry)")
    json.dump({"assets": reg["entries"]}, open(reg_p, "w"))
    run(cmd_coverage, ca, 3, "assets-shaped registry refused, canonical entries (r8)")
    reg2 = json.loads(json.dumps(reg)); reg2["entries"][0].update(medium="audio", role="banana")
    json.dump(reg2, open(reg_p, "w"))
    run(cmd_coverage, ca, 3, "registry medium audio role banana on image hero row refused (r8)")
    reg2 = json.loads(json.dumps(reg)); reg2["entries"][0]["role"] = "banana"
    json.dump(reg2, open(reg_p, "w"))
    run(cmd_coverage, ca, 3, "registry role mismatch with plan row refused (r8)")
    reg2 = json.loads(json.dumps(reg))
    reg2["entries"][2]["asset_path"] = a1p; reg2["entries"][2]["asset_sha256"] = a1s
    json.dump(reg2, open(reg_p, "w"))
    run(cmd_coverage, ca, 3, "reuse row sharing produced row asset_path/sha refused (r8)")
    json.dump(reg, open(reg_p, "w"))
    run(cmd_coverage, ca, 0, "r8 good coverage after restore")
    # ---- Noema ASSET-PACK r9 planted cases ----
    run(cmd_asset_children, aa, 0, "r9 good asset children (bound parent)")
    # duplicate JSON keys: plan producer, registry status/entries/medium
    dup_p = os.path.join(t, "plan_dup.json")
    open(dup_p, "w").write(json.dumps(plan).replace(
        '"producer": "AUD-MUSIC-FIND"',
        '"producer": "AUD-VOICE-TAKE", "producer": "AUD-MUSIC-FIND"'))
    dup_sha = hashlib.sha256(open(dup_p, "rb").read()).hexdigest()
    run(cmd_coverage, dict(ca, plan=dup_p, **{"plan-sha": dup_sha}), 3,
        "plan duplicate producer key refused (r9 strict JSON)")
    run(cmd_asset_children, dict(aa, plan=dup_p, **{"plan-sha": dup_sha}), 3,
        "plan duplicate producer key refused in asset-children (r9)")
    for label, raw in (
            ("status draft-then-approved", json.dumps(reg).replace(
                '"status": "approved"', '"status": "draft", "status": "approved"', 1)),
            ("entries []-then-good", '{"entries": [], "entries": ' +
                json.dumps(reg["entries"]) + "}"),
            ("medium audio-then-image", json.dumps(reg).replace(
                '"medium": "image"', '"medium": "audio", "medium": "image"', 1))):
        open(reg_p, "w").write(raw)
        run(cmd_coverage, ca, 3, f"registry duplicate key {label} refused (r9)")
    json.dump(reg, open(reg_p, "w"))
    run(cmd_coverage, ca, 0, "r9 good coverage after dup-key plants")
    # duplicate YAML keys: child lifecycle, second-pack type_id
    k1 = open(os.path.join(INST, "K1.md")).read()
    open(os.path.join(INST, "K1.md"), "w").write(
        k1.replace("\n---\n", "\nlifecycle: RUNNING\n---\n"))
    run(cmd_asset_children, aa, 3,
        "child duplicate YAML lifecycle RUNNING-then-DONE refused (r9)")
    inst("K1", "IMG-FIND", obj="plan_row: a1", src=f"plan.json @{plan_sha}")
    open(os.path.join(INST, "P4.md"), "w").write(
        "---\ninstance_id: P4\ntype_id: ASSET-PACK\ntype_id: OTHER\n"
        "lifecycle: RUNNING\nparent_instance: ''\nscope: {unit: '7'}\n---\n")
    run(cmd_one_open, {"type": "ASSET-PACK", "unit": "7", "instance": "P1"}, 3,
        "second pack duplicate YAML type_id ASSET-PACK-then-OTHER refused (r9)")
    os.remove(os.path.join(INST, "P4.md"))
    run(cmd_one_open, {"type": "ASSET-PACK", "unit": "7", "instance": "P1"}, 0,
        "r9 one-open good after dup-YAML plant")
    # parent binding: type, unit, lifecycle
    for kw, label in ((dict(typ="BANANA"), "type_id BANANA"),
                      (dict(unit="8"), "scope.unit 8"),
                      (dict(life="FAILED"), "lifecycle FAILED"),
                      (dict(life="KILLED"), "lifecycle KILLED"),
                      (dict(life="DONE"), "lifecycle DONE terminal")):
        inst("P1", kw.pop("typ", "ASSET-PACK"), parent="", **{"life": "RUNNING", **kw})
        run(cmd_asset_children, aa, 3, f"parent {label} refused (r9 parent binding)")
    inst("P1", "ASSET-PACK", life="RUNNING", parent="")
    run(cmd_asset_children, aa, 0, "r9 good asset children after parent plants")
    # Blender duplicate stage: late BL-MODEL (B0 sorts first) after material
    plan_b3 = {"unit": "7", "pdf_sha": "pdfsha1", "assets": [
        {"id": "b1", "medium": "blender", "role": "model", "cite": "p1.1", "producer": "BL-MODEL"},
        {"id": "b2", "medium": "blender", "role": "material", "cite": "p1.1", "producer": "BL-MATERIAL"},
        {"id": "b3", "medium": "blender", "role": "model2", "cite": "p1.2", "producer": "BL-MODEL"}]}
    plan_b3p = os.path.join(t, "plan_b3.json"); json.dump(plan_b3, open(plan_b3p, "w"))
    plan_b3_sha = hashlib.sha256(open(plan_b3p, "rb").read()).hexdigest()
    inst("P7", "ASSET-PACK", life="RUNNING", parent="")
    for iid, typ, obj, dat in (
            ("B1", "BL-MODEL", "plan_row: b1", "2026-12-15T10:00:00+00:00"),
            ("B2", "ASSET-REGISTER", "plan_row: b1", "2026-12-15T10:30:00+00:00"),
            ("B3", "BL-MATERIAL", "plan_row: b2", "2026-12-15T10:10:00+00:00"),
            ("B4", "ASSET-REGISTER", "plan_row: b2", "2026-12-15T10:40:00+00:00"),
            ("B0", "BL-MODEL", "plan_row: b3", "2026-12-15T10:20:00+00:00"),
            ("B6", "ASSET-REGISTER", "plan_row: b3", "2026-12-15T10:50:00+00:00"),
            ("B5", "ASSET-PACK-REVIEW", "", "2026-12-15T11:00:00+00:00")):
        inst(iid, typ, parent="P7", obj=obj,
             src=f"plan_b3.json @{plan_b3_sha}", done_at=dat)
    ba3 = {"instance": "P7", "unit": "7", "plan": plan_b3p,
           "plan-sha": plan_b3_sha, "type-file": tf2}
    run(cmd_asset_children, ba3, 3,
        "late duplicate BL-MODEL after BL-MATERIAL refused (r9 pairwise chain)")
    inst("B0", "BL-MODEL", parent="P7", obj="plan_row: b3",
         src=f"plan_b3.json @{plan_b3_sha}", done_at="2026-12-15T09:55:00+00:00")
    run(cmd_asset_children, ba3, 0,
        "both BL-MODEL before BL-MATERIAL accepted (r9)")
    os.remove(os.path.join(INST, "P7.md")); os.remove(os.path.join(INST, "B0.md"))
    os.remove(os.path.join(INST, "B6.md"))
    # asset-note key canonicalisation beside the good lines
    good_note = (f"instance: P1\nunit: 7\ncoverage: 3/3\n"
                 f"plan_sha256: {plan_sha}\n")
    naa = {"note": note, "unit": "7", "plan": plan_p,
           "plan-sha": plan_sha, "instance": "P1"}
    open(note, "w").write(good_note)
    run(cmd_asset_note, naa, 0, "r9 good asset note")
    for extra in ("Result: FAILED\n", "result : FAILED\n", "Unit: 70\n",
                  "UNIT: 70\n", "unit : 70\n", "Coverage: 0/3\n",
                  "  result: FAILED\n"):
        open(note, "w").write(good_note + extra)
        run(cmd_asset_note, naa, 3,
            f"asset note {extra.strip()!r} beside good lines refused (r9)")
    open(note, "w").write(good_note)
    run(cmd_asset_note, naa, 0, "r9 good asset note after plants")
    # provenance casefold + exactly one plan_row token
    inst("K5", "ASSET-PACK-REVIEW", src=f"plan.json @{plan_sha}",
         claimed="WORKER-P1")
    run(cmd_asset_children, aa, 3,
        "review claimed_by case-variant of parent refused (r9 casefold)")
    inst("K5", "ASSET-PACK-REVIEW", src=f"plan.json @{plan_sha}", maker="RUN-K1")
    run(cmd_asset_children, aa, 3,
        "review maker_run case-variant of producer refused (r9 casefold)")
    inst("K5", "ASSET-PACK-REVIEW", src=f"plan.json @{plan_sha}")
    inst("K1", "IMG-FIND", obj="plan_row: a1 plan_row: a2",
         src=f"plan.json @{plan_sha}")
    run(cmd_asset_children, aa, 3,
        "objective with two plan_row tokens refused (r9 exactly one)")
    inst("K1", "IMG-FIND", obj="plan_row: a1", src=f"plan.json @{plan_sha}")
    run(cmd_asset_children, aa, 0, "r9 good asset children after provenance plants")
    # coverage asset_path resolving to plan / registry itself
    plan_d = {"unit": "7", "pdf_sha": "pdfsha1", "assets": [
        {"id": "d1", "medium": "data", "role": "dataset", "cite": "p1.1",
         "producer": "DATA-FIND"}]}
    plan_dp2 = os.path.join(t, "plan_d.json"); json.dump(plan_d, open(plan_dp2, "w"))
    plan_d_sha = hashlib.sha256(open(plan_dp2, "rb").read()).hexdigest()
    reg_d = {"entries": [{"id": "d1", "status": "approved", "unit": "7",
             "pdf_sha": "pdfsha1", "medium": "data", "role": "dataset",
             "asset_path": plan_dp2, "asset_sha256": plan_d_sha}]}
    reg_dp = os.path.join(t, "reg_d.json"); json.dump(reg_d, open(reg_dp, "w"))
    da = {"plan": plan_dp2, "registry": reg_dp, "unit": "7",
          "pdf-sha": "pdfsha1", "plan-sha": plan_d_sha}
    run(cmd_coverage, da, 3, "data row asset is the plan file itself refused (r9)")
    reg_d["entries"][0].update(asset_path=reg_dp, asset_sha256=plan_d_sha)
    json.dump(reg_d, open(reg_dp, "w"))
    run(cmd_coverage, da, 3, "data row asset is the registry file itself refused (r9)")
    dp, ds = asset_file("d1.json")
    reg_d["entries"][0].update(asset_path=dp, asset_sha256=ds)
    json.dump(reg_d, open(reg_dp, "w"))
    run(cmd_coverage, da, 0, "honest data asset accepted (r9)")
    # ---- Noema ASSET-PACK r10 planted cases ----
    run(cmd_asset_children, aa, 0, "r10 good asset children")
    json.dump(reg, open(reg_p, "w")); run(cmd_coverage, ca, 0, "r10 good coverage")
    open(note, "w").write(good_note); run(cmd_asset_note, naa, 0, "r10 good asset note")
    for extra in ("# unit: 70\n", "| unit | 70 |\n", "- [ ] unit: 70\n",
                  "status: FAILED\n", "**result: FAILED**\n",
                  "> result: FAILED\n", "result = FAILED\n",
                  "'result: FAILED'\n", "# instance: OTHER-PACK\n",
                  "plan-sha256: " + "f" * 64 + "\n", "banana: yes\n",
                  "the pack FAILED\n"):
        open(note, "w").write(good_note + extra)
        run(cmd_asset_note, naa, 3, f"asset note {extra.strip()!r} refused (r10 strict)")
    for res in ("FAILED nothing packed", "banana orange grape",
                "not done, never submitted"):
        open(note, "w").write(good_note + f"result: {res}\n")
        run(cmd_asset_note, naa, 3, f"asset note result {res!r} refused (r10)")
    open(note, "w").write(good_note + "result: DONE\n")
    run(cmd_asset_note, naa, 0, "asset note positive result accepted (r10)")
    # discovery: .MD, subdirectory, separator type spellings, reused id
    def pack_file(path, iid="P2", typ="ASSET-PACK", life="RUNNING", extra=""):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        open(path, "w").write(
            f"---\ninstance_id: {iid}\ntype_id: {typ}\nlifecycle: {life}\n"
            f"parent_instance: ''\nscope: {{unit: '7'}}\n{extra}---\n")
    oo = {"type": "ASSET-PACK", "unit": "7", "instance": "P1"}
    pack_file(os.path.join(INST, "P2.MD"))
    run(cmd_one_open, oo, 3, "second pack P2.MD refused (r10 discovery)")
    os.remove(os.path.join(INST, "P2.MD"))
    pack_file(os.path.join(INST, "sub", "P2.md"))
    run(cmd_one_open, oo, 3, "second pack inst/sub/P2.md refused (r10)")
    os.remove(os.path.join(INST, "sub", "P2.md"))
    for typ in ("ASSET.PACK", "ASSET--PACK", "ASSETPACK"):
        pack_file(os.path.join(INST, "P2.md"), typ=typ)
        run(cmd_one_open, oo, 3, f"second pack type_id {typ} refused (r10)")
    pack_file(os.path.join(INST, "P2.md"), iid="P1")
    run(cmd_one_open, oo, 3, "second pack reusing instance_id P1 refused (r10)")
    pack_file(os.path.join(INST, "P2.md"), life="CANCELLED",
              extra="Lifecycle: RUNNING\n")
    run(cmd_one_open, oo, 3, "CANCELLED pack with Lifecycle RUNNING refused (r10)")
    os.remove(os.path.join(INST, "P2.md"))
    run(cmd_one_open, oo, 0, "r10 one-open good after plants")
    # extra BANANA child discovery + negated plan_row + contradictory keys
    pack_file(os.path.join(INST, "K9.MD"), iid="K9", typ="BANANA", life="DONE")
    k9 = open(os.path.join(INST, "K9.MD")).read().replace(
        "parent_instance: ''", "parent_instance: P1")
    open(os.path.join(INST, "K9.MD"), "w").write(k9)
    run(cmd_asset_children, aa, 3, "extra BANANA child K9.MD refused (r10)")
    os.remove(os.path.join(INST, "K9.MD"))
    pack_file(os.path.join(INST, "sub", "K9.md"), iid="K9", typ="BANANA",
              life="DONE")
    k9 = open(os.path.join(INST, "sub", "K9.md")).read().replace(
        "parent_instance: ''", "parent_instance: P1")
    open(os.path.join(INST, "sub", "K9.md"), "w").write(k9)
    run(cmd_asset_children, aa, 3, "extra BANANA child inst/sub/K9.md refused (r10)")
    os.remove(os.path.join(INST, "sub", "K9.md"))
    inst("K1", "IMG-FIND", obj="not plan_row: a1", src=f"plan.json @{plan_sha}")
    run(cmd_asset_children, aa, 3, "objective not plan_row: a1 refused (r10)")
    inst("K1", "IMG-FIND", obj="plan_row: a1", src=f"plan.json @{plan_sha}")
    for extra in ("Lifecycle: FAILED\n", "status: FAILED\n"):
        k1 = open(os.path.join(INST, "K1.md")).read()
        open(os.path.join(INST, "K1.md"), "w").write(
            k1.replace("\n---\n", "\n" + extra + "---\n"))
        run(cmd_asset_children, aa, 3,
            f"child {extra.strip()} beside DONE refused (r10)")
        inst("K1", "IMG-FIND", obj="plan_row: a1", src=f"plan.json @{plan_sha}")
    inst("K5", "ASSET-PACK-REVIEW", src=f"plan.json @{plan_sha}",
         maker="run-\u200bK1")
    run(cmd_asset_children, aa, 3, "review maker zero-width variant refused (r10)")
    inst("K5", "ASSET-PACK-REVIEW", src=f"plan.json @{plan_sha}",
         claimed="worker-\u200bP1")
    run(cmd_asset_children, aa, 3, "review claimed_by zero-width variant refused (r10)")
    inst("K5", "ASSET-PACK-REVIEW", src=f"plan.json @{plan_sha}")
    for life in ("BANANA", "running"):
        inst("P1", "ASSET-PACK", life=life, parent="")
        run(cmd_asset_children, aa, 3, f"parent lifecycle {life} refused (r10)")
    inst("P1", "ASSET-PACK", life="RUNNING", parent="")
    run(cmd_asset_children, aa, 0, "r10 good asset children after plants")
    # coverage exact registry record
    for label, mutate in (
            ("entry approved false", lambda r: r["entries"][0].update(approved=False)),
            ("entry status2 draft", lambda r: r["entries"][0].update(status2="draft")),
            ("banana top-level key", lambda r: r.update(banana=1)),
            ("case-variant duplicate A1", lambda r: r["entries"].append(
                dict(r["entries"][0], id="A1", status="draft"))),
            ("banana entry", lambda r: r["entries"].append({"banana": 1})),
            ("path fallback no asset_path", lambda r: r["entries"][0].update(
                path=r["entries"][0].pop("asset_path"))),
            ("reuse approved for another plan", lambda r:
                r["entries"][2].update(unit="7", pdf_sha="pdfsha1",
                                       reuse_approved_for=["e" * 64]))):
        reg2 = json.loads(json.dumps(reg)); mutate(reg2)
        json.dump(reg2, open(reg_p, "w"))
        run(cmd_coverage, ca, 3, f"coverage {label} refused (r10)")
    json.dump(reg, open(reg_p, "w")); run(cmd_coverage, ca, 0, "r10 good coverage after plants")
    hl = os.path.join(t, "hardlinked-plan.json")
    if os.path.exists(hl):
        os.remove(hl)
    os.link(plan_dp2, hl)
    reg_d["entries"][0].update(asset_path=hl, asset_sha256=plan_d_sha)
    json.dump(reg_d, open(reg_dp, "w"))
    run(cmd_coverage, da, 3, "data asset hardlinked to plan file refused (r10)")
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
