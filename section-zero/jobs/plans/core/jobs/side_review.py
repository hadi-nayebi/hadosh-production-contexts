#!/usr/bin/env python3
"""side_review.py — the side chat's own review of a run its TLDR job did (MAIN-1950r).

Why (Hadi 2026-12-16 19:47: "isn't the review part of the side chat responsibility so a
picked up job gets reviewed by its side chat"): OPS-LANE-RESPOND step 5 has the side-chat
agent review every run its TLDR job did. For production that review seals DONE
(`jobs.py review`). For TEST runs v12 said "stay SUBMITTED" and gave no stamp, so the
side chat's review lived only in the resp file and every test instance looked unreviewed:
SUBMITTED meant both "nobody looked" and "side chat accepted, waiting for the other
lead's cross-review". Lanes then stamped `jobs.py review` instead, which is the
instance's single DONE review slot, so an own-side stamp closed a test round with no
star path (u4p2-P1-ravi-R1 and ASSET-ADOPT-U6T-ravi-R5 by Context-agent, 19:23/19:48).

This module gives the side chat its own stamp, separate from the cross-review slot:
  stamp   <iid> --by <Lane>-agent --verdict yes|no --evidence TEXT
          test instance, SUBMITTED/SEALED: yes -> side_review recorded and lifecycle
          SUBMITTED -> IN_REVIEW (glossary C110: the IN REVIEW state = the side chat
          reviewed it, waiting ONLY on the other lead's cross-review); no -> jobs.review(no)
          (REJECTED + engine -R, the RESPOND FAIL path). Production -> refused
          (production is sealed by jobs.py review, RESPOND step 5).
  revert  <iid> --reason TEXT
          a TEST instance closed DONE by an own-side review: that review becomes its
          side_review, lifecycle IN_REVIEW, so the cross-review slot is free.
  check   <tldr_file> <resp_file>
          a resp with decision accept on a test instance must have left a side_review
          by this lane on it (or the instance is already DONE by the other side);
          on production it must be DONE. exit 1 names what is missing.
  waiting  list SUBMITTED test instances: side-reviewed (waiting cross-review only) vs not.
  claim    <iid> --by <Lane>-agent
          MAIN-2022l double-review lock (Noema n-2318, C110/C194): before REVIEWING
          a pool/production instance (or cross-reviewing a test run), take the visible
          review claim -- review_claim {by, at, expires+30m} in the instance front
          matter, committed so the other side sees it. A second reviewer while the
          claim is live is refused with the holder named (jobs.review enforces it at
          stamp time too); an expired claim can be taken over; the stamp releases it.
          60 pool instances were double-DONE by both sides before this lock.
  selftest planted cases.
"""
import os, re, sys, argparse, tempfile, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import jobs

SIDES = ("ravi", "noema")

def inst_side(fm):
    s = (fm.get("side") or "").lower()
    if s in SIDES or s == "pool": return s
    m = re.search(r"-(ravi|noema)(-|$)", fm.get("instance_id", ""))
    return m.group(1) if m else ""

def by_side(by):
    t = (by or "").split("-")[0].lower()
    return t if t in SIDES else ""

def is_cross(fm, by):
    """star_ledger.review_ok rule: a review counts as cross-review only when the
    reviewer's first token is the OTHER side's name."""
    s = inst_side(fm)
    return s in SIDES and by_side(by) in SIDES and by_side(by) != s

def stamp(iid, by, verdict, evidence):
    p = jobs.inst_path(iid); fm, body = jobs.read(p)
    if (fm.get("run_kind") or "test") == "production":
        raise SystemExit(f"side-review {iid} refused: production instance — seal with jobs.py review (RESPOND step 5)")
    if fm.get("lifecycle") not in ("SUBMITTED", "SEALED"):
        raise SystemExit(f"side-review {iid} refused: lifecycle {fm.get('lifecycle')} (only SUBMITTED/SEALED runs are side-reviewed)")
    if by == fm.get("claimed_by"):
        raise SystemExit("reviewer is the maker")
    if not evidence or len(evidence.strip()) < 10:
        raise SystemExit("side-review needs --evidence naming what was checked")
    if verdict == "no":
        return jobs.review(iid, by, "no", evidence) or "REJECTED"
    t = jobs.iso(jobs.now())
    fm["side_review"] = {"by": by, "verdict": "yes", "evidence": evidence, "at": t}
    fm.setdefault("side_reviews", []).append({"by": by, "verdict": "yes", "at": t})
    jobs.move(fm, "IN_REVIEW", f"side-review yes by {by}")
    jobs.write(p, fm, body)
    return f"{iid} side-reviewed yes by {by}; IN_REVIEW — waiting only on the other side's cross-review"

