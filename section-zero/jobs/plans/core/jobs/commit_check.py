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

def kind_of(a, b):
    if b == "CLAIMED" and a == "CLAIMABLE": return "claim"
    if b == "BLOCKED": return "blocked"
    if a == b == "RUNNING": return "checkpoint"
    if b == "SUBMITTED": return "submit"
    if b in ("DONE", "REJECTED"): return "review"
    if b == "KILLED": return "killed"
    if b == "CLAIMABLE" and a in ("KILLED", "ESCALATED"): return "reactivate"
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

def trailers(msg):
    return {m.group(1): m.group(2).strip() for m in re.finditer(r"^([A-Z][A-Za-z-]+): (.*)$", msg, re.M)}

def held_minutes(fm):
    return float(fm.get("held_minutes") or 0)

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
    if len(jobfiles) > 1 and not any("INVALIDATED" == fm_of(os.path.join(after, j)).get("lifecycle") for j in jobfiles):
        errs.append(f"more than one job file in one commit: {sorted(jobfiles)}")
    for jf in jobfiles:
        a, b = fm_of(os.path.join(before, jf)), fm_of(os.path.join(after, jf))
        sa, sb = a.get("lifecycle", ""), b.get("lifecycle", "")
        if sa and sb != sa and sb not in jobs.OK_NEXT.get(sa, set()):
            errs.append(f"illegal_status_jump: {sa}->{sb}"); continue
        k = kind_of(sa, sb); sch = schema_for(b.get("type_id", ""), types_dir).get(k) or {}
        if k == "other" or not sch: continue
        targets = set(b.get("target_files") or [])
        want = set()
        for c in sch.get("commits", []):
            if c == "job_file": want.add(jf)
            elif c == "target_files": want |= targets
        inbox = [f for f in files if INBOX_RX.match(f)]
        if "inbox_file" in sch.get("commits", []) and not inbox: errs.append(f"{k}: missing inbox_file (HQ/inbox note must land in the same commit)")
        for f in want - files: errs.append(f"{k}: missing {f}")
        allowed = want | set(inbox) | ({f for f in files if f.startswith("job_types/") or f.startswith("hq/LESSONS")} if k == "condense" else set())
        if k == "review" and b.get("lifecycle") == "REJECTED": allowed |= {f for f in files if f.startswith(INST_PREFIX)}
        for f in files - allowed: errs.append(f"{k}: extra file {f}")
        if k == "killed" and files & targets: errs.append("killed: partial target work may never be committed")
        for t in sch.get("trailers", []) + sch.get("trailers_add", []):
            if t not in tr: errs.append(f"{k}: missing trailer {t}")
        if tr.get("Lifecycle") and tr["Lifecycle"] != sb: errs.append(f"{k}: trailer Lifecycle {tr['Lifecycle']} != job file {sb}")
        for r in sch.get("requires", []):
            if r == "may_create_paths": continue
            if not b.get(r): errs.append(f"{k}: job file field {r} empty")
        if k == "claim" and b.get("claimed_at"):
            skew = abs((now - jobs.parse_t(b["claimed_at"])).total_seconds())
            if skew > 120: errs.append(f"claim: claimed_at {b['claimed_at']} is {int(skew)}s from queue receipt time (stamp from the queue, never a hand date)")
        if k == "review" and b.get("reviewed_by") and b.get("reviewed_by") == b.get("claimed_by"):
            errs.append("review: reviewer is the maker")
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
            fm = {"type_id": "T-FILL", "instance_id": "J1", "target_files": ["u.json"], "target_paths": ["/beats/0/text"], "claimed_by": "w1", "claimed_at": "2026-12-15T07:00:00+00:00"}; fm.update(kw)
            os.makedirs(os.path.join(d, "job_instances"), exist_ok=True)
            open(os.path.join(d, "job_instances/J1.md"), "w").write("---\n" + yaml.safe_dump(fm) + "---\n")
        def tree(state_b, state_a, ub, ua, **kw):
            shutil.rmtree(B, True); shutil.rmtree(A, True)
            job(B, lifecycle=state_b); job(A, lifecycle=state_a, **kw)
            json.dump(ub, open(os.path.join(B, "u.json"), "w")); json.dump(ua, open(os.path.join(A, "u.json"), "w"))
        now = dt.datetime(2026, 12, 15, 7, 8, tzinfo=dt.timezone.utc)
        good = "J1 fill\n\nJob-Type: T-FILL@v1\nInstance: J1\nLifecycle: SUBMITTED\nFilm-Delta: text\nSystem-Delta: none\nSeal-Output: u.json\nOwn-Minutes: 8\nSchema-Version: 1\nSource-Sha: abc\n"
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
        print(f"commit_check selftest PASS {ok}/14")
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
    refuse = a.mode == "refuse" and job_commit
    tag = "REFUSED" if refuse else "WARN"
    for e in errs: print(tag, e)
    print("PASS" if not errs else f"{tag} {len(errs)}"); return 1 if (errs and refuse) else 0

if __name__ == "__main__": sys.exit(main())
