#!/usr/bin/env python3
"""commit_check.py — refuse a job commit that breaks its type's git_schema (Hadi 2026-12-15 02:42/02:53).

Runs in the commit queue (jobcommit/pusher), never as a git hook (hooks are bypassable; Noema 02:53).
The pusher batches many jobs into one git commit (BATCH-LEDGER), so this runs once PER QUEUE ENTRY (one job step),
before enqueue; the ledger entry stays the per-job attribution.
Video-agnostic: reads the schema from TEMPLATE.md (default) merged with the type file's git_schema overrides.

Input (one commit):
  --files f1,f2,...          every path in the commit (relative to plans/)
  --message-file M           commit message (subject + trailers "Key: value")
  --before-dir D --after-dir D   trees before/after (job file + JSON targets are read from them)
  --now ISO                  QUEUE RECEIPT time (default: now, UTC). Never the commit author date (Noema guard 3).
  --mode warn|refuse         warn = print, exit 0 (first version on planning commits until a round passes clean; Noema 03:01)
                             refuse = exit 1. Commits that touch no job_instances file are always warn-only.
Exit 0 = PASS, 1 = REFUSED (one line per reason), 2 = usage.

Commit kind = the job file's lifecycle move (before -> after):
  CLAIMABLE->CLAIMED claim · ->BLOCKED blocked · RUNNING->RUNNING checkpoint · ->SUBMITTED submit ·
  ->DONE|REJECTED review · ->KILLED killed · KILLED|ESCALATED->CLAIMABLE reactivate · ->INVALIDATED invalidate · ->CONDENSED condense
Also refused: a target file of a live (CLAIMED/RUNNING) instance edited without its job file (orphan edit).
"""
import sys, os, re, json, argparse, datetime as dt, tempfile, shutil
import yaml
sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
import jobs  # _ptrs, _inside, read, OK_NEXT

TYPES = os.environ.get("JOBS_TYPES_DIR", "plans/job_types")
INST_PREFIX = os.environ.get("JOBS_INST_REL", "job_instances/")
INBOX_RX = re.compile(r"^hq/(inbox_ravi|inbox_noema|team_ravi|team_noema)/")
RESP_RX = re.compile(r"^job_types/_reviews/[A-Z0-9]+(?:-[A-Z0-9]+)+-(ravi|noema)-resp\d+\.md$")
RESP_MOVE = re.compile(r"^r\d+-\d+:\s*(major|minor)\s+L([1-5])xI([1-5])=(\d+)\s+why:\s*(\S+(?:\s+\S+){2,})", re.M)

def _resp_gate_valid(text):
    """A resp whose every assessment line is gate-valid (arithmetic, bar, why).
    r-865: valid owner scores are create-only — wake1923/queueR70 overwrote
    each other's resp files with different scores and the dispute record
    moved under the reviewer. A gate-INVALID resp (e.g. minor scored 9)
    never counted in dispute_state, so correcting it once is allowed."""
    moves = re.findall(r"^r\d+-\d+:\s*(major|minor)\b.*$", text, re.M)
    if not moves: return False
    for kind, l, i, s, _why in RESP_MOVE.findall(text):
        if int(l) * int(i) != int(s): return False
        if kind == "major" and int(s) < 9: return False
        if kind == "minor" and int(s) >= 9: return False
    return len(RESP_MOVE.findall(text)) == len(moves)

def kind_of(a, b):
    if b == "CLAIMED" and a == "CLAIMABLE": return "claim"
    if b == "BLOCKED": return "blocked"
    if a == b == "RUNNING": return "checkpoint"
    if b == "SUBMITTED": return "submit"
    if b in ("DONE", "REJECTED"): return "review"
    if b == "KILLED": return "killed"
    if b == "CLAIMABLE" and a in ("KILLED", "ESCALATED", "BLOCKED"): return "reactivate"
    if b == "INVALIDATED": return "invalidate"
    if b == "CONDENSED": return "condense"
    return "other"

def fm_of(path):
    if not os.path.exists(path): return {}
    return jobs.read(path)[0]

def schema_for(type_id, types_dir=TYPES):
    base = fm_of(os.path.join(types_dir, "TEMPLATE.md")).get("git_schema") or {}
    layers, tfm = [], {}
    for g in sorted(os.listdir(types_dir)):
        p = os.path.join(types_dir, g, type_id + ".md")
        if os.path.isfile(p):
            gp = os.path.join(types_dir, g, "_GROUP.md")
            if not os.path.isfile(gp): gp = os.path.join(types_dir, "groups", g + ".md")   # Noema layout groups/<group>.md
            if os.path.isfile(gp): gfm = fm_of(gp); layers.append(gfm.get("git_schema") or gfm.get("git_schema_override") or {})
            tfm = fm_of(p); layers.append(tfm.get("git_schema") or tfm.get("git_schema_override") or {})
    out = {k: dict(v) if isinstance(v, dict) else v for k, v in base.items()}
    for ov in layers:
        for k, v in ov.items():
            if isinstance(v, dict) and isinstance(out.get(k), dict): out[k].update(v)
            else: out[k] = v
    if tfm.get("hadi_verdict"):
        out.setdefault("review", {}); out["review"] = dict(out["review"]); out["review"]["trailers_add"] = list(out["review"].get("trailers_add", [])) + ["Hadi-Ref"]
    return out