def revert(iid, reason):
    p = jobs.inst_path(iid); fm, body = jobs.read(p)
    rv = fm.get("review") or {}
    if (fm.get("run_kind") or "test") != "test":
        raise SystemExit(f"revert {iid} refused: not a test instance")
    if fm.get("lifecycle") != "DONE" or not rv:
        raise SystemExit(f"revert {iid} refused: not DONE with a review")
    if is_cross(fm, rv.get("by")):
        raise SystemExit(f"revert {iid} refused: its review by {rv.get('by')} IS the cross-review")
    t = jobs.iso(jobs.now())
    fm["side_review"] = dict(rv)
    fm.setdefault("side_reviews", []).append({"by": rv.get("by"), "verdict": rv.get("verdict"), "at": rv.get("at")})
    fm.setdefault("reverted_reviews", []).append(dict(rv, reverted_at=t, reason=reason))
    for k in ("review", "reviewed_at", "review_wait_minutes"): fm.pop(k, None)
    fm["lifecycle"] = "IN_REVIEW"
    fm.setdefault("history", []).append(f"{t} DONE->IN_REVIEW side-review revert: {reason}")
    jobs.write(p, fm, body)
    return f"{iid} reverted to IN_REVIEW; own-side review kept as side_review"

def picked_ids(text):
    m = re.search(r"^picked: (.+)$", text, re.M)
    if not m: return []
    ids = re.findall(r"[A-Z][A-Z0-9-]*-(?:ravi|noema|pool)[A-Za-z0-9-]*", m.group(1))
    return [i for i in dict.fromkeys(ids) if os.path.exists(jobs.inst_path(i))]

def check(tldr_file, resp_file):
    resp = open(resp_file).read(); tldr = open(tldr_file).read()
    d = re.search(r"^decision: (.+)$", resp, re.M)
    if not d or d.group(1).strip() != "accept": return []
    lane = os.path.basename(os.path.dirname(os.path.abspath(tldr_file)))
    errs = []
    for iid in picked_ids(tldr):
        fm, _ = jobs.read(jobs.inst_path(iid))
        lc = fm.get("lifecycle")
        if (fm.get("run_kind") or "test") == "production":
            if lc != "DONE": errs.append(f"{iid}: production accepted but lifecycle {lc} — seal with jobs.py review")
            continue
        if lc == "DONE" and is_cross(fm, (fm.get("review") or {}).get("by")): continue
        if lc == "DONE":
            errs.append(f"{iid}: test closed DONE by own-side review {(fm.get('review') or {}).get('by')} — use side_review.py stamp; revert it")
            continue
        sr = fm.get("side_review") or {}
        if lc == "IN_REVIEW" and sr.get("verdict") == "yes" and lane.lower() in str(sr.get("by", "")).lower():
            continue
        errs.append(f"{iid}: resp accepted the run but no side_review by {lane}-agent on the instance "
                    f"(python3 plans/core/jobs/side_review.py stamp {iid} --by {lane}-agent --verdict yes --evidence ...)")
    return errs

def waiting():
    out = {"side_reviewed": [], "not_side_reviewed": []}
    for p, fm, _ in jobs.all_inst():
        if fm.get("lifecycle") in ("SUBMITTED", "SEALED", "IN_REVIEW") and (fm.get("run_kind") or "test") == "test":
            sr = (fm.get("side_review") or {}).get("verdict") == "yes"
            out["side_reviewed" if (sr and fm["lifecycle"] == "IN_REVIEW") else "not_side_reviewed"].append(fm["instance_id"])
    return out

