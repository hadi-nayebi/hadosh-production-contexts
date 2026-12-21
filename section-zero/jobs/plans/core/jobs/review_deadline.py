#!/usr/bin/env python3
"""Review-deadline reassignment (Hadi 2026-12-16 22:08 root-cause ruling,
replacing the n-2348 stamp-deadline mint-block: blocking our minting while
waiting on the other side's review only adds waiting).

A submitted run's cross-review is due REVIEW_DEADLINE_MIN after submit.
Source for 30: measured review wait p90 = 28 min (bottleneck audit
2026-12-16 21:42, goal hidden_files/audits/bottleneck-20261216-2142.md).
On expiry the cross-review is REASSIGNED, never the minting blocked:
- deterministic file-op types (D59: deliverable checks are complete proofs)
  -> check-review: re-run the type's own deliverable checks verbatim +
     recompute output sha256; all green stamps review by=check-review;
     any check disagreeing escalates to the fallback lane (deep review),
     never a rubber stamp (n-2348 planted-bad guard).
- judgment types (perceived quality is the deliverable: FRESH-CHECK,
  LEGIBILITY, image scoring, SEG-DRAFT) -> claimable by an independent
  Ravi-side reviewer lane that is not the maker/worker (picker offers it,
  jobs._review_gate admits the stamp only with reassignment recorded).
The instance records reassigned_from + reassigned_to + reassign_reason +
reassigned_at, so the reassignment is visible in git, never silent.
Unexpired runs stay with the original (other-side) cross-review untouched.
"""
import datetime as dt
import hashlib
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jobs

REVIEW_DEADLINE_MIN = 30  # review-wait p90 28m measured (bottleneck audit 21:42)

# D59 split (Noema n-2348 view; FRESH-CHECK moved to judgment by Hadi 22:08
# tasking: its verdicts are sampled judgment, not a complete proof).
DETERMINISTIC = {
    "PDF-SEGMENT", "PDF-SEG-CONTEXT", "PDF-ASSEMBLE",
    "ASSET-ADOPT", "ASSET-PLAN", "ASSET-REGISTRY",
}
JUDGMENT = {
    "PDF-FRESH-CHECK", "PDF-LEGIBILITY", "PDF-PANEL-IMAGE",
    "PDF-SEG-IMAGE", "PDF-SEG-DRAFT",
}


def _norm(v):
    return v.strip().upper() if isinstance(v, str) else ""


def deadline_min():
    raw = os.environ.get("SZ_REVIEW_DEADLINE_MIN")
    if raw is None:
        return REVIEW_DEADLINE_MIN
    try:
        v = int(str(raw).strip())
    except (TypeError, ValueError):
        raise SystemExit(f"review_deadline: SZ_REVIEW_DEADLINE_MIN {raw!r} is not an "
                         f"integer minute count; refusing to guess the deadline")
    if not 1 <= v <= 10080:
        raise SystemExit(f"review_deadline: SZ_REVIEW_DEADLINE_MIN {v} outside 1..10080; "
                         f"a zero/negative deadline reassigns instantly and a huge one "
                         f"never acts — refusing both")
    return v


def _stamped(fm):
    """A review stamp binds only as a well-formed dict: named reviewer +
    yes/no verdict. A truthy string/garbage dict is not a stamp and must
    not block the deadline forever."""
    r = fm.get("review")
    return (isinstance(r, dict) and isinstance(r.get("by"), str)
            and bool(r["by"].strip()) and _norm(r.get("verdict")) in ("YES", "NO"))


def _reassigned(fm):
    """Deadline already acted only for a known reassignment target; a
    garbage reassigned_to value must not block reassignment forever."""
    return _norm(fm.get("reassigned_to")).lower() in \
        tuple(jobs.FALLBACK_TARGETS) + ("check-review",)


ANY_NON_MAKER = "any-non-maker"  # REVFALLBACK-0034 (Hadi 2026-12-17 00:33 + 00:13 idle ruling)