def shape_changes(a, b, base=""):
    """pointers where a value changed JSON type (str->object, list->str...) — break attempt 6 (Noema n-1642)"""
    if isinstance(a, dict) and isinstance(b, dict):
        for k in set(a) & set(b): yield from shape_changes(a[k], b[k], f"{base}/{k}")
    elif isinstance(a, list) and isinstance(b, list):
        for i in range(min(len(a), len(b))): yield from shape_changes(a[i], b[i], f"{base}/{i}")
    elif type(a) is not type(b) and not (isinstance(a, (int, float)) and isinstance(b, (int, float))):
        yield base or "/"

def trailers(msg):
    return {m.group(1): m.group(2).strip() for m in re.finditer(r"^([A-Z][A-Za-z-]+): (.*)$", msg, re.M)}

def held_minutes(fm):
    return float(fm.get("held_minutes") or 0)

POST_CLAIM = {"CLAIMED", "RUNNING", "BLOCKED", "SUBMITTED", "SEALED", "IN_REVIEW", "DONE", "LANDED", "REJECTED"}
IDENTITY = ["type_id", "type_version", "instance_id", "claimed_by", "claimed_at", "objective", "source", "scope",
            "target_files", "target_paths", "may_create_paths", "deliverables", "depends_on_instances", "conditional_targets", "parent_instance", "redo_of"]