def selftest():
    d = tempfile.mkdtemp(); ok = 0
    old = jobs.INST; jobs.INST = d
    try:
        def mk(iid, **kw):
            fm = {"instance_id": iid, "lifecycle": "SUBMITTED", "run_kind": "test", "claimed_by": "Context-1800",
                  "done_at": "2026-12-16T23:00:00+00:00", "history": []}
            fm.update(kw); jobs.write(jobs.inst_path(iid), fm, "body\n")
        mk("T-A-ravi-R1")
        print(stamp("T-A-ravi-R1", "Context-agent", "yes", "reran checks, composition kept")); fm, _ = jobs.read(jobs.inst_path("T-A-ravi-R1"))
        assert fm["lifecycle"] == "IN_REVIEW" and fm["side_review"]["by"] == "Context-agent" and "review" not in fm; ok += 1  # yes -> IN_REVIEW, not DONE (C110)
        _r = jobs.review("T-A-ravi-R1", "noema-Reviews-agent", "yes", "cross ok"); fm, _ = jobs.read(jobs.inst_path("T-A-ravi-R1"))
        assert fm["lifecycle"] == "DONE" and fm["review"]["by"] == "noema-Reviews-agent" and fm["side_review"]["by"] == "Context-agent"; ok += 1  # cross-review closes IN_REVIEW -> DONE, side_review kept
        mk("T-A2-ravi-R1"); stamp("T-A2-ravi-R1", "Context-agent", "yes", "reran checks ok")
        try: jobs.review("T-A2-ravi-R1", "Context-agent", "yes", "own"); raise AssertionError("own close")
        except SystemExit: ok += 1  # own side cannot close IN_REVIEW to DONE (jobs._review_gate)
        for bad, kw in (("maker", dict(by="Context-1800")), ("evid", dict(evidence="x"))):
            mk("T-B-ravi-R1")
            try: stamp("T-B-ravi-R1", kw.get("by", "Context-agent"), "yes", kw.get("evidence", "reran checks ok")); raise AssertionError(bad)
            except SystemExit: ok += 1  # maker / empty evidence refused
        mk("T-P-pool-PROD", run_kind="production")
        try: stamp("T-P-pool-PROD", "Production-agent", "yes", "reran checks ok"); raise AssertionError("prod")
        except SystemExit: ok += 1  # production refused (seal path is jobs.review)
        mk("T-C-ravi-R1", lifecycle="CLAIMED")
        try: stamp("T-C-ravi-R1", "Context-agent", "yes", "reran checks ok"); raise AssertionError("claimed")
        except SystemExit: ok += 1  # not SUBMITTED refused
        mk("T-D-ravi-R1", lifecycle="DONE", review={"by": "Context-agent", "verdict": "yes", "evidence": "e", "at": "t"}, reviewed_at="t")
        revert("T-D-ravi-R1", "own-side stamp"); fm, _ = jobs.read(jobs.inst_path("T-D-ravi-R1"))
        assert fm["lifecycle"] == "IN_REVIEW" and "review" not in fm and fm["side_review"]["by"] == "Context-agent" and fm["reverted_reviews"]; ok += 1  # revert frees cross slot
        mk("T-E-ravi-R1", lifecycle="DONE", review={"by": "noema-tldr1900", "verdict": "yes", "evidence": "e", "at": "t"})
        try: revert("T-E-ravi-R1", "x"); raise AssertionError("cross")
        except SystemExit: ok += 1  # real cross-review never reverted
        mk("T-F-noema-R1", lifecycle="DONE", review={"by": "ravi-Context-agent", "verdict": "yes", "evidence": "e", "at": "t"})
        try: revert("T-F-noema-R1", "x"); raise AssertionError("cross2")
        except SystemExit: ok += 1  # ravi lane on noema run is cross
        # check(): resp accept without side_review flagged; with it passes
        ld = os.path.join(d, "lane", "Context"); os.makedirs(ld)
        tl = os.path.join(ld, "20261216-1900.md"); rs = os.path.join(ld, "20261216-1900-resp.md")
        mk("T-G-ravi-R1")
        open(tl, "w").write("[LANE TLDR] Context 1900\npicked: T-G-ravi-R1 (X@v1)\n")
        open(rs, "w").write("[LANE RESPONSE] Context 1900\ndecision: accept\n")
        assert check(tl, rs); ok += 1  # accept, no stamp -> flagged
        stamp("T-G-ravi-R1", "Context-agent", "yes", "reran checks, ok")
        assert check(tl, rs) == []; ok += 1  # accept + stamp -> clean
        open(rs, "w").write("[LANE RESPONSE] Context 1900\ndecision: blocked — input missing, producer\n")
        mk("T-G-ravi-R1")
        assert check(tl, rs) == []; ok += 1  # non-accept decisions not bound here
        mk("T-H-ravi-R1", lifecycle="DONE", review={"by": "Context-agent", "verdict": "yes", "evidence": "e", "at": "t"})
        open(tl, "w").write("[LANE TLDR] Context 1900\npicked: T-H-ravi-R1 review fallback\n")
        open(rs, "w").write("[LANE RESPONSE] Context 1900\ndecision: accept\n")
        assert any("own-side" in e for e in check(tl, rs)); ok += 1  # own-side DONE flagged
        mk("T-P-pool-PROD", run_kind="production")
        open(tl, "w").write("[LANE TLDR] Production 1900\npicked: T-P-pool-PROD\n")
        assert any("production" in e for e in check(tl, rs)); ok += 1  # production accept not DONE flagged
        w = waiting(); assert "T-A2-ravi-R1" in w["side_reviewed"] and "T-G-ravi-R1" in w["not_side_reviewed"]; ok += 1
        # MAIN-2022l double-review lock plants (C110/C194, n-2318)
        mk("T-P2-pool-PROD", run_kind="production")
        print(jobs.review_claim("T-P2-pool-PROD", "Production-agent"))
        fm, _ = jobs.read(jobs.inst_path("T-P2-pool-PROD"))
        assert fm["review_claim"]["by"] == "Production-agent" and fm["review_claim"]["expires"] > fm["review_claim"]["at"]; ok += 1  # visible claim, named holder, expiry
        try: jobs.review_claim("T-P2-pool-PROD", "noema-queueR262"); raise AssertionError("second claim")
        except SystemExit as e: assert "Production-agent" in str(e); ok += 1  # second reviewer refused, holder named
        try: jobs.review("T-P2-pool-PROD", "noema-queueR262", "yes", "double DONE"); raise AssertionError("second stamp")
        except SystemExit as e: assert "Production-agent" in str(e); ok += 1  # stamp under another's live claim refused
        jobs.review_claim("T-P2-pool-PROD", "Production-agent"); ok += 1  # same reviewer re-entry refreshes, no refusal
        jobs.review("T-P2-pool-PROD", "Production-agent", "yes", "sealed")
        fm, _ = jobs.read(jobs.inst_path("T-P2-pool-PROD"))
        assert fm["lifecycle"] == "DONE" and "review_claim" not in fm; ok += 1  # stamp releases the claim
        mk("T-P3-pool-PROD", run_kind="production",
           review_claim={"by": "noema-queueR262", "at": "2026-12-16T20:00:00+00:00", "expires": "2026-12-16T20:30:00+00:00"})
        jobs.review_claim("T-P3-pool-PROD", "Production-agent")
        fm, _ = jobs.read(jobs.inst_path("T-P3-pool-PROD"))
        assert fm["review_claim"]["by"] == "Production-agent"; ok += 1  # expired claim taken over
        mk("T-P4-pool-PROD", run_kind="production")
        try: jobs.review_claim("T-P4-pool-PROD", "Production-1913"); raise AssertionError("worker claim")
        except SystemExit: ok += 1  # lane worker never claims a review either
    finally:
        jobs.INST = old; shutil.rmtree(d, ignore_errors=True)
    print(f"side_review selftest {ok}/{ok} PASS"); return 0