def route(fm):
    """'check-review' | 'any-non-maker' | 'fallback-lane'. Unknown types default to judgment:
    a human reviews what no list has proven deterministic. A TEST run's judgment review
    opens to any lane either side that neither made it nor produced its inputs
    (jobs.fallback_refusal); D59 star rule unchanged (only the other side's own stamp or a
    guarded deterministic check-review counts)."""
    if _norm(fm.get("type_id")) in DETERMINISTIC:
        return "check-review"
    # Label stays 'fallback-lane' (every deployed picker/gate reads it; jobs.FALLBACK_TARGETS
    # treats it and 'any-non-maker' identically: any lane, either side, that is neither the
    # maker lane nor an input-producer lane). Writing a new label before every picker reads it
    # would hide the run from own-side lanes on an older lane_wake.
    return "fallback-lane"


def submitted_at(fm):
    if fm.get("done_at"):
        try:
            return jobs.parse_t(str(fm["done_at"]))
        except Exception:
            pass
    hist = fm.get("history")
    if isinstance(hist, str):
        hist = [hist]
    if not isinstance(hist, list):
        hist = []
    for h in reversed(hist):
        if not isinstance(h, str):
            continue
        parts = h.split()
        if len(parts) >= 2 and _norm(parts[1]).endswith("->" + _norm(fm.get("lifecycle"))):
            try:
                return jobs.parse_t(parts[0])
            except Exception:
                return None
    return None


def age_min(fm, now=None):
    t = submitted_at(fm)
    if t is None:
        return None
    if t.tzinfo is None:
        t = t.replace(tzinfo=dt.timezone.utc)
    now = now or jobs.now()
    return (now - t).total_seconds() / 60


def overdue(fm, now=None):
    """(is_overdue, age_minutes|None): SUBMITTED/IN_REVIEW, no review stamp,
    past the deadline. Unparseable submit stamp never expires (age unproven)."""
    if _norm(fm.get("lifecycle")) not in ("SUBMITTED", "IN_REVIEW") or _stamped(fm):
        return False, None
    if _reassigned(fm):
        return False, None  # deadline already acted; fallback lane owns it now
    age = age_min(fm, now)
    return (age is not None and age > deadline_min()), age


def other_side(fm):
    s = _norm(fm.get("side")).lower()
    if s not in ("ravi", "noema"):
        import re
        iid = fm.get("instance_id")
        m = re.search(r"-(ravi|noema)(-|$)", iid if isinstance(iid, str) else "")
        s = m.group(1) if m else ""
    return {"ravi": "noema", "noema": "ravi"}.get(s, "other-side")