def check(files, msg, before, after, now, types_dir=TYPES):
    errs = []; files = set(files); tr = trailers(msg)
    jobfiles = [f for f in files if f.startswith(INST_PREFIX) and f.endswith(".md")]
    # orphan edits: a target of a live instance changed with no job file in the commit
    live_targets = {}
    inst_dir = os.path.join(before, INST_PREFIX)
    if os.path.isdir(inst_dir):
        for n in os.listdir(inst_dir):
            fm = fm_of(os.path.join(inst_dir, n))
            if fm.get("lifecycle") in ("CLAIMED", "RUNNING"):
                for t in fm.get("target_files") or []: live_targets[t] = INST_PREFIX + n
    for f in files:
        if f in live_targets and live_targets[f] not in files:
            errs.append(f"orphan_target_edit: {f} belongs to {live_targets[f]}, which is not in this commit")
    # r-865 resp create-only: a landed valid owner assessment never changes
    # or disappears in a later commit; a new assessment is a new resp round.
    for f in sorted(files):
        if not RESP_RX.match(f): continue
        bp, ap = os.path.join(before, f), os.path.join(after, f)
        if not os.path.exists(bp): continue
        before_text = open(bp, encoding="utf-8", errors="replace").read()
        if not os.path.exists(ap):
            errs.append(f"resp_create_only: {f} deleted (owner scores are create-only, r-865)")
        elif open(ap, encoding="utf-8", errors="replace").read() != before_text and _resp_gate_valid(before_text):
            errs.append(f"resp_create_only: {f} rewritten (valid owner scores are create-only, r-865; file a new resp round)")
    if len(jobfiles) > 1 and not any("INVALIDATED" == fm_of(os.path.join(after, j)).get("lifecycle") for j in jobfiles):
        errs.append(f"more than one job file in one commit: {sorted(jobfiles)}")
    for jf in jobfiles:
        a, b = fm_of(os.path.join(before, jf)), fm_of(os.path.join(after, jf))
        sa, sb = a.get("lifecycle", ""), b.get("lifecycle", "")
        if sa and sb != sa and sb not in jobs.OK_NEXT.get(sa, set()):
            errs.append(f"illegal_status_jump: {sa}->{sb}"); continue
        # IDENTITY FREEZE (Noema 03:20 attacks 7-9): after claim a job's identity and contract never change.
        # Shrinking targets, swapping claimer, swapping to a weaker type = refused. Changing them = KILLED -> reactivate or a new -R instance.
        if sa in POST_CLAIM:
            for fld in IDENTITY:
                if fld in a and a.get(fld) != b.get(fld):
                    errs.append(f"identity_changed_after_claim: {fld} {a.get(fld)!r} -> {b.get(fld)!r}")
        elif sa == "CLAIMABLE":   # the claim commit may only add claimed_by/claimed_at; the minted contract is fixed
            for fld in IDENTITY:
                if fld not in ("claimed_by", "claimed_at") and fld in a and a.get(fld) != b.get(fld):
                    errs.append(f"identity_changed_at_claim: {fld}")
        if sa in POST_CLAIM:
            if a.get("maker_run") and a.get("maker_run") != b.get("maker_run"):
                errs.append("identity_changed_after_claim: maker_run")
        # Noema ASSET-RELINK r9: BLOCKED->HELD is kind "other", so the
        # trailer-vs-lifecycle check below was skipped and a HELD job file
        # sealed with a Lifecycle: SUBMITTED trailer exited 0. The trailer
        # binds for every kind, and landing HELD from BLOCKED (the HELD
        # seal path; RUNNING->HELD is an illegal jump) requires the HELD
        # trailer itself, never a SUBMITTED one.
        if tr.get("Lifecycle") and sb and tr["Lifecycle"] != sb:
            errs.append(f"trailer Lifecycle {tr['Lifecycle']} != job file {sb}")
        if sa == "BLOCKED" and sb == "HELD" and tr.get("Lifecycle") != "HELD":
            errs.append("held seal: BLOCKED->HELD requires trailer Lifecycle: HELD")
        # Rule 40/41 shared with batch_gate (n-3203 phantom submit,
        # n-3204 REG47 skill pin): these bind regardless of git_schema
        # kind -- the submit target check below only ran when a schema
        # existed for the kind, and DONE never checked targets at all,
        # so REG20-ravi sealed SUBMITTED over 404 draft/briefs/submit.
        if sb in ("SUBMITTED", "DONE") and sa != sb:
            cond = {c.get("path") for c in b.get("conditional_targets") or []
                    if isinstance(c, dict)}
            # A-474/A-1531: mirror pusher._seal_conditional_drops (see
            # batch_gate.target_existence_errs) -- counted-empty overlay
            # spec/record and draft_brief mask are conditional targets.
            if b.get("counted_overlays") == []:
                cond |= {b.get(k) for k in ("overlay_spec_file",
                                             "overlay_record_file")}
                cond |= {t for t in b.get("target_files") or []
                         if isinstance(t, str) and t.rsplit("/", 1)[-1]
                         in ("overlay-spec.json", "overlay-record.json")}
            if b.get("ref_kind") == "draft_brief":
                cond.add(b.get("overlay_mask_file"))
            named = [t for t in b.get("target_files") or []
                     if isinstance(t, str) and t not in cond]
            if isinstance(b.get("seal_output"), str) \
                    and b["seal_output"].startswith(("plans/", "section-zero/")) \
                    and b["seal_output"] not in named \
                    and b["seal_output"] not in cond:
                named.append(b["seal_output"])
            for t in named:
                rel = t[len("plans/"):] if t.startswith("plans/") else t
                if t in files or rel in files:
                    continue
                if os.path.exists(os.path.join(after, t)) \
                        or os.path.exists(os.path.join(after, rel)):
                    continue
                errs.append(f"phantom submit (rule 40): {jf} -> {sb} but "
                            f"target {t} absent from commit and after "
                            f"tree (land the real output or do not seal)")
        if sb == "CLAIMABLE" and sa != "CLAIMABLE":
            pin = str(b.get("skill_sha") or "").strip().strip("'\"")
            m = re.search(r"-(ravi|noema)-", jf)
            if pin in ("", "-") and m:
                pair = (jf[:m.start()] + "-"
                        + ("noema" if m.group(1) == "ravi" else "ravi")
                        + "-" + jf[m.end():])
                for cand in (pair, os.path.join("plans", pair)):
                    pfm = fm_of(os.path.join(after, cand))
                    ppin = str(pfm.get("skill_sha") or "").strip().strip("'\"")
                    if ppin and ppin != "-":
                        errs.append(f"CLAIMABLE skill pin missing (rule 41): "
                                    f"{jf} skill_sha empty/'-' while pair "
                                    f"{pair} carries {ppin[:12]} (pin both "
                                    f"copies at mint, D19)")
                        break
        k = kind_of(sa, sb); sch = schema_for(b.get("type_id", ""), types_dir).get(k) or {}
        if k == "other" or not sch: continue
        targets = set(b.get("target_files") or [])
        # outcome-conditional targets (PDF-FINAL100 r6): instance declares
        # conditional_targets [{path, evidence_file, present_if_regex, absent_if_regex}];
        # the seal's newly added evidence lines decide: present outcome -> path must
        # be in the commit; absent outcome -> path must NOT be touched (REJECT seal
        # seals with pack/MANIFEST/changelog untouched); neither/both -> refuse.
        cond_absent = set()
        if k == "submit":
            for ct in b.get("conditional_targets") or []:
                if not isinstance(ct, dict) or not ct.get("path") or not ct.get("evidence_file"):
                    errs.append(f"submit: malformed conditional_target {ct!r}"); continue
                path = ct["path"]
                if path not in targets:
                    errs.append(f"submit: conditional target {path} not in target_files"); continue
                ev_b = open(os.path.join(before, ct["evidence_file"])).read().splitlines() if os.path.exists(os.path.join(before, ct["evidence_file"])) else []
                ev_a = open(os.path.join(after, ct["evidence_file"])).read().splitlines() if os.path.exists(os.path.join(after, ct["evidence_file"])) else []
                new_lines = [ln for ln in ev_a if ln not in ev_b]
                present = any(re.search(ct.get("present_if_regex") or "(?!)", ln) for ln in new_lines)
                absent = any(re.search(ct.get("absent_if_regex") or "(?!)", ln) for ln in new_lines)
                if present == absent:
                    errs.append(f"submit: conditional target {path} outcome unproven in {ct['evidence_file']} (present={present} absent={absent})")
                elif absent:
                    cond_absent.add(path)
                    if path in files:
                        errs.append(f"submit: conditional target {path} touched on absent outcome (must stay untouched)")
                elif path not in files:
                    errs.append(f"submit: conditional target {path} missing on present outcome")
        want = set()
        for c in sch.get("commits", []):
            if c == "job_file": want.add(jf)
            elif c == "target_files": want |= (targets - cond_absent)
        inbox = [f for f in files if INBOX_RX.match(f)]
        for f in inbox:
            if os.path.exists(os.path.join(before, f)): errs.append(f"{k}: inbox note {f} already existed (reused note; create-only)")
            elif not os.path.exists(os.path.join(after, f)): errs.append(f"{k}: inbox note {f} not in the commit tree")
            elif b.get("instance_id") and b["instance_id"] not in open(os.path.join(after, f)).read(): errs.append(f"{k}: inbox note {f} does not name {b['instance_id']}")
        if k == "submit":
            for t in targets - cond_absent:
                if not os.path.exists(os.path.join(after, t)): errs.append(f"submit: target {t} missing after commit (renamed or deleted, not edited)")
        if "inbox_file" in sch.get("commits", []) and not inbox: errs.append(f"{k}: missing inbox_file (HQ/inbox note must land in the same commit)")
        for f in want - files: errs.append(f"{k}: missing {f}")
        allowed = want | set(inbox) | ({f for f in files if f.startswith("job_types/") or f.startswith("hq/LESSONS")} if k == "condense" else set())
        if k == "review" and b.get("lifecycle") == "REJECTED": allowed |= {f for f in files if f.startswith(INST_PREFIX)}
        for f in files - allowed: errs.append(f"{k}: extra file {f}")
        if k == "killed" and files & targets: errs.append("killed: partial target work may never be committed")
        for t in sch.get("trailers", []) + sch.get("trailers_add", []):
            if t not in tr: errs.append(f"{k}: missing trailer {t}")
        for r in sch.get("requires", []):
            if r == "may_create_paths": continue
            if not b.get(r): errs.append(f"{k}: job file field {r} empty")
        if k == "claim" and b.get("claimed_at"):
            skew = abs((now - jobs.parse_t(b["claimed_at"])).total_seconds())
            if skew > 120: errs.append(f"claim: claimed_at {b['claimed_at']} is {int(skew)}s from queue receipt time (stamp from the queue, never a hand date)")
        if k == "review" and b.get("reviewed_by") and b.get("reviewed_by") == b.get("claimed_by"):
            errs.append("review: reviewer is the maker")
        if k == "submit":
            if not tr.get("Run-Id"): errs.append("submit: missing trailer Run-Id (maker's runtime run id)")
            elif b.get("maker_run") != tr["Run-Id"]: errs.append("submit: job field maker_run must equal trailer Run-Id")
        if k == "review":
            if not tr.get("Run-Id"): errs.append("review: missing trailer Run-Id")
            elif tr["Run-Id"] == b.get("maker_run"): errs.append("review: reviewer Run-Id is the maker's run (same worker under another lane name)")
        ha, hb = float(a.get("held_minutes") or 0), float(b.get("held_minutes") or 0)
        if hb != ha:
            if sa not in ("BLOCKED", "HELD") or not a.get("held_since"):
                errs.append(f"{k}: held_minutes changed {ha}->{hb} outside a commit leaving BLOCKED/HELD")
            else:
                real = (now - jobs.parse_t(a["held_since"])).total_seconds() / 60
                if abs((hb - ha) - real) > 2: errs.append(f"{k}: held_minutes +{hb-ha:.1f} != queue-measured hold {real:.1f} (inflated hold)")
        if k == "submit":
            if b.get("claimed_at"):
                mins = round((now - jobs.parse_t(b["claimed_at"])).total_seconds() / 60 - held_minutes(b), 1)
                got = tr.get("Own-Minutes")
                if got is not None and abs(float(got) - mins) > 1.0:
                    errs.append(f"submit: Own-Minutes {got} != computed {mins} (claim->submit minus held)")
            allowed_p = list(b.get("target_paths") or []); create = list(b.get("may_create_paths") or [])
            for f in targets & files:
                if not f.endswith(".json"): continue
                bp, ap = os.path.join(before, f), os.path.join(after, f)
                ja = json.load(open(bp)) if os.path.exists(bp) else {}
                jb = json.load(open(ap)) if os.path.exists(ap) else {}
                for ptr in shape_changes(ja, jb):
                    if not jobs._inside(ptr, create): errs.append(f"submit: {f}{ptr} JSON type/shape changed outside may_create_paths")
                for ptr, kd in jobs._ptrs(ja, jb):
                    if kd == "change" and not jobs._inside(ptr, allowed_p + create): errs.append(f"submit: {f}{ptr} outside target_paths")
                    if kd in ("add", "remove") and not jobs._inside(ptr, create): errs.append(f"submit: {f}{ptr} key {kd} outside may_create_paths")
    return errs