def main():
    ap = argparse.ArgumentParser(); s = ap.add_subparsers(dest="cmd", required=True)
    x = s.add_parser("stamp"); x.add_argument("instance"); x.add_argument("--by", required=True)
    x.add_argument("--verdict", choices=["yes", "no"], required=True); x.add_argument("--evidence", required=True)
    x = s.add_parser("revert"); x.add_argument("instance"); x.add_argument("--reason", required=True)
    x = s.add_parser("check"); x.add_argument("tldr"); x.add_argument("resp")
    x = s.add_parser("claim"); x.add_argument("instance"); x.add_argument("--by", required=True)
    s.add_parser("waiting"); s.add_parser("selftest"); s.add_parser("spot-due")  # C411 consumer: spot_check.py due list
    a = ap.parse_args()
    if a.cmd == "selftest": sys.exit(selftest())
    for k in ("tldr", "resp"):
        if getattr(a, k, None): setattr(a, k, os.path.abspath(getattr(a, k)))
    jobs.ensure_root()
    if a.cmd == "stamp": print(stamp(a.instance, a.by, a.verdict, a.evidence))
    elif a.cmd == "claim": print(jobs.review_claim(a.instance, a.by))
    elif a.cmd == "revert": print(revert(a.instance, a.reason))
    elif a.cmd == "check":
        e = check(a.tldr, a.resp)
        for x in e: print("SIDE-REVIEW MISSING:", x)
        sys.exit(1 if e else 0)
    elif a.cmd == "spot-due":
        import spot_check
        d = spot_check.due([fm for _, fm, _ in jobs.all_inst()])
        print("\n".join(d) if d else "no spot-checks due"); sys.exit(1 if d else 0)
    elif a.cmd == "waiting":
        w = waiting()
        print(f"waiting cross-review only (side-reviewed): {len(w['side_reviewed'])} {w['side_reviewed']}")
        print(f"not yet side-reviewed: {len(w['not_side_reviewed'])} {w['not_side_reviewed']}")

if __name__ == "__main__": main()