def run_checks(fm, cwd=None):
    """Re-run deliverable checks verbatim; recompute output hashes.
    Returns (all_green, evidence_lines). Env-dependent checks ($BEFORE_DIR
    diff_scope) cannot rerun receiver-side: skipped and named, never
    silently counted green."""
    cwd = cwd or os.environ.get(
        "SZ_POLISH_ROOT",
        os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")))
    # ENGPIN: checks read the PINNED source bytes (pinned_checks overlay), never the
    # moved working file; an unresolvable pin fails closed (escalates to deep review).
    import pinned_checks as _pc
    green, lines = _pc.run_checks(fm, cwd)
    for p in [d.get("path") for d in fm.get("deliverables") or [] if isinstance(d, dict)] \
            + [fm.get("seal_output")]:
        if p and os.path.isfile(os.path.join(cwd, str(p))):
            h = hashlib.sha256(open(os.path.join(cwd, str(p)), "rb").read()).hexdigest()
            lines.append(f"sha256 {p} {h}")
    return green, lines


def reassign(iid, now=None, cwd=None):
    """Expire one instance's cross-review if past deadline. Returns a result
    dict; unexpired/already-stamped is a no-op naming the original reviewer."""
    p = jobs.inst_path(iid)
    fm, body = jobs.read(p)
    orig = f"{other_side(fm)}-cross-review"
    if _stamped(fm):
        return {"iid": iid, "action": "none", "why": "already review-stamped"}
    is_over, age = overdue(fm, now)
    if not is_over:
        return {"iid": iid, "action": "none",
                "why": f"within {deadline_min()}m review deadline (age {age and round(age)}m); "
                       f"stays with {orig}"}
    # A-732: the deadline reassigns a late CROSS-review; a test run with
    # no side_review yes is not waiting on cross-review, it is waiting
    # on its own side. Reassigning/check-reviewing it would stamp DONE
    # on one review (jobs._review_gate now refuses) — name the owner.
    if str(fm.get("run_kind") or "test").strip().lower() not in ("production", "adopted"):
        _sr = fm.get("side_review")
        if not (isinstance(_sr, dict) and str(_sr.get("by") or "").strip()
                and str(_sr.get("evidence") or "").strip()
                and str(_sr.get("verdict")).strip().lower() in ("yes", "true")):
            return {"iid": iid, "action": "side-review-owed", "age": round(age),
                    "why": f"no side_review yes stamp: own side ({fm.get('side') or 'side'} side chat) "
                           f"reviews first via side_review.py stamp; cross-review deadline does not substitute (A-732)"}
    to = route(fm)
    reason = (f"review deadline {deadline_min()}m exceeded: submitted "
              f"{fm.get('done_at')}, age {round(age)}m, no cross-review stamp "
              f"(Hadi 22:08; deadline source review p90 28m, bottleneck audit)")
    fm["reassigned_from"] = orig
    fm["reassigned_to"] = to
    fm["reassign_reason"] = reason
    fm["reassigned_at"] = jobs.iso(now or jobs.now())
    if isinstance(fm.get("history"), str):
        fm["history"] = [fm["history"]]
    elif not isinstance(fm.get("history"), list):
        fm["history"] = []
    fm["history"].append(
        f"{fm['reassigned_at']} {fm.get('lifecycle')}->{fm.get('lifecycle')} "
        f"review reassigned {orig} -> {to}: {reason}")
    if to in jobs.FALLBACK_TARGETS:
        jobs.write(p, fm, body)
        return {"iid": iid, "action": "reassigned", "to": to, "age": round(age),
                "why": "judgment type: claimable by any non-maker, non-input-producer lane either side"}
    green, lines = run_checks(fm, cwd=cwd)
    fm["reassign_check_evidence"] = lines
    if not green:
        fm["reassigned_to"] = "fallback-lane"
        jobs.write(p, fm, body)
        return {"iid": iid, "action": "escalated", "to": fm["reassigned_to"], "age": round(age),
                "why": "check-review disagreed (D59): deep review by fallback lane, no stamp",
                "evidence": lines}
    jobs.write(p, fm, body)
    jobs.review(iid, "check-review", "yes",
                f"check-review after review-deadline reassignment from {orig} "
                f"(age {round(age)}m > {deadline_min()}m): deliverable checks rerun verbatim "
                f"green + output hashes recomputed; " + "; ".join(lines))
    return {"iid": iid, "action": "check-reviewed", "to": to, "age": round(age),
            "evidence": lines}


def sweep(now=None, apply=False, cwd=None):
    """All overdue instances oldest first; apply=True reassigns each."""
    out = []
    if not os.path.isdir(jobs.INST):
        # cwd trap (sprint 2241): run from plans/ the relative INST path
        # missed and sweep printed "no overdue" over 4 overdue reviews.
        # An absent instance dir is a fault, never an empty result.
        raise SystemExit(f"review_deadline: instance dir {jobs.INST!r} not found "
                         f"(cwd {os.getcwd()}); refusing silent empty sweep")
    unreadable = []
    for name in sorted(os.listdir(jobs.INST)):
        if not name.endswith(".md"):
            continue
        try:
            fm, _ = jobs.read(os.path.join(jobs.INST, name))
        except Exception:
            unreadable.append(name)
            continue
        is_over, age = overdue(fm, now)
        if is_over:
            iid = fm.get("instance_id")
            out.append((round(age), iid if isinstance(iid, str) and iid else name[:-3],
                        fm.get("type_id"), route(fm)))
    if unreadable:
        raise SystemExit(f"review_deadline: {len(unreadable)} instance file(s) unreadable "
                         f"({', '.join(unreadable[:5])}); refusing a sweep that could "
                         f"hide an overdue review")
    out.sort(reverse=True)
    if apply:
        return [reassign(iid, now=now, cwd=cwd) for _, iid, _, _ in out]
    return out


def apply_due(limit=3, now=None, cwd=None, commit=True, runner=subprocess.run, tag="RD"):
    """REVFALLBACK-0034: the sweep was only ever printed as a MAIN ACTION, never applied,
    so overdue runs sat unreassigned (00:31: 8 Ravi runs 31-65m) and no lane could take
    them. Apply up to `limit` oldest overdue reassignments and queue ONE jobcommit with
    exactly the changed instance files. Returns (results, commit_detail)."""
    rows = sweep(now=now, apply=False, cwd=cwd)[:max(0, limit)]
    res = [reassign(iid, now=now, cwd=cwd) for _, iid, _, _ in rows]
    changed = [os.path.relpath(jobs.inst_path(r["iid"])) for r in res if r.get("action") != "none"]
    if not changed or not commit or os.environ.get("SZ_MINT_NO_COMMIT"):
        return res, "no commit"
    rel = [c[len("plans/"):] if c.startswith("plans/") else c for c in changed]
    jc = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "context", "jobcommit.py")
    cid = f"{tag}-{jobs.now().strftime('%H%M%S')}{os.getpid() % 100}"
    try:
        r = runner(["python3", jc, cid, f"review deadline reassign {len(rel)} (REVFALLBACK-0034)",
                    "--author", os.environ.get("SZ_AUTHOR", "ravi"), "--files"] + rel,
                   cwd=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."),
                   capture_output=True, text=True, timeout=120)
        return res, f"{cid} exit {r.returncode}"
    except Exception as e:
        return res, f"{cid} raised {e}"