def selftest():
    td = tempfile.mkdtemp(); ok = 0
    try:
        T = os.path.join(td, "types"); os.makedirs(os.path.join(T, "json"))
        tpl = {"git_schema": yaml.safe_load(open(os.path.join(os.path.dirname(os.path.realpath(__file__)), "../../job_types/TEMPLATE.md")).read().split("---")[1])["git_schema"]}
        open(os.path.join(T, "TEMPLATE.md"), "w").write("---\n" + yaml.safe_dump(tpl) + "---\n")
        open(os.path.join(T, "json", "T-FILL.md"), "w").write("---\ntype_id: T-FILL\ngit_schema: {submit: {trailers_add: [Source-Sha]}}\n---\n")
        B, A = os.path.join(td, "b"), os.path.join(td, "a")
        def job(d, **kw):
            fm = {"type_id": "T-FILL", "instance_id": "J1", "maker_run": "run-maker", "target_files": ["u.json"], "target_paths": ["/beats/0/text"], "claimed_by": "w1", "claimed_at": "2026-12-15T07:00:00+00:00"}; fm.update(kw)
            os.makedirs(os.path.join(d, "job_instances"), exist_ok=True)
            open(os.path.join(d, "job_instances/J1.md"), "w").write("---\n" + yaml.safe_dump(fm) + "---\n")
        def tree(state_b, state_a, ub, ua, **kw):
            shutil.rmtree(B, True); shutil.rmtree(A, True)
            job(B, lifecycle=state_b); job(A, lifecycle=state_a, **kw)
            json.dump(ub, open(os.path.join(B, "u.json"), "w")); json.dump(ua, open(os.path.join(A, "u.json"), "w"))
            os.makedirs(os.path.join(A, "hq/inbox_ravi")); open(os.path.join(A, "hq/inbox_ravi/J1-submit.md"), "w").write("J1 note")
        now = dt.datetime(2026, 12, 15, 7, 8, tzinfo=dt.timezone.utc)
        good0 = "J1 fill\n\nJob-Type: T-FILL@v1\nInstance: J1\nLifecycle: SUBMITTED\nFilm-Delta: text\nSystem-Delta: none\nSeal-Output: u.json\nOwn-Minutes: 8\nSchema-Version: 1\nSource-Sha: abc\nRun-Id: run-maker\n"
        good = good0
        u0 = {"beats": [{"text": ""}]}; u1 = {"beats": [{"text": "hi"}]}
        tree("RUNNING", "SUBMITTED", u0, u1)
        F = ["job_instances/J1.md", "u.json", "hq/inbox_ravi/J1-submit.md"]
        e = check(F, good, B, A, now, T); assert e == [], e; ok += 1
        assert any("inbox_file" in x for x in check(F[:2], good, B, A, now, T)); ok += 1           # missing HQ note
        assert any("missing u.json" in x for x in check([F[0], F[2]], good, B, A, now, T)); ok += 1  # target missing
        assert any("extra file" in x for x in check(F + ["other.md"], good, B, A, now, T)); ok += 1
        assert any("Own-Minutes" in x for x in check(F, good.replace("Own-Minutes: 8", "Own-Minutes: 2"), B, A, now, T)); ok += 1
        assert any("Source-Sha" in x for x in check(F, good.replace("Source-Sha: abc\n", ""), B, A, now, T)); ok += 1  # type override
        tree("RUNNING", "SUBMITTED", u0, {"beats": [{"text": "hi", "x": 1}]})
        assert any("key add" in x for x in check(F, good, B, A, now, T)); ok += 1
        tree("CLAIMABLE", "SUBMITTED", u0, u1)
        assert any("illegal_status_jump" in x for x in check(F, good, B, A, now, T)); ok += 1
        tree("RUNNING", "RUNNING", u0, u1)
        assert any("orphan_target_edit" in x for x in check(["u.json"], "x", B, A, now, T)); ok += 1
        tree("RUNNING", "KILLED", u0, u1)
        assert any("partial target" in x for x in check(["job_instances/J1.md", "u.json"], "Job-Type: T\nInstance: J1\nLifecycle: KILLED\nKill-Step: 2\n", B, A, now, T)); ok += 1
        tree("CLAIMABLE", "CLAIMED", u0, u0)
        assert any("queue receipt" in x for x in check(["job_instances/J1.md"], "Job-Type: T\nInstance: J1\nLifecycle: CLAIMED\n", B, A, now, T)); ok += 1  # hand-dated claim
        assert check(["plans_file.md"], "x", B, A, now, T) == []; ok += 1  # planning commit, no live target: untouched
        open(os.path.join(T, "json", "_GROUP.md"), "w").write("---\ngit_schema: {submit: {trailers_add: [Unit]}}\n---\n")
        open(os.path.join(T, "json", "T-STAMP.md"), "w").write("---\ntype_id: T-STAMP\nhadi_verdict: true\ngit_schema_override: {}\n---\n")
        assert "Unit" in schema_for("T-STAMP", T)["submit"].get("trailers_add", []); ok += 1          # group layer merges
        assert "Hadi-Ref" in schema_for("T-STAMP", T)["review"]["trailers_add"]; ok += 1             # G4 Hadi verdict
        # Noema n-1642 break attempts
        good2 = good + "Run-Id: run-maker\n"
        tree("RUNNING", "SUBMITTED", u0, u1, maker_run="run-maker")
        open(os.path.join(A, "hq_note.md"), "w")  # placeholder
        os.makedirs(os.path.join(A, "hq/inbox_ravi"), exist_ok=True); open(os.path.join(A, "hq/inbox_ravi/J1-submit.md"), "w").write("J1 submitted")
        assert check(F, good2, B, A, now, T) == [], check(F, good2, B, A, now, T); ok += 1
        os.remove(os.path.join(A, "u.json"))
        assert any("renamed or deleted" in x for x in check(F, good2, B, A, now, T)); ok += 1          # 1 renamed target
        json.dump(u1, open(os.path.join(A, "u.json"), "w"))
        os.makedirs(os.path.join(B, "hq/inbox_ravi"), exist_ok=True); open(os.path.join(B, "hq/inbox_ravi/J1-submit.md"), "w").write("old")
        assert any("reused note" in x for x in check(F, good2, B, A, now, T)); ok += 1                # 2 reused inbox note
        os.remove(os.path.join(B, "hq/inbox_ravi/J1-submit.md"))
        tree("CLAIMABLE", "SUBMITTED", u0, u1, maker_run="run-maker")
        assert any("illegal_status_jump" in x for x in check(F, good2, B, A, now, T)); ok += 1         # 3 claim+submit one commit
        tree("SUBMITTED", "DONE", u1, u1, maker_run="run-maker", reviewed_by="reviews-0305")
        rv = "J1 review\n\nJob-Type: T\nInstance: J1\nLifecycle: DONE\nSeal-Review: yes\nEvidence: e\nRun-Id: run-maker\n"
        os.makedirs(os.path.join(A, "hq/inbox_ravi"), exist_ok=True); open(os.path.join(A, "hq/inbox_ravi/J1-review.md"), "w").write("J1 reviewed")
        # SUBMITTED->DONE is not a legal jump (must pass IN_REVIEW) — use IN_REVIEW->DONE
        tree("IN_REVIEW", "DONE", u1, u1, maker_run="run-maker", reviewed_by="reviews-0305")
        os.makedirs(os.path.join(A, "hq/inbox_ravi"), exist_ok=True); open(os.path.join(A, "hq/inbox_ravi/J1-review.md"), "w").write("J1 reviewed")
        assert any("maker's run" in x for x in check(["job_instances/J1.md", "hq/inbox_ravi/J1-review.md"], rv, B, A, now, T)); ok += 1  # 4 maker other lane
        tree("RUNNING", "SUBMITTED", u0, u1, maker_run="run-maker", held_minutes=6)
        open(os.path.join(A, "hq/inbox_ravi/J1-submit.md") if os.path.isdir(os.path.join(A, "hq/inbox_ravi")) else os.path.join(A, "x"), "w")
        os.makedirs(os.path.join(A, "hq/inbox_ravi"), exist_ok=True); open(os.path.join(A, "hq/inbox_ravi/J1-submit.md"), "w").write("J1")
        assert any("held_minutes changed" in x for x in check(F, good2.replace("Own-Minutes: 8", "Own-Minutes: 2"), B, A, now, T)); ok += 1  # 5 inflated hold
        tree("RUNNING", "SUBMITTED", u0, {"beats": [{"text": {"en": "hi"}}]}, maker_run="run-maker")
        os.makedirs(os.path.join(A, "hq/inbox_ravi"), exist_ok=True); open(os.path.join(A, "hq/inbox_ravi/J1-submit.md"), "w").write("J1")
        assert any("shape changed" in x for x in check(F, good2, B, A, now, T)); ok += 1                # 6 key shape
        # Noema 03:20 attacks 7-9: identity freeze
        tree("RUNNING", "SUBMITTED", u0, u1, target_files=[])
        assert any("identity_changed_after_claim: target_files" in x for x in check(F, good, B, A, now, T)); ok += 1   # 7 shrink targets
        tree("RUNNING", "SUBMITTED", u0, u1, claimed_by="w2")
        assert any("identity_changed_after_claim: claimed_by" in x for x in check(F, good, B, A, now, T)); ok += 1     # 8 swap claimer
        tree("RUNNING", "SUBMITTED", u0, u1, type_id="T-WEAK")
        assert any("identity_changed_after_claim: type_id" in x for x in check(F, good, B, A, now, T)); ok += 1        # 9 weaker type
        tree("RUNNING", "SUBMITTED", u0, u1)
        assert check(F, good, B, A, now, T) == []; ok += 1                                                              # honest submit still passes

        # PDF-FINAL100 r6: outcome-conditional target (REJECT seals, pack untouched)
        ct = [{"path": "pack.pdf", "evidence_file": "STAMPS.md",
               "present_if_regex": r"\\| 100 \\| FINAL", "absent_if_regex": r"\\| 100 \\| REJECT"}]
        def cond_tree(verdict, with_pack):
            shutil.rmtree(B, True); shutil.rmtree(A, True)
            for d, lc, row in ((B, "RUNNING", "| 80 | STAMP |"), (A, "SUBMITTED", f"| 80 | STAMP |\n| 100 | {verdict} |")):
                os.makedirs(os.path.join(d, "job_instances"), exist_ok=True)
                fm = {"type_id": "T-FILL", "instance_id": "J1", "maker_run": "run-maker",
                      "target_files": ["STAMPS.md", "pack.pdf"], "target_paths": [],
                      "conditional_targets": ct, "claimed_by": "w1",
                      "claimed_at": "2026-12-15T07:00:00+00:00", "lifecycle": lc}
                open(os.path.join(d, "job_instances/J1.md"), "w").write("---\n" + yaml.safe_dump(fm) + "---\n")
                open(os.path.join(d, "STAMPS.md"), "w").write(row + "\n")
            os.makedirs(os.path.join(A, "hq/inbox_ravi"), exist_ok=True)
            open(os.path.join(A, "hq/inbox_ravi/J1-submit.md"), "w").write("J1 note")
            if with_pack: open(os.path.join(A, "pack.pdf"), "w").write("pdf")
        CF = ["job_instances/J1.md", "STAMPS.md", "hq/inbox_ravi/J1-submit.md"]
        cond_tree("REJECT", False)
        assert check(CF, good, B, A, now, T) == [], check(CF, good, B, A, now, T); ok += 1  # REJECT seals pack-absent
        cond_tree("FINAL", False)
        assert any("conditional target pack.pdf missing" in x for x in check(CF, good, B, A, now, T)); ok += 1
        cond_tree("REJECT", True)
        assert any("touched on absent outcome" in x for x in check(CF + ["pack.pdf"], good, B, A, now, T)); ok += 1
        cond_tree("FINAL", True)
        assert check(CF + ["pack.pdf"], good, B, A, now, T) == [], check(CF + ["pack.pdf"], good, B, A, now, T); ok += 1
        # Noema ASSET-RELINK r9: HELD seal trailer binding (kind "other")
        tree("BLOCKED", "HELD", u0, u0, held_on="check_all: unit-02")
        held_msg = "J1 held\n\nJob-Type: T-FILL@v1\nInstance: J1\nLifecycle: HELD\nHeld-On: check_all: unit-02\n"
        assert check(["job_instances/J1.md"], held_msg, B, A, now, T) == [], check(["job_instances/J1.md"], held_msg, B, A, now, T); ok += 1  # BLOCKED->HELD + HELD trailer passes
        assert any("trailer Lifecycle SUBMITTED != job file HELD" in x for x in check(["job_instances/J1.md"], held_msg.replace("Lifecycle: HELD", "Lifecycle: SUBMITTED"), B, A, now, T)); ok += 1  # planted (r9): HELD file, SUBMITTED trailer refused
        assert any("requires trailer Lifecycle: HELD" in x for x in check(["job_instances/J1.md"], "J1 held\n", B, A, now, T)); ok += 1  # planted (r9): HELD seal without trailer refused
        tree("RUNNING", "HELD", u0, u0, held_on="check_all: unit-02")
        assert any("illegal_status_jump: RUNNING->HELD" in x for x in check(["job_instances/J1.md"], held_msg, B, A, now, T)); ok += 1  # RUNNING->HELD illegal, must pass BLOCKED
        # r-865 resp create-only plants
        rd = "job_types/_reviews/T-FILL-noema-resp1.md"
        for d in (B, A): os.makedirs(os.path.join(d, "job_types/_reviews"), exist_ok=True)
        valid = "# resp\nr1-1: minor L2xI3=6 why: needs a forged mint to reach\n"
        open(os.path.join(B, rd), "w").write(valid)
        open(os.path.join(A, rd), "w").write(valid.replace("L2xI3=6", "L3xI4=12").replace("minor", "major"))
        assert any("resp_create_only" in x for x in check([rd], "x", B, A, now, T)); ok += 1  # valid score rewritten refused
        open(os.path.join(A, rd), "w").write(valid)
        assert check([rd], "x", B, A, now, T) == []; ok += 1  # unchanged resp passes
        invalid = "# resp\nr1-1: minor L3xI3=9 why: scored at the bar but parked\n"
        open(os.path.join(B, rd), "w").write(invalid)
        open(os.path.join(A, rd), "w").write(invalid.replace("minor", "major"))
        assert check([rd], "x", B, A, now, T) == []; ok += 1  # gate-invalid resp may be corrected once
        os.remove(os.path.join(A, rd))
        assert any("resp_create_only" in x for x in check([rd], "x", B, A, now, T)); ok += 1  # deletion refused
        # Rules 40/41 (n-3203/n-3204): phantom submit + CLAIMABLE pin.
        # REG20-ravi shape: instance .md only, named targets absent.
        def raw_job(d, name, fm):
            os.makedirs(os.path.join(d, "job_instances"), exist_ok=True)
            open(os.path.join(d, "job_instances", name), "w").write(
                "---\n" + yaml.safe_dump(fm) + "---\n")
        shutil.rmtree(B, True); shutil.rmtree(A, True)
        _reg = {"type_id": "PDF-SEG-DRAFT",
                "instance_id": "PDF-SEG-DRAFT-U6S4-ravi-REG20",
                "target_files": ["plans/job_instances/PDF-SEG-DRAFT-U6S4-ravi-REG20/draft.json",
                                 "plans/job_instances/PDF-SEG-DRAFT-U6S4-ravi-REG20.files/submit.md"],
                "seal_output": "plans/job_instances/PDF-SEG-DRAFT-U6S4-ravi-REG20/draft.json"}
        raw_job(B, "PDF-SEG-DRAFT-U6S4-ravi-REG20.md", {**_reg, "lifecycle": "RUNNING"})
        raw_job(A, "PDF-SEG-DRAFT-U6S4-ravi-REG20.md", {**_reg, "lifecycle": "SUBMITTED"})
        _jf = "job_instances/PDF-SEG-DRAFT-U6S4-ravi-REG20.md"
        assert any("phantom submit (rule 40)" in x and "draft.json" in x
                   for x in check([_jf], "x", B, A, now, T)); ok += 1
        raw_job(B, "PDF-SEG-DRAFT-U6S4-ravi-REG20.md", {**_reg, "lifecycle": "IN_REVIEW"})
        raw_job(A, "PDF-SEG-DRAFT-U6S4-ravi-REG20.md", {**_reg, "lifecycle": "DONE"})
        assert any("phantom submit (rule 40)" in x
                   for x in check([_jf], "x", B, A, now, T)); ok += 1  # DONE over 404
        os.makedirs(os.path.join(A, "job_instances/PDF-SEG-DRAFT-U6S4-ravi-REG20"), exist_ok=True)
        os.makedirs(os.path.join(A, "job_instances/PDF-SEG-DRAFT-U6S4-ravi-REG20.files"), exist_ok=True)
        open(os.path.join(A, "job_instances/PDF-SEG-DRAFT-U6S4-ravi-REG20/draft.json"), "w").write("{}")
        open(os.path.join(A, "job_instances/PDF-SEG-DRAFT-U6S4-ravi-REG20.files/submit.md"), "w").write("result: x")
        assert not any("rule 40" in x for x in check([_jf], "x", B, A, now, T)); ok += 1
        # A-474/A-1531 plant: counted-empty panel image, overlay
        # spec/record + draft mask absent -> no rule 40; counted
        # non-empty -> still refused.
        shutil.rmtree(B, True); shutil.rmtree(A, True)
        _co = {"type_id": "PDF-PANEL-IMAGE", "ref_kind": "draft_brief",
               "counted_overlays": [],
               "overlay_spec_file": "plans/job_instances/PI/overlay-spec.json",
               "overlay_record_file": "plans/job_instances/PI/overlay-record.json",
               "overlay_mask_file": "plans/job_instances/PI/P6-mask.png",
               "target_files": ["plans/job_instances/PI/P6.png",
                                "plans/job_instances/PI/P6-mask.png",
                                "plans/job_instances/PI/overlay-spec.json",
                                "plans/job_instances/PI/overlay-record.json"],
               "seal_output": "plans/job_instances/PI/P6.png"}
        os.makedirs(os.path.join(A, "job_instances/PI"), exist_ok=True)
        open(os.path.join(A, "job_instances/PI/P6.png"), "wb").write(b"x")
        raw_job(B, "PI.md", {**_co, "lifecycle": "RUNNING"})
        raw_job(A, "PI.md", {**_co, "lifecycle": "SUBMITTED"})
        assert not any("rule 40" in x
                       for x in check(["job_instances/PI.md"], "x", B, A, now, T)); ok += 1
        raw_job(A, "PI.md", {**_co, "lifecycle": "SUBMITTED",
                             "counted_overlays": [{"element": "arrow"}]})
        assert any("overlay-spec.json" in x
                   for x in check(["job_instances/PI.md"], "x", B, A, now, T)); ok += 1
        # REG47 front matter: noema CLAIMABLE skill_sha '-', ravi pinned.
        shutil.rmtree(B, True); shutil.rmtree(A, True)
        _pin = "80910dfcd2826c70596db078712f972491688512dbac0b13790d2f31828c1bd4"
        raw_job(B, "PDF-SEG-CONTEXT-U8S4-noema-REG47.md",
                {"type_id": "PDF-SEG-CONTEXT", "lifecycle": "PENDING", "skill_sha": "-"})
        raw_job(A, "PDF-SEG-CONTEXT-U8S4-noema-REG47.md",
                {"type_id": "PDF-SEG-CONTEXT", "lifecycle": "CLAIMABLE", "skill_sha": "-"})
        raw_job(A, "PDF-SEG-CONTEXT-U8S4-ravi-REG47.md",
                {"type_id": "PDF-SEG-CONTEXT", "lifecycle": "CLAIMABLE", "skill_sha": _pin})
        _nf = "job_instances/PDF-SEG-CONTEXT-U8S4-noema-REG47.md"
        assert any("rule 41" in x for x in check([_nf], "x", B, A, now, T)); ok += 1
        raw_job(A, "PDF-SEG-CONTEXT-U8S4-noema-REG47.md",
                {"type_id": "PDF-SEG-CONTEXT", "lifecycle": "CLAIMABLE", "skill_sha": _pin})
        assert not any("rule 41" in x for x in check([_nf], "x", B, A, now, T)); ok += 1
        print(f"commit_check selftest PASS {ok}/{ok}")
    finally:
        shutil.rmtree(td, True)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--files"); ap.add_argument("--message-file")
    ap.add_argument("--before-dir"); ap.add_argument("--after-dir"); ap.add_argument("--now"); ap.add_argument("--selftest", action="store_true"); ap.add_argument("--mode", default=os.environ.get("COMMIT_CHECK_MODE", "warn"))
    a = ap.parse_args()
    if a.selftest: selftest(); return 0
    if not (a.files and a.message_file and a.before_dir and a.after_dir): ap.print_usage(); return 2
    now = jobs.parse_t(a.now) if a.now else jobs.now()
    errs = check(a.files.split(","), open(a.message_file).read(), a.before_dir, a.after_dir, now)
    job_commit = any(f.startswith(INST_PREFIX) for f in a.files.split(","))
    refuse = a.mode == "refuse" and (job_commit or any(e.startswith("resp_create_only") for e in errs))
    tag = "REFUSED" if refuse else "WARN"
    for e in errs: print(tag, e)
    print("PASS" if not errs else f"{tag} {len(errs)}"); return 1 if (errs and refuse) else 0

if __name__ == "__main__": sys.exit(main())