def selftest():
    import tempfile
    ok = 0
    d = tempfile.mkdtemp()
    saved = jobs.INST
    jobs.INST = os.path.join(d, "inst"); os.makedirs(jobs.INST)
    os.makedirs(os.path.join(d, "out"))
    open(os.path.join(d, "out", "reg.json"), "w").write("{}")
    now = jobs.now()
    old = jobs.iso(now - dt.timedelta(minutes=45))
    fresh = jobs.iso(now - dt.timedelta(minutes=5))

    def mk(iid, tid, done, check="true", **kw):
        fm = {"instance_id": iid, "type_id": tid, "lifecycle": "IN_REVIEW",
              "side": "ravi", "run_kind": "test", "claimed_by": "TestB-1957",
              "maker_run": "TestB-1957",  # GAPS-1036: IN_REVIEW write gate (GAPS-0536) requires the maker mark
              "side_review": {"by": "Context-agent", "verdict": "yes",
                              "evidence": "own checks rerun ok", "at": done},
              "done_at": done, "seal_output": "out/reg.json",
              "deliverables": [{"kind": "registry_entry", "path": "out/reg.json",
                                "check": check}],
              "history": [f"{done} RUNNING->SUBMITTED"]}
        fm.update(kw)
        if kw.get("side_review") is None and "side_review" in kw: fm.pop("side_review", None)
        jobs.write(jobs.inst_path(iid), fm, "body\n")

    try:
        # 1 unexpired stays with original reviewer, nothing written
        mk("T-FRESH-ravi-R1", "ASSET-ADOPT", fresh)
        r = reassign("T-FRESH-ravi-R1", now=now, cwd=d)
        fm, _ = jobs.read(jobs.inst_path("T-FRESH-ravi-R1"))
        assert r["action"] == "none" and "noema-cross-review" in r["why"] \
            and "reassigned_from" not in fm; ok += 1
        # 2 expired file-op passes via checks, stamped check-review
        mk("T-OLD-ravi-R1", "ASSET-ADOPT", old)
        r = reassign("T-OLD-ravi-R1", now=now, cwd=d)
        fm, _ = jobs.read(jobs.inst_path("T-OLD-ravi-R1"))
        assert r["action"] == "check-reviewed" and fm["lifecycle"] == "DONE" \
            and fm["review"]["by"] == "check-review" \
            and fm["reassigned_from"] == "noema-cross-review" \
            and "review deadline 30m" in fm["reassign_reason"]; ok += 1
        # 2b A-732: expired test run with NO side_review is side-review-owed,
        # never check-reviewed DONE on one review, nothing stamped/reassigned
        mk("T-NOSIDE-ravi-R1", "ASSET-ADOPT", old, lifecycle="SUBMITTED", side_review=None)
        r = reassign("T-NOSIDE-ravi-R1", now=now, cwd=d)
        fm, _ = jobs.read(jobs.inst_path("T-NOSIDE-ravi-R1"))
        assert r["action"] == "side-review-owed" and fm["lifecycle"] == "SUBMITTED" \
            and not fm.get("review") and "reassigned_from" not in fm; ok += 1
        # 3 planted-bad: expired file-op whose check fails never stamps
        mk("T-BAD-ravi-R1", "ASSET-ADOPT", old, check="false")
        r = reassign("T-BAD-ravi-R1", now=now, cwd=d)
        fm, _ = jobs.read(jobs.inst_path("T-BAD-ravi-R1"))
        assert r["action"] == "escalated" and fm["lifecycle"] == "IN_REVIEW" \
            and fm["reassigned_to"] in jobs.FALLBACK_TARGETS and not fm.get("review"); ok += 1
        # 4 expired judgment goes to fallback lane, unstamped
        mk("T-JUDGE-ravi-R1", "PDF-LEGIBILITY", old)
        r = reassign("T-JUDGE-ravi-R1", now=now, cwd=d)
        fm, _ = jobs.read(jobs.inst_path("T-JUDGE-ravi-R1"))
        assert r["action"] == "reassigned" and fm["reassigned_to"] in jobs.FALLBACK_TARGETS \
            and fm["lifecycle"] == "IN_REVIEW" and not fm.get("review"); ok += 1
        # 5 maker never reviews, even after reassignment
        try:
            jobs.review("T-JUDGE-ravi-R1", "TestB-1957", "yes", "own work")
            raise AssertionError("maker stamped")
        except SystemExit:
            ok += 1
        # 6 independent same-side reviewer lane agent stamps the fallback
        jobs.review("T-JUDGE-ravi-R1", "Reviews-agent", "yes", "fallback deep review")
        fm, _ = jobs.read(jobs.inst_path("T-JUDGE-ravi-R1"))
        assert fm["lifecycle"] == "DONE" and fm["review"]["by"] == "Reviews-agent" \
            and fm["reviewed_by_fallback"].startswith("reviews after "); ok += 1
        # 7 without reassignment, own-side yes still refused (gate intact)
        mk("T-OWN-ravi-R1", "PDF-LEGIBILITY", fresh)
        try:
            jobs.review("T-OWN-ravi-R1", "Reviews-agent", "yes", "early own-side")
            raise AssertionError("own-side stamped without reassignment")
        except SystemExit:
            ok += 1
        # 8 already-reassigned is not overdue again (deadline acted once)
        mk("T-REASSIGNED-ravi-R1", "PDF-LEGIBILITY", old)
        fm, body = jobs.read(jobs.inst_path("T-REASSIGNED-ravi-R1"))
        fm["reassigned_to"] = "fallback-lane"; jobs.write(jobs.inst_path("T-REASSIGNED-ravi-R1"), fm, body)
        assert overdue(fm)[0] is False; ok += 1
        # 9 missing instance dir refuses, never silent-empty (cwd trap)
        jobs.INST = os.path.join(d, "missing")
        try:
            sweep()
            raise AssertionError("silent empty sweep")
        except SystemExit:
            ok += 1
        jobs.INST = os.path.join(d, "inst")
        # 10 REVFALLBACK-0034: input-producer lane refused even after reassignment
        mk("UP-ravi-R1", "PDF-SEGMENT", old)
        mk("T-DEP-ravi-R1", "PDF-SEG-DRAFT", old)
        fm, body = jobs.read(jobs.inst_path("UP-ravi-R1")); fm["claimed_by"] = "Execute-2200"
        jobs.write(jobs.inst_path("UP-ravi-R1"), fm, body)
        fm, body = jobs.read(jobs.inst_path("T-DEP-ravi-R1")); fm["depends_on_instances"] = ["UP-ravi-R1"]
        jobs.write(jobs.inst_path("T-DEP-ravi-R1"), fm, body)
        reassign("T-DEP-ravi-R1", now=now, cwd=d)
        try:
            jobs.review("T-DEP-ravi-R1", "Execute-agent", "yes", "producer")
            raise AssertionError("input producer stamped")
        except SystemExit:
            ok += 1
        # 11 label stays fallback-lane for test and production (deployed pickers read it)
        mk("T-PROD-ravi-PROD", "PDF-LEGIBILITY", old)
        fm, body = jobs.read(jobs.inst_path("T-PROD-ravi-PROD")); fm["run_kind"] = "production"
        jobs.write(jobs.inst_path("T-PROD-ravi-PROD"), fm, body)
        assert route(fm) == "fallback-lane" and route(dict(fm, run_kind="test")) == "fallback-lane"; ok += 1
        # 12 apply_due applies oldest overdue, limit binds, commit runner gets exactly changed files
        mk("T-AD1-ravi-R1", "PDF-LEGIBILITY", old); mk("T-AD2-ravi-R1", "PDF-LEGIBILITY", old)
        _calls = []
        class _R: returncode = 0
        os.environ.pop("SZ_MINT_NO_COMMIT", None)
        res, det = apply_due(limit=1, now=now, cwd=d, runner=lambda c, **k: _calls.append(c) or _R())
        assert len(res) == 1 and res[0]["action"] != "none" and len(_calls) == 1 \
            and _calls[0][-1].endswith(res[0]["iid"] + ".md") and "exit 0" in det; ok += 1
        # 13 case/pad lifecycle still expires; garbage review/reassigned_to
        #    do not block the deadline forever [review-deadline-evasion]
        _old_fm = {"instance_id": "T-CASE-ravi-R1", "type_id": "pdf-legibility",
                   "lifecycle": " in_review ", "side": "ravi", "done_at": old,
                   "review": "yes", "reassigned_to": "x", "history": []}
        assert overdue(_old_fm, now)[0] is True
        assert overdue(dict(_old_fm, review={"by": "Reviews-agent",
                                             "verdict": "yes"}), now)[0] is False
        assert overdue(dict(_old_fm, review=None,
                            reassigned_to="fallback-lane"), now)[0] is False
        assert route(dict(_old_fm, type_id=" pdf-segment ")) == "check-review"
        ok += 1
        # 14 deadline env: zero/negative/huge/garbage refuse named, never
        #    instant-reassign or crash with a traceback
        for _v in ("0", "-5", "999999999", "garbage"):
            os.environ["SZ_REVIEW_DEADLINE_MIN"] = _v
            try:
                deadline_min()
                raise AssertionError(f"deadline env {_v} accepted")
            except SystemExit:
                pass
        os.environ["SZ_REVIEW_DEADLINE_MIN"] = "45"
        assert deadline_min() == 45
        del os.environ["SZ_REVIEW_DEADLINE_MIN"]
        ok += 1
        # 15 string history is one entry; numeric side/instance_id never crash
        _h = {"instance_id": 7, "type_id": "PDF-LEGIBILITY", "lifecycle": "IN_REVIEW",
              "side": 7, "done_at": "", "history": f"{old} RUNNING->IN_REVIEW"}
        assert overdue(_h, now)[0] is True and other_side(_h) == "other-side"
        ok += 1
        # 16 unreadable instance file refuses the sweep named, never silent
        open(os.path.join(jobs.INST, "T-BROKEN-ravi-R1.md"), "w").write("no front matter\n")
        try:
            sweep(now=now)
            raise AssertionError("silent unreadable sweep")
        except SystemExit:
            ok += 1
        os.remove(os.path.join(jobs.INST, "T-BROKEN-ravi-R1.md"))
    finally:
        os.environ.pop("SZ_REVIEW_DEADLINE_MIN", None)
        jobs.INST = saved
    print(f"review_deadline selftest {ok}/16 OK")
    return 0


if __name__ == "__main__":
    # INST is polish-root-relative; anchor cwd to this file so the sweeper
    # works from any directory (sprint 2241 cwd trap).
    os.chdir(os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                           "..", "..", "..")))
    _argv = sys.argv[1:]
    if _argv == ["--selftest"]:
        sys.exit(selftest())
    if _argv == ["--apply-due"]:
        try:
            _limit = int(os.environ.get("SZ_RD_LIMIT", "20"))
        except ValueError:
            print("usage: review_deadline.py [--apply|--apply-due|--selftest|reassign IID]",
                  file=sys.stderr); sys.exit(2)
        _res, _det = apply_due(limit=_limit, tag="RDSWEEP")
        for _r in _res: print(_r)
        print(f"commit: {_det}")
        sys.exit(0)
    if len(_argv) == 2 and _argv[0] == "reassign":
        print(reassign(_argv[1]))
    elif _argv in ([], ["--apply"]):
        rows = sweep(apply=bool(_argv))
        for row in rows:
            print(row)
        if not rows:
            print("no overdue cross-reviews")
    else:
        print("usage: review_deadline.py [--apply|--apply-due|--selftest|reassign IID]",
              file=sys.stderr)
        sys.exit(2)
