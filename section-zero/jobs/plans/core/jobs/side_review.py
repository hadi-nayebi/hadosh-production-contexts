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
          (production is sealed by jobs.py review, RESPOND step 5). Re-stamp: an
          IN_REVIEW, or DONE-with-yes-cross-review, test run whose side evidence
          fails the sample-5/hex gate may be re-stamped with hex evidence; the
          old stamp stays in the trail and a DONE cross-review is preserved.
  revert  <iid> --reason TEXT
          a TEST instance closed DONE by an own-side review: that review becomes its
          side_review, lifecycle IN_REVIEW, so the cross-review slot is free.
  check   <tldr_file> <resp_file>
          a resp with decision accept on a test instance must have left a side_review
          by this lane on it (or the instance is already DONE by the other side);
          on production it must be DONE. exit 1 names what is missing.
  waiting  list SUBMITTED test instances: side-reviewed (waiting cross-review only) vs not.
  A-1591: a maker-lane stamp (Production-agent over Production-2331) is the
  side chat's own review (Hadi 2026-12-16 19:47, lane_wake: maker lane stamps
  first) -- it is recorded independent:false + maker_lane so no star/DONE
  counting can rest on it as independent evidence; the cross-review must be
  a non-maker, non-side-review lane (jobs._review_gate, star_ledger
  lane_cross_ok). Evidence citing a hex must cite a pin/output hex present
  on the instance; placeholder abcdef12 / unverified hex refuses.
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

def _norm(v):
    return v.strip().lower() if isinstance(v, str) else ""

def _kind(fm):
    return _norm(fm.get("run_kind")) or "test"

def _lc(fm):
    return _norm(fm.get("lifecycle")).upper()

def _dict(v):
    return v if isinstance(v, dict) else {}

def inst_side(fm):
    s = _norm(fm.get("side"))
    if s in SIDES or s == "pool": return s
    iid = fm.get("instance_id")
    m = re.search(r"-(ravi|noema)(-|$)", iid) if isinstance(iid, str) else None
    return m.group(1) if m else ""

LANE_SIDE = {"context": "ravi", "testb": "ravi", "teamwork": "ravi",
             "production": "ravi", "execute": "noema", "forward": "noema"}
# reviews/learning/main exist on both sides (lanes.{ravi,noema}.yaml): a bare
# Reviews-agent is unattributable, never guessed (hourly_rates WORKER_SIDE).

def by_side(by):
    """A-1428: side a reviewer id provably belongs to, or '' if unattributable.
    'ravi-...'/ 'noema-...' prefix wins; a lane unique to one side
    (Context/TestB/Teamwork/Production = ravi, Execute/Forward = noema)
    attributes to that side; Reviews/Learning/bare names attribute to
    neither. Before this, by_side recognised only the ravi/noema prefix, so
    a bare lane agent stamped either side (REG39-R: Ravi's Reviews-agent
    side-reviewed a noema instance; census 25 such stamps)."""
    toks = [t for t in re.split(r"[^a-z0-9]+", _norm(by)) if t]
    if not toks: return ""
    if toks[0] in SIDES:
        # contradictory id (ravi-Execute-agent) attributes to neither: refuse, don't pick
        lane_side = LANE_SIDE.get(toks[1], "") if len(toks) > 1 else ""
        return toks[0] if lane_side in ("", toks[0]) else ""
    return LANE_SIDE.get(toks[0], "")

attributed_side = by_side

def is_cross(fm, by):
    """star_ledger.review_ok rule: a review counts as cross-review only when the
    reviewer provably belongs to the OTHER side (A-1428 lane attribution)."""
    s = inst_side(fm)
    return s in SIDES and by_side(by) in SIDES and by_side(by) != s

def maker_lanes(fm):
    """A-1591: lane tokens that made this copy (claimed_by, maker_run,
    paired_makers), normalised via jobs._lane_tok so Production-2331,
    Production-agent and ravi-Production-agent are the same lane."""
    lanes = {jobs._lane_tok(fm.get(k)) for k in ("claimed_by", "maker_run")}
    pm = fm.get("paired_makers")
    if isinstance(pm, list):
        lanes |= {jobs._lane_tok(m) for m in pm}
    return lanes - {"", "ravi", "noema"}

def is_maker_lane(fm, by):
    tok = jobs._lane_tok(by)
    return bool(tok) and tok in maker_lanes(fm)

_PLACEHOLDER_HEX = {"abcdef12", "abcdef123", "abcdef1234", "deadbeef",
                    "cafebabe", "01234567", "0123456789abcdef", "aaaaaaaa",
                    "1234567a", "a1b2c3d4"}

def _hex_toks(text):
    return [t for t in re.findall(r"\b[0-9a-f]{7,64}\b", str(text or "").lower())
            if any(c.isdigit() for c in t) and any(c.isalpha() for c in t)]

def _pin_hexes(fm):
    """Hex pins/outputs recorded on the instance (source shas, pdf/input/
    skill/style sha, objective/deliverable pins) -- never the stamp's own
    evidence fields, so a stamp cannot verify itself."""
    out = set()
    def walk(v, key=""):
        if key in ("side_review", "side_reviews", "review", "history",
                   "reverted_reviews", "adjudication"):
            return
        if isinstance(v, dict):
            for k, x in v.items(): walk(x, str(k))
        elif isinstance(v, list):
            for x in v: walk(x, key)
        elif isinstance(v, str):
            out.update(_hex_toks(v))
    walk(fm)
    return out

def evidence_hex_refusal(fm, evidence):
    """A-1591/A-1583: a yes stamp citing a hex must cite a real pin/output
    hex on the instance. Placeholder abcdef12 refuses outright; any other
    cited hex that matches no pin (prefix either way) refuses when the
    instance carries pins -- cite the pin hex alongside any external blob.
    No cited hex / no pins on instance: sample-5 gate governs, not this."""
    cited = _hex_toks(evidence)
    if not cited: return None
    bad = [t for t in cited if t in _PLACEHOLDER_HEX]
    if bad:
        return (f"evidence cites placeholder hex {bad[0]} -- cite a real "
                f"pin/output hex from the instance (source/pdf/input/skill sha)")
    pins = _pin_hexes(fm)
    if pins and not any(c.startswith(pin) or pin.startswith(c)
                        for c in cited for pin in pins):
        return (f"evidence hex {cited[0]} matches no pin/output hex on the "
                f"instance -- cite a recorded pin (source/pdf/input/skill sha) "
                f"so the sampled claims are checkable (A-1591)")
    return None

def stamp(iid, by, verdict, evidence):
    p = jobs.inst_path(iid); fm, body = jobs.read(p)
    by = by.strip() if isinstance(by, str) else ""
    verdict = _norm(verdict)
    if verdict not in ("yes", "no"):
        raise SystemExit(f"side-review {iid} refused: verdict {verdict!r} (yes|no only — a garbage verdict is not a yes)")
    if not by:
        raise SystemExit(f"side-review {iid} refused: --by must name the reviewing lane agent")
    if _kind(fm) == "production":
        raise SystemExit(f"side-review {iid} refused: production instance — seal with jobs.py review (RESPOND step 5)")
    if _kind(fm) != "test":
        raise SystemExit(f"side-review {iid} refused: run_kind {fm.get('run_kind')!r} unreadable — refusing, not guessing test")
    _restamp = False
    if _lc(fm) not in ("SUBMITTED", "SEALED"):
        # n-3181 action 2 / REG44-ravi: an IN_REVIEW stamp whose evidence
        # fails the sample-5 gate cannot land (jobcommit rule 34) and could
        # not be re-stamped — a trap. Re-stamp route: IN_REVIEW + existing
        # side_review evidence refused by the same gate = replace it, old
        # stamp kept in side_reviews trail. Valid evidence still refuses.
        # REG48-ravi (2026-12-19): same trap one step later — cross-review
        # closed IN_REVIEW->DONE over a side stamp with no hex token, so
        # the DONE instance itself was unlandable (rule 34) and no route
        # could repair the side evidence without erasing the cross-review.
        # DONE re-stamp therefore also allowed, only over gate-invalid
        # side evidence and only with a yes cross-review already on file
        # to preserve (review/reviewed_at untouched, lifecycle stays DONE).
        _old = fm.get("side_review") if isinstance(fm.get("side_review"), dict) else {}
        # jobcommit rule 34 is stricter than sample5 gate: bare cite/blob
        # words do not count, a hex token must be present (REG44 evidence
        # passed sample5 yet was unlandable). Invalid = either gate refuses.
        _old_ev = str(_old.get("evidence") or "")
        def _has_hex(ev):
            return any(any(c.isdigit() for c in tok) and any(c.isalpha() for c in tok)
                       for tok in re.findall(r"\b[0-9a-f]{7,40}\b", ev))
        _rv = fm.get("review") if isinstance(fm.get("review"), dict) else {}
        _done_preservable = (_lc(fm) == "DONE" and _norm(_rv.get("verdict")) == "yes"
                             and _norm(_rv.get("by")) and _norm(by) != _norm(_rv.get("by")))
        if (_lc(fm) == "IN_REVIEW" or _done_preservable) and verdict == "yes" and _old_ev \
                and (jobs.sample5_evidence_refusal(fm, _old_ev) or not _has_hex(_old_ev)):
            if not _has_hex(str(evidence or "")):
                raise SystemExit(f"side-review {iid} refused: re-stamp evidence needs a cite/blob hex token (bare cite/blob/sha words are unlandable, rule 34)")
            _restamp = True
        else:
            raise SystemExit(f"side-review {iid} refused: lifecycle {fm.get('lifecycle')} (only SUBMITTED/SEALED runs are side-reviewed; IN_REVIEW/DONE re-stamp only over gate-invalid evidence, DONE only preserving a yes cross-review by another reviewer)")
    if _norm(by) == _norm(fm.get("claimed_by")) and _norm(by):
        raise SystemExit("reviewer is the maker")
    _s = inst_side(fm)
    # REG53 (Ravi-only second copy): the noema-named copy a Ravi lane ran
    # (run_by_other_side recorded, maker lane Ravi-unique) is side-reviewed
    # by that Ravi lane's agent -- the label is the round's, the maker is
    # Ravi's. Without the recorded second-copy mark, wrong-side still refuses.
    _ravi_second = (attributed_side(by) == "ravi"
                    and LANE_SIDE.get(jobs._lane_tok(fm.get("claimed_by"))) == "ravi"
                    and bool(str(fm.get("run_by_other_side") or "").strip()))
    if _s in SIDES and attributed_side(by) != _s and not _ravi_second:
        # A-1428 fail closed: wrong-side AND unattributable (bare
        # Reviews/Learning, contradictory id) both refuse, verdict yes
        # and no alike — a wrong-side no is a cross-review rejection,
        # not a side_review.
        _other = "noema" if _s == "ravi" else "ravi"
        raise SystemExit(
            f"side-review {iid} refused: --by {by!r} does not prove the {_s} side "
            f"(wrong side, or ambiguous lane Reviews/Learning which exists on both) — "
            f"the {_s} side chat stamps as {_s}-<Lane>-agent or its own lane agent; "
            f"an {_other} stamp is the cross-review (jobs.py review), not a side_review")
    if not isinstance(evidence, str) or len(evidence.strip()) < 10:
        raise SystemExit("side-review needs --evidence naming what was checked")
    if verdict == "yes" and re.search(r"(PANEL|SEG)-IMAGE", str(fm.get("type_id") or "")) and "forbidden" not in evidence.lower():
        # n-3120/r-2469: provenance sampling cannot catch a composition trait
        # (readable-icon tiles passed side review, rejected cross). Image yes
        # evidence must carry the brief's forbidden traits as a checklist line:
        # trait named, looked for, absent/present.
        raise SystemExit(f"side-review {iid} refused: image-type yes evidence must name the brief forbidden traits checked (forbidden: <trait> absent/present)")
    if verdict == "yes":
        # n-3153: same sample-5 evidence gate as the cross stamp
        # (jobs.sample5_evidence_refusal) — a side yes on a sample-5 type
        # with neither a wrong-count (0/5 or 1/5) nor a cite/blob
        # reference is not checkable against the type's review_method.
        _s5 = jobs.sample5_evidence_refusal(fm, evidence)
        if _s5: raise SystemExit(f"side-review {iid} refused: {_s5}")
        _hx = evidence_hex_refusal(fm, evidence)
        if _hx: raise SystemExit(f"side-review {iid} refused: {_hx}")
    if not isinstance(fm.get("side_reviews", []), list):
        raise SystemExit(f"side-review {iid} refused: side_reviews is not a list — repair the instance, do not overwrite its trail")
    if verdict == "no":
        return jobs.review(iid, by, "no", evidence) or "REJECTED"
    t = jobs.iso(jobs.now())
    if _restamp:
        fm.setdefault("side_reviews", []).append(
            dict(fm["side_review"], superseded_at=t, superseded_reason="evidence failed sample-5 gate, unlandable (n-3181)"))
    _maker_lane = is_maker_lane(fm, by)  # A-1591 label, never independent evidence
    fm["side_review"] = {"by": by, "verdict": "yes", "evidence": evidence, "at": t,
                         "independent": not _maker_lane,
                         "maker_lane": jobs._lane_tok(fm.get("claimed_by")) or jobs._lane_tok(fm.get("maker_run"))}
    fm.setdefault("side_reviews", []).append({"by": by, "verdict": "yes", "at": t,
                                              "independent": not _maker_lane})
    if _restamp:
        _lc_now = _lc(fm)
        fm.setdefault("history", []).append(f"{t} {_lc_now}->{_lc_now} side-review re-stamp yes by {by} over gate-invalid evidence")
    else:
        jobs.move(fm, "IN_REVIEW", f"side-review yes by {by}", via_in_review=True)  # GAPS-1336: stamp above is the mark
    jobs.write(p, fm, body)
    if _restamp and _lc(fm) == "DONE":
        return f"{iid} side-review re-stamped yes by {by}; DONE preserved, cross-review kept"
    _ind = "non-independent maker-lane stamp (A-1591); " if _maker_lane else "independent stamp; "
    return f"{iid} side-reviewed yes by {by}; {_ind}IN_REVIEW — waiting only on an independent cross-review"

def revert(iid, reason):
    p = jobs.inst_path(iid); fm, body = jobs.read(p)
    rv = fm.get("review")
    if _kind(fm) != "test":
        raise SystemExit(f"revert {iid} refused: not a test instance")
    if _lc(fm) != "DONE" or not isinstance(rv, dict) or not rv:
        raise SystemExit(f"revert {iid} refused: not DONE with a review")
    if _norm(rv.get("verdict")) != "yes" or not _norm(rv.get("by")):
        raise SystemExit(f"revert {iid} refused: review verdict/by unreadable or not yes — a rejected run is not side-reviewed waiting cross-review")
    for k in ("side_reviews", "reverted_reviews", "history"):
        if not isinstance(fm.get(k, []), list):
            raise SystemExit(f"revert {iid} refused: {k} is not a list — repair the instance, do not overwrite its trail")
    if inst_side(fm) in SIDES and attributed_side(rv.get("by")) != inst_side(fm):
        # A-1428: an unattributable review (bare Reviews-agent) must not
        # revert into a side_review any more than a wrong-side one.
        raise SystemExit(f"revert {iid} refused: its review by {rv.get('by')} does not prove the {inst_side(fm)} side — it is not an own-side review to keep as side_review")
    t = jobs.iso(jobs.now())
    fm["side_review"] = dict(rv, independent=not is_maker_lane(fm, rv.get("by")),
                             maker_lane=jobs._lane_tok(fm.get("claimed_by")) or jobs._lane_tok(fm.get("maker_run")))  # A-1591
    fm.setdefault("side_reviews", []).append({"by": rv.get("by"), "verdict": rv.get("verdict"), "at": rv.get("at")})
    fm.setdefault("reverted_reviews", []).append(dict(rv, reverted_at=t, reason=reason))
    for k in ("review", "reviewed_at", "review_wait_minutes"): fm.pop(k, None)
    fm["lifecycle"] = "IN_REVIEW"
    fm.setdefault("history", []).append(f"{t} DONE->IN_REVIEW side-review revert: {reason}")
    jobs.write(p, fm, body)
    return f"{iid} reverted to IN_REVIEW; own-side review kept as side_review"

def restamp_cross(iid, by, verdict, evidence):
    """REG53 (2026-12-19): a DONE test run whose cross-review stamp is
    INELIGIBLE (stamper is the maker, maker lane, or a lane that produced
    its inputs -- jobs.fallback_refusal) had no engine route to an honest
    stamp: jobs.review refuses a second yes on DONE, revert() only keeps
    an own-side review as side_review. This replaces ONLY an ineligible
    prior yes stamp, by a reviewer who is neither maker/maker-lane/input
    producer nor the prior stamper/their lane; the prior stamp is kept
    verbatim in reverted_reviews + adjudication. Yes keeps DONE; no moves
    DONE->REJECTED (via_adjudication), no redo minted (lead remint call,
    as in fallback adjudication). An eligible prior stamp never restamps."""
    p = jobs.inst_path(iid); fm, body = jobs.read(p)
    by = by.strip() if isinstance(by, str) else ""
    verdict = _norm(verdict)
    if verdict not in ("yes", "no"):
        raise SystemExit(f"restamp-cross {iid} refused: verdict {verdict!r} (yes|no only)")
    if _kind(fm) != "test":
        raise SystemExit(f"restamp-cross {iid} refused: not a test instance")
    rv = fm.get("review")
    if _lc(fm) != "DONE" or not isinstance(rv, dict) or _norm(rv.get("verdict")) != "yes" or not _norm(rv.get("by")):
        raise SystemExit(f"restamp-cross {iid} refused: not DONE with a yes cross-review stamp")
    _prior_why = jobs.fallback_refusal(fm, rv.get("by"))
    if not _prior_why:
        raise SystemExit(f"restamp-cross {iid} refused: prior stamp by {rv.get('by')} is eligible "
                         f"(not maker/maker-lane/input-producer) — an eligible DONE stamp never restamps")
    _why = jobs.fallback_refusal(fm, by)
    if _why:
        raise SystemExit(f"restamp-cross {iid} refused: reviewer {by!r} — {_why}")
    if _norm(by) == _norm(rv.get("by")) or (jobs._lane_tok(by) and jobs._lane_tok(by) == jobs._lane_tok(rv.get("by"))):
        raise SystemExit(f"restamp-cross {iid} refused: reviewer {by!r} is the prior stamper {rv.get('by')!r} or their lane")
    if not evidence or len(evidence.strip()) < 10:
        raise SystemExit(f"restamp-cross {iid} refused: evidence must name what was checked")
    if verdict == "yes":
        _s5 = jobs.sample5_evidence_refusal(fm, evidence)
        if _s5: raise SystemExit(f"restamp-cross {iid} refused: {_s5}")
    for k in ("reverted_reviews", "history"):
        if not isinstance(fm.get(k, []), list):
            raise SystemExit(f"restamp-cross {iid} refused: {k} is not a list — repair the instance, do not overwrite its trail")
    t = jobs.iso(jobs.now())
    fm.setdefault("reverted_reviews", []).append(
        dict(rv, reverted_at=t, reason=f"ineligible cross-review stamp: {_prior_why}"))
    fm["adjudication"] = {"prior_review": rv, "prior_ineligible": _prior_why,
                          "by": by, "verdict": verdict, "evidence": evidence, "at": t}
    fm["review"] = {"by": by, "verdict": verdict, "evidence": evidence, "at": t}
    fm["reviewed_at"] = t
    if verdict == "no":
        jobs.move(fm, "REJECTED", f"restamp-cross adjudication over ineligible stamp by {rv.get('by')}: {evidence}",
                  via_adjudication=True)
    else:
        fm.setdefault("history", []).append(
            f"{t} DONE->DONE cross-review restamp yes by {by} over ineligible stamp by {rv.get('by')} ({_prior_why})")
    jobs.write(p, fm, body)
    return (f"{iid} cross-review restamped {verdict} by {by}; prior ineligible stamp by "
            f"{rv.get('by')} preserved ({_prior_why}); lifecycle {fm['lifecycle']}")

def _unfenced(text):
    return re.sub(r"```.*?```", "", text, flags=re.S)

def _field_values(text, name):
    return [m.group(1) for m in re.finditer(
        r"^\s*(?:\*\*)?" + name + r"\s*:\s*(?:\*\*)?\s*(.+?)\s*$",
        _unfenced(text), re.M | re.I)]

def picked_ids(text):
    ids = []
    for v in _field_values(text, "picked"):
        if re.match(r"[\s*_`]*none\b", v, re.I): continue  # A-120: a picked:none line names skips, never picks
        ids += re.findall(r"[A-Z][A-Z0-9-]*-(?:ravi|noema|pool)[A-Za-z0-9-]*", v, re.I)
    return [i for i in dict.fromkeys(ids) if os.path.exists(jobs.inst_path(i))]

def _fallback_done_ok(fm):
    """A-1588: a deadline-fallback DONE (REVFALLBACK-0034/D59) is closed by
    a non-maker lane after the 30-min review deadline; jobs.review records
    reviewed_by_fallback '<lane> after Nm deadline'. check() ignored that
    mark, so an own-side fallback stamp read as an own-side close to revert
    (TestB 2324 AB-SPEC-U01-ravi-R2). Accept only an evidence-bearing yes
    whose fallback mark names the stamper's lane and whose stamper passes
    jobs.fallback_refusal (not maker, maker lane, or input producer) — a
    bare or copied mark never certifies."""
    rv = _dict(fm.get("review")); fb = fm.get("reviewed_by_fallback")
    by = rv.get("by")
    if _norm(rv.get("verdict")) != "yes" or not _norm(by): return False
    if not isinstance(rv.get("evidence"), str) or len(rv["evidence"].strip()) < 10: return False
    if not isinstance(fb, str) or not fb.strip(): return False
    if fb.strip().split()[0].lower() not in (jobs._lane_tok(by), _norm(by)): return False
    return jobs.fallback_refusal(fm, by) is None

def check(tldr_file, resp_file):
    resp = open(resp_file).read(); tldr = open(tldr_file).read()
    if not any(_norm(v) == "accept" for v in _field_values(resp, "decision")): return []
    lane = os.path.basename(os.path.dirname(os.path.abspath(tldr_file)))
    errs = []
    for iid in picked_ids(tldr):
        fm, _ = jobs.read(jobs.inst_path(iid))
        lc = _lc(fm)
        picked_line = next((v for v in _field_values(tldr, "picked") if iid in v), "")
        # A-1580: a CRITIQUE pick (lane_wake report format `picked: CRITIQUE
        # <iid> pass n`) critiques the minted job before it runs — on a
        # PENDING/HELD/CLAIMABLE instance there is no run to stamp, so
        # demanding a side_review forced a blocked resp (Context 2250/2329).
        # Exempt only that exact shape: the critique word bound to this iid
        # and a not-yet-run lifecycle. A SUBMITTED+ run, or a plain pick,
        # still owes its stamp; a critique never counts as a review stamp.
        if lc in ("PENDING", "HELD", "CLAIMABLE") and re.search(
                r"\bCRITIQUE(?:-FALLBACK|-STALE)?\s+" + re.escape(iid) + r"\b",
                picked_line, re.I):
            continue
        if _kind(fm) == "production":
            if lc != "DONE": errs.append(f"{iid}: production accepted but lifecycle {fm.get('lifecycle')} — seal with jobs.py review")
            continue
        if _kind(fm) != "test":
            errs.append(f"{iid}: run_kind {fm.get('run_kind')!r} unreadable on an accepted run — repair before certifying the resp")
            continue
        if lc == "DONE" and is_cross(fm, _dict(fm.get("review")).get("by")): continue
        if lc == "DONE" and _fallback_done_ok(fm): continue  # A-1588
        if lc == "DONE":
            errs.append(f"{iid}: test closed DONE by own-side review {_dict(fm.get('review')).get('by')} — use side_review.py stamp; revert it")
            continue
        sr = _dict(fm.get("side_review"))
        by_tokens = re.split(r"[^a-z0-9]+", _norm(sr.get("by")))
        if lc == "IN_REVIEW" and _norm(sr.get("verdict")) == "yes" and (lane.lower() in by_tokens or sr.get("independent") is True):
            continue  # A-1591: independent (non-maker-lane) stamp satisfies any lane's resp
        # tldr0753 (A-171): a REVIEW pick (picked line ends 'review') or an
        # IN_REVIEW run side-reviewed by the other lane is closed by the
        # cross-review stamp, not side_review -- stamp() refuses the other
        # side, so naming it here sent the agent to a refusing command and
        # the accept resp landed unstamped (Context 0747/0751/0754/0759).
        if re.search(r"\breview\s*$", picked_line.strip()) or (lc == "IN_REVIEW" and _norm(sr.get("verdict")) == "yes"):
            other = "noema" if "-ravi-" in iid else "ravi"
            errs.append(f"{iid}: resp accepted the cross-review but no jobs.py review stamp closed it "
                        f"(python3 plans/core/jobs/jobs.py review {iid} --by {other}-{lane.lower()}-agent --verdict yes --evidence ...); "
                        f"routed stamp = decision blocked, flow escalated, never accept")
            continue
        _side = inst_side(fm)
        _by = f"{_side}-{lane}-agent" if _side in SIDES else f"{lane}-agent"
        errs.append(f"{iid}: resp accepted the run but no side_review by {_by} on the instance "
                    f"(python3 plans/core/jobs/side_review.py stamp {iid} --by {_by} --verdict yes --evidence ...)")
    return errs

def waiting():
    out = {"side_reviewed": [], "not_side_reviewed": []}
    for p, fm, _ in jobs.all_inst():
        if _lc(fm) in ("SUBMITTED", "SEALED", "IN_REVIEW") and _kind(fm) == "test" and isinstance(fm.get("instance_id"), str):
            sr = _norm(_dict(fm.get("side_review")).get("verdict")) == "yes"
            out["side_reviewed" if (sr and _lc(fm) == "IN_REVIEW") else "not_side_reviewed"].append(fm["instance_id"])
    return out

def selftest():
    d = tempfile.mkdtemp(); ok = 0
    old = jobs.INST; jobs.INST = d
    try:
        def mk(iid, **kw):
            fm = {"instance_id": iid, "type_id": "T-FIXTURE", "kind": "atomic", "children": [], "lifecycle": "SUBMITTED", "run_kind": "test", "side": "noema" if "-noema-" in iid else "pool" if "-pool-" in iid else "ravi", "claimed_by": "Context-1800", "maker_run": "Context-1800",  # GAPS-1036 fixture ownership mark
                  "done_at": "2026-12-16T23:00:00+00:00", "seal_output": "x", "history": []}  # GAPS-0536: SUBMITTED seal mark
            fm.update(kw)
            if os.path.exists(jobs.inst_path(iid)): os.remove(jobs.inst_path(iid))  # fixture reset, not a lifecycle move (GAPS-0136)
            try: jobs.write(jobs.inst_path(iid), fm, "body\n")
            except SystemExit: open(jobs.inst_path(iid), "w").write("---\n" + jobs.yaml.safe_dump(fm, sort_keys=False) + "---\nbody\n")  # messy hand-written instance check()/revert() must read+refuse (GAPS-0036 unknown lifecycle, GAPS-0236 verdict stamp contradicting lifecycle)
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
        mk("T-IMG-noema-R1", type_id="PDF-PANEL-IMAGE")
        try: stamp("T-IMG-noema-R1", "Execute-agent", "yes", "reran checks, composition kept"); raise AssertionError("forbidden-gate")
        except SystemExit: ok += 1  # image yes without forbidden-trait line refused (n-3120)
        stamp("T-IMG-noema-R1", "Execute-agent", "yes", "reran checks; forbidden: readable-icon tiles absent, plain dials kept; sampled 5 claims vs brief blob 18763a19, 0/5 wrong: (1) plate; (2) dials; (3) axes; (4) balloons; (5) provenance")  # n-3161 conjunction
        fm, _ = jobs.read(jobs.inst_path("T-IMG-noema-R1")); assert fm["lifecycle"] == "IN_REVIEW"; ok += 1  # with trait line passes
        # n-3153/n-3161 plants: sample-5 side yes needs wrong-count AND cite/blob hex AND enumerated claims
        mk("T-S5-ravi-R1", type_id="PDF-SEG-CONTEXT",
           review_method="sample 5 claims from the pack, resolve each cite at its sha; pass only if <=1/5 wrong, with evidence")
        try: stamp("T-S5-ravi-R1", "Context-agent", "yes", "Sampled context pack correct"); raise AssertionError("sample5-thin")
        except SystemExit: ok += 1  # REG36 thin evidence refused at side stamp too
        try: stamp("T-S5-ravi-R1", "Context-agent", "yes",
                   "sample-5 claims checked against cited standards, wrong-count 0/5, cites resolved in context_pack.md"); raise AssertionError("sample5-token")
        except SystemExit: ok += 1  # n-3161 REG38 thin token stamp refused at side stamp too
        stamp("T-S5-ravi-R1", "Context-agent", "yes",
              "sampled 5 claims vs TRANSCRIPT_LOCKED blob 42c28f33 at cited sha 4934b74f, 0/5 wrong: (1) Purpose; (2) P19 balloon; (3) P20 balloon; (4) P21 visual; (5) P22 visual")
        fm, _ = jobs.read(jobs.inst_path("T-S5-ravi-R1")); assert fm["lifecycle"] == "IN_REVIEW"; ok += 1  # n-3151 detailed stamp passes
        # n-3181 REG44 trap: IN_REVIEW over gate-invalid evidence re-stamps;
        # IN_REVIEW over valid evidence refuses (no double stamp)
        mk("T-S5-ravi-R2", type_id="PDF-SEG-CONTEXT", lifecycle="IN_REVIEW",
           review_method="sample 5 claims from the pack, resolve each cite at its sha; pass only if <=1/5 wrong, with evidence",
           side_review={"by": "Context-agent", "verdict": "yes", "evidence": "checks 2/2 exit 0; sampled 5 claims: locked balloons exact, whole standards, wrong-count 0/5, cites in pack", "at": "2026-12-19T17:49:50+00:00"},
           side_reviews=[{"by": "Context-agent", "verdict": "yes", "at": "2026-12-19T17:49:50+00:00"}])
        stamp("T-S5-ravi-R2", "ravi-sprint1324", "yes",
              "sampled 5 claims vs pack blob 8961e061 cites @72882f85, 0/5 wrong: (1) Purpose; (2) index; (3) P10 balloon; (4) P12 balloon; (5) carry-in")
        fm, _ = jobs.read(jobs.inst_path("T-S5-ravi-R2"))
        assert fm["lifecycle"] == "IN_REVIEW" and fm["side_review"]["by"] == "ravi-sprint1324" \
            and any(s.get("superseded_reason") for s in fm["side_reviews"]); ok += 1  # trap re-stamp lands, old kept
        try: stamp("T-S5-ravi-R2", "ravi-sprint1324", "yes",
                   "sampled 5 claims vs pack blob 8961e061 cites @72882f85, 0/5 wrong: (1) a; (2) b; (3) c; (4) d; (5) e"); raise AssertionError("double-stamp")
        except SystemExit: ok += 1  # valid evidence never re-stamped
        # REG48 trap: DONE over gate-invalid (no-hex) side evidence re-stamps,
        # cross-review preserved byte-for-byte; hex-less re-stamp refuses;
        # DONE without a yes cross-review never re-stamps (revert's case)
        _cross = {"by": "ravi-Production-agent", "verdict": "yes",
                  "evidence": "sampled (1) P10 B078 (2) P11 B081 (3) P12 B082 (4) P13 B079 (5) verbatim; wrong 0/5; cites @b7665d70ee2b blobs resolved",
                  "at": "2026-12-19T22:12:47+00:00"}
        mk("T-S5-ravi-R3", type_id="PDF-SEG-DRAFT", lifecycle="DONE", claimed_by="TestB-1655",
           review_method="sample 5 panels from the draft, pass only if <=1/5 wrong, with evidence",
           side_review={"by": "TestB-agent", "verdict": "yes",
                        "evidence": "sampled claims: (1) P10 balloon, (2) P11 balloon, (3) axis_labels [], (4) purpose pack-verbatim, (5) briefs match; wrong-count 0/5; cites/blob/sha draft.json checked, checks 5/5",
                        "at": "2026-12-19T22:01:35+00:00"},
           side_reviews=[{"by": "TestB-agent", "verdict": "yes", "at": "2026-12-19T22:01:35+00:00"}],
           review=dict(_cross), reviewed_at="2026-12-19T22:12:47+00:00")
        try: stamp("T-S5-ravi-R3", "ravi-sprint1725", "yes",
                   "sampled 5 claims, 0/5 wrong, cites resolved: (1) P10; (2) P11; (3) P12; (4) P13; (5) briefs"); raise AssertionError("done-restamp-hexless")
        except SystemExit: ok += 1  # re-stamp without hex still unlandable, refused
        stamp("T-S5-ravi-R3", "ravi-sprint1725", "yes",
              "sampled 5 claims vs transcript blob b7665d70ee2b, 0/5 wrong: (1) P10 B078; (2) P11 B081; (3) P12 B082; (4) P13 B079; (5) briefs verbatim")
        fm, _ = jobs.read(jobs.inst_path("T-S5-ravi-R3"))
        assert fm["lifecycle"] == "DONE" and fm["review"] == _cross and fm["reviewed_at"] == "2026-12-19T22:12:47+00:00" \
            and fm["side_review"]["by"] == "ravi-sprint1725" \
            and any(s.get("superseded_reason") for s in fm["side_reviews"]) \
            and any("DONE->DONE side-review re-stamp" in h for h in fm["history"]); ok += 1  # DONE re-stamp lands, cross kept
        try: stamp("T-S5-ravi-R3", "ravi-sprint1725", "yes",
                   "sampled 5 claims vs transcript blob b7665d70ee2b, 0/5 wrong: (1) a; (2) b; (3) c; (4) d; (5) e"); raise AssertionError("done-double-stamp")
        except SystemExit: ok += 1  # valid DONE side evidence never re-stamped
        mk("T-S5-ravi-R4", type_id="PDF-SEG-DRAFT", lifecycle="DONE", claimed_by="TestB-1655",
           review_method="sample 5 panels from the draft, pass only if <=1/5 wrong, with evidence",
           side_review={"by": "TestB-agent", "verdict": "yes", "evidence": "sampled claims: (1) a, (2) b, (3) c, (4) d, (5) e; wrong-count 0/5; cites checked",
                        "at": "2026-12-19T22:01:35+00:00"})
        try: stamp("T-S5-ravi-R4", "ravi-sprint1725", "yes",
                   "sampled 5 claims vs transcript blob b7665d70ee2b, 0/5 wrong: (1) a; (2) b; (3) c; (4) d; (5) e"); raise AssertionError("done-no-cross")
        except SystemExit: ok += 1  # DONE with no cross-review to preserve refuses
        mk("T-P-pool-PROD", run_kind="production")
        try: stamp("T-P-pool-PROD", "Production-agent", "yes", "reran checks ok"); raise AssertionError("prod")
        except SystemExit: ok += 1  # production refused (seal path is jobs.review)
        mk("T-C-ravi-R1", lifecycle="CLAIMED")
        try: stamp("T-C-ravi-R1", "Context-agent", "yes", "reran checks ok"); raise AssertionError("claimed")
        except SystemExit: ok += 1  # not SUBMITTED refused
        mk("T-D-ravi-R1", lifecycle="DONE", review={"by": "Context-agent", "verdict": "yes", "evidence": "e", "at": "2026-12-16T23:05:00+00:00"}, reviewed_at="2026-12-16T23:05:00+00:00")
        revert("T-D-ravi-R1", "own-side stamp"); fm, _ = jobs.read(jobs.inst_path("T-D-ravi-R1"))
        assert fm["lifecycle"] == "IN_REVIEW" and "review" not in fm and fm["side_review"]["by"] == "Context-agent" and fm["reverted_reviews"]; ok += 1  # revert frees cross slot
        mk("T-E-ravi-R1", lifecycle="DONE", review={"by": "noema-tldr1900", "verdict": "yes", "evidence": "e", "at": "2026-12-16T23:05:00+00:00"})
        try: revert("T-E-ravi-R1", "x"); raise AssertionError("cross")
        except SystemExit: ok += 1  # real cross-review never reverted
        mk("T-F-noema-R1", lifecycle="DONE", review={"by": "ravi-Context-agent", "verdict": "yes", "evidence": "e", "at": "2026-12-16T23:05:00+00:00"})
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
        mk("T-H-ravi-R1", lifecycle="DONE", review={"by": "Context-agent", "verdict": "yes", "evidence": "e", "at": "2026-12-16T23:05:00+00:00"})
        open(tl, "w").write("[LANE TLDR] Context 1900\npicked: T-H-ravi-R1 review fallback\n")
        open(rs, "w").write("[LANE RESPONSE] Context 1900\ndecision: accept\n")
        assert any("own-side" in e for e in check(tl, rs)); ok += 1  # own-side DONE flagged
        mk("T-P-pool-PROD", run_kind="production")
        open(tl, "w").write("[LANE TLDR] Production 1900\npicked: T-P-pool-PROD\n")
        assert any("production" in e for e in check(tl, rs)); ok += 1  # production accept not DONE flagged
        # tldr0753: review pick accept unstamped names jobs.py review, not side_review stamp
        mk("T-R-noema-R1", lifecycle="SUBMITTED")
        open(tl, "w").write("picked: T-R-noema-R1 (T@v1) review\n"); open(rs, "w").write("decision: accept\n")
        _e = check(tl, rs); assert _e and "jobs.py review T-R-noema-R1" in _e[0] and "side_review.py stamp" not in _e[0]; ok += 1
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
        # evasion plants: case/garbage shapes must not certify a side review
        mk("T-P5-ravi-PROD", run_kind="Production")
        try: stamp("T-P5-ravi-PROD", "Context-agent", "yes", "reran checks ok"); raise AssertionError("prod-case")
        except SystemExit: ok += 1  # production case variant still production
        mk("T-P6-ravi-R1", run_kind="prod")
        try: stamp("T-P6-ravi-R1", "Context-agent", "yes", "reran checks ok"); raise AssertionError("kind-garbage")
        except SystemExit: ok += 1  # unreadable run_kind refuses, never guesses test
        mk("T-M2-ravi-R1")
        try: stamp("T-M2-ravi-R1", " context-1800 ", "yes", "reran checks ok"); raise AssertionError("maker-case")
        except SystemExit: ok += 1  # maker case/pad variant is still the maker
        mk("T-V2-ravi-R1")
        try: stamp("T-V2-ravi-R1", "Context-agent", "maybe", "reran checks ok"); raise AssertionError("verdict-garbage")
        except SystemExit: ok += 1  # garbage verdict is not a yes
        mk("T-X2-ravi-R1")
        try: stamp("T-X2-ravi-R1", "noema-Reviews-agent", "yes", "reran checks ok"); raise AssertionError("cross-stamp")
        except SystemExit: ok += 1  # other side's stamp is cross-review, not side_review
        mk("T-G2-ravi-R1")
        open(tl, "w").write("picked: none\nPicked: T-G2-ravi-R1\n")
        open(rs, "w").write("decision: blocked\n**decision:** Accept\n")
        assert check(tl, rs); ok += 1  # duplicate/case/bold decision+picked shapes bind
        mk("T-SK-ravi-R1"); mk("T-SK-noema-R1")
        open(tl, "w").write("picked: none (SKIPPED T-SK-ravi-R1 own-side SUBMITTED, T-SK-noema-R1 side noema)\n")
        open(rs, "w").write("decision: accept\n")
        assert not check(tl, rs) and picked_ids("picked: **none** - SKIPPED T-SK-ravi-R1") == []; ok += 1  # A-120: ids named on a picked:none line are skips, not picks
        mk("T-L2-ravi-R1", lifecycle="IN_REVIEW", side_review={"by": "NotContext-agent", "verdict": "yes"})
        open(tl, "w").write("picked: T-L2-ravi-R1\n"); open(rs, "w").write("decision: accept\n")
        assert check(tl, rs); ok += 1  # lane name as substring of another lane is not this lane
        mk("T-W2-ravi-R1", lifecycle=" submitted ", run_kind="Test", side_review="yes")
        w = waiting(); assert "T-W2-ravi-R1" in w["not_side_reviewed"]; ok += 1  # case variants counted, string side_review no crash
        mk("T-N2-ravi-R1", lifecycle="DONE", review={"by": "Context-agent", "verdict": "no", "evidence": "e", "at": "2026-12-16T23:05:00+00:00"})
        try: revert("T-N2-ravi-R1", "x"); raise AssertionError("revert-no")
        except SystemExit: ok += 1  # rejected review never reverts to waiting cross-review
        mk("T-R2-ravi-R1", lifecycle="DONE", review="yes")
        try: revert("T-R2-ravi-R1", "x"); raise AssertionError("revert-string")
        except SystemExit: ok += 1  # string review refuses named, no crash
        # A-1428 plants: stamp fails closed on wrong-side / unattributable by-agent
        for _iid, _by, _verdict in (
                ("T-W1-noema-R1", "Reviews-agent", "yes"),      # REG39-R replay: ambiguous lane
                ("T-W2-noema-R1", "Context-agent", "yes"),      # ravi-only lane on noema
                ("T-W3-noema-R1", "TestB-agent", "yes"),
                ("T-W3b-noema-R1", "Production-agent", "yes"),
                ("T-W4-ravi-R1", "Execute-agent", "yes"),       # noema-only lane on ravi
                ("T-W4b-ravi-R1", "Forward-agent", "yes"),
                ("T-W5-ravi-R1", "Learning-agent", "yes"),      # ambiguous, both sides
                ("T-W6-noema-R1", "Reviews-agent", "no"),       # verdict no refuses too
                ("T-W7-noema-R1", "ravi-Execute-agent", "yes")):  # contradictory id
            mk(_iid)
            try: stamp(_iid, _by, _verdict, "reran checks, ok"); raise AssertionError(_iid)
            except SystemExit: ok += 1
            assert jobs.read(jobs.inst_path(_iid))[0]["lifecycle"] == "SUBMITTED"; ok += 1  # refusal mutates nothing
        mk("T-W8-noema-R1", lifecycle="DONE", review={"by": "Reviews-agent", "verdict": "yes", "evidence": "e", "at": "2026-12-16T23:05:00+00:00"})
        try: revert("T-W8-noema-R1", "x"); raise AssertionError("revert-ambiguous")
        except SystemExit: ok += 1  # unattributable review never reverts into side_review
        mk("T-W9-noema-R1"); stamp("T-W9-noema-R1", "Execute-agent", "yes", "reran checks, ok")
        assert jobs.read(jobs.inst_path("T-W9-noema-R1"))[0]["lifecycle"] == "IN_REVIEW"; ok += 1  # own unique lane passes
        mk("T-W10-noema-R1"); stamp("T-W10-noema-R1", "noema-Reviews-agent", "yes", "reran checks, ok")
        assert jobs.read(jobs.inst_path("T-W10-noema-R1"))[0]["lifecycle"] == "IN_REVIEW"; ok += 1  # side-prefixed ambiguous lane passes
        mk("T-W11-ravi-R1"); stamp("T-W11-ravi-R1", "Production-agent", "yes", "reran checks, ok")
        assert jobs.read(jobs.inst_path("T-W11-ravi-R1"))[0]["lifecycle"] == "IN_REVIEW"; ok += 1  # ravi lane prefix recognised
        mk("T-W12-ravi-R1"); stamp("T-W12-ravi-R1", "ravi-Reviews-agent", "yes", "reran checks, ok")
        assert jobs.read(jobs.inst_path("T-W12-ravi-R1"))[0]["lifecycle"] == "IN_REVIEW"; ok += 1
        # REG53 plant: noema-named Ravi-run second copy side-stamps by its Ravi lane
        mk("T-W13-noema-REG53", claimed_by="Context-1828",
           run_by_other_side="ravi-Context Ravi-only second copy (Hadi 2026-12-19 16:42), claimable 1m",
           paired_makers=["Context", "Production"])
        stamp("T-W13-noema-REG53", "Context-agent", "yes", "reran checks, ok")
        assert jobs.read(jobs.inst_path("T-W13-noema-REG53"))[0]["lifecycle"] == "IN_REVIEW"; ok += 1  # Ravi second copy: side stamp allowed
        mk("T-W14-noema-R1", claimed_by="Context-1828")  # no second-copy mark: still wrong-side
        try: stamp("T-W14-noema-R1", "Context-agent", "yes", "reran checks, ok"); raise AssertionError("unmarked")
        except SystemExit: ok += 1
        # REG53 restamp-cross plants: DONE over an input-producer stamp
        # restamps by an independent reviewer, prior preserved; an eligible
        # prior stamp and an input-producer reviewer both refuse.
        mk("T-DEP-ravi-R1", lifecycle="DONE", claimed_by="TestB-0850", maker_run="TestB-0850")
        mk("T-RC-noema-REG53", lifecycle="DONE", claimed_by="Context-1828", maker_run="Context-1828",
           depends_on_instances=["T-DEP-ravi-R1"],
           review={"by": "ravi-testb-agent", "verdict": "yes", "evidence": "sampled 5 claims, 0/5 wrong, cite c0e021955a24", "at": "2026-12-19T23:43:32+00:00"})
        try: restamp_cross("T-RC-noema-REG53", "TestB-agent", "yes", "sampled 5 claims, 0/5 wrong, cite c0e021955a24"); raise AssertionError("rc-producer")
        except SystemExit: ok += 1  # input-producer lane cannot restamp either
        print(restamp_cross("T-RC-noema-REG53", "ravi-Reviews-agent", "yes",
                            "sampled 5 claims vs transcript c0e021955a24, 0/5 wrong: (1) P5 silent (2) P6 balloons (3) P7 reveal (4) labels (5) map"))
        fm, _ = jobs.read(jobs.inst_path("T-RC-noema-REG53"))
        assert fm["lifecycle"] == "DONE" and fm["review"]["by"] == "ravi-Reviews-agent" \
            and fm["reverted_reviews"][-1]["by"] == "ravi-testb-agent"; ok += 1  # ineligible stamp replaced, prior kept
        try: restamp_cross("T-RC-noema-REG53", "ravi-Production-agent", "yes", "sampled 5 claims, 0/5 wrong, cite c0e021955a24"); raise AssertionError("rc-eligible")
        except SystemExit: ok += 1  # eligible DONE stamp never restamps
        # A-1588 plant: deadline-fallback DONE by a non-maker own-side lane
        # (reviewed_by_fallback recorded, evidence-bearing) is a closed review,
        # not an own-side stamp to revert. Maker-lane / evidence-less /
        # mismatched fallback marks still flag.
        _fb = {"by": "ravi-testb-agent", "verdict": "yes",
               "evidence": "reran checks, sampled claims vs cite c0e021955a24, 0/5 wrong",
               "at": "2026-12-20T04:24:00+00:00"}
        mk("T-FB-ravi-R1", lifecycle="DONE", claimed_by="Context-2300", review=dict(_fb),
           reviewed_by_fallback="testb after 31m deadline")
        open(tl, "w").write("picked: T-FB-ravi-R1 review fallback\n"); open(rs, "w").write("decision: accept\n")
        assert check(tl, rs) == []; ok += 1  # A-1588: fallback DONE accepted
        mk("T-FB-ravi-R2", lifecycle="DONE", claimed_by="TestB-2300", review=dict(_fb),
           reviewed_by_fallback="testb after 31m deadline")
        open(tl, "w").write("picked: T-FB-ravi-R2 review fallback\n")
        assert check(tl, rs); ok += 1  # maker-lane fallback stamp still flags
        mk("T-FB-ravi-R3", lifecycle="DONE", claimed_by="Context-2300",
           review=dict(_fb, evidence="ok"), reviewed_by_fallback="testb after 31m deadline")
        open(tl, "w").write("picked: T-FB-ravi-R3 review fallback\n")
        assert check(tl, rs); ok += 1  # evidence-less fallback stamp still flags
        mk("T-FB-ravi-R4", lifecycle="DONE", claimed_by="Context-2300", review=dict(_fb),
           reviewed_by_fallback="production after 31m deadline")
        open(tl, "w").write("picked: T-FB-ravi-R4 review fallback\n")
        assert check(tl, rs); ok += 1  # fallback mark naming another lane still flags
        # A-1580 plant: a CRITIQUE pick on a not-yet-run instance (PENDING/
        # HELD/CLAIMABLE) has no run to stamp; accept resp is clean. The same
        # pick shape on a SUBMITTED run, or a plain pick on PENDING, still flags.
        for _lc in ("PENDING", "HELD", "CLAIMABLE"):
            mk("T-CQ-noema-R1", lifecycle=_lc)
            open(tl, "w").write("picked: CRITIQUE T-CQ-noema-R1 pass 1 — clean\n")
            open(rs, "w").write("decision: accept\n")
            assert check(tl, rs) == [], _lc; ok += 1  # A-1580: critique pick exempt
        mk("T-CQ-noema-R2", lifecycle="PENDING")
        open(tl, "w").write("picked: CRITIQUE-FALLBACK T-CQ-noema-R2 pass 2 — clean\n")
        assert check(tl, rs) == []; ok += 1  # approval-deadline critique exempt too
        mk("T-CQ-noema-R3", lifecycle="SUBMITTED")
        open(tl, "w").write("picked: CRITIQUE T-CQ-noema-R3 pass 1 — clean\n")
        assert check(tl, rs); ok += 1  # critique word never exempts a real run
        mk("T-CQ-noema-R4", lifecycle="PENDING")
        open(tl, "w").write("picked: T-CQ-noema-R4\n")
        assert check(tl, rs); ok += 1  # plain pick on PENDING still flags (no stamp exists)
        # A-1591 plants: maker-lane stamp labelled non-independent (name
        # variants), non-maker accepted independent, placeholder/unverified
        # evidence hex refused, pin-prefix hex accepted.
        _pin = "c7d725b74b41d4bbfcaa3c75454fad1f7f10cee22ad261cb6072acdc65815c55"
        _ev = "sampled 5 claims 0/5 wrong: (1) a (2) b (3) c (4) d (5) e; cite c7d725b7"
        for _iid, _maker, _by, _ind in (
                ("T-A1591-ravi-R56", "Production-2331", "Production-agent", False),
                ("T-A1591-ravi-R57", "Production-2331", "ravi-Production-agent", False),
                ("T-A1591-ravi-R58", "TestB-2335", "TestB-agent", False),
                ("T-A1591-ravi-R59", "TestB-2335", "ravi-testb-agent", False),
                ("T-A1591-ravi-R60", "Production-2331", "Context-agent", True),
                ("T-A1591-ravi-R61", "Production-2331", "ravi-Reviews-agent", True)):
            mk(_iid, claimed_by=_maker, maker_run=_maker, pdf_sha256=_pin,
               review_method="sample 5 claims from report; pass only if <=1/5 wrong, with evidence")
            stamp(_iid, _by, "yes", _ev)
            fm, _ = jobs.read(jobs.inst_path(_iid))
            assert fm["side_review"]["independent"] is _ind, (_iid, fm["side_review"]); ok += 1
            assert fm["side_reviews"][-1]["independent"] is _ind; ok += 1
        assert is_maker_lane({"claimed_by": "Production-2331"}, "Production-agent") \
            and is_maker_lane({"maker_run": "TestB-2335"}, "ravi-TestB-agent") \
            and not is_maker_lane({"claimed_by": "Production-2331"}, "Context-agent"); ok += 1
        for _bad_ev in ("sampled 5 claims 0/5 wrong: (1) a (2) b (3) c (4) d (5) e; cite abcdef12 resolved",
                        "sampled 5 claims 0/5 wrong: (1) a (2) b (3) c (4) d (5) e; cite 1234abcd resolved"):
            mk("T-A1591-ravi-R62", claimed_by="Production-2331", maker_run="Production-2331",
               pdf_sha256=_pin, review_method="sample 5 claims; pass only if <=1/5 wrong")
            try: stamp("T-A1591-ravi-R62", "Production-agent", "yes", _bad_ev); raise AssertionError(_bad_ev)
            except SystemExit: ok += 1  # placeholder / unverified hex refused, nothing stamped
            assert jobs.read(jobs.inst_path("T-A1591-ravi-R62"))[0]["lifecycle"] == "SUBMITTED"; ok += 1
        mk("T-A1591-ravi-R63")  # no pins on instance: placeholder still refuses
        try: stamp("T-A1591-ravi-R63", "Context-agent", "yes", "reran checks, cite abcdef12 resolved"); raise AssertionError("placeholder-nopin")
        except SystemExit: ok += 1
        assert evidence_hex_refusal({"pdf_sha256": _pin}, _ev) is None \
            and evidence_hex_refusal({"pdf_sha256": _pin}, "cite ba80e725 blob") is not None \
            and evidence_hex_refusal({}, "cite ba80e725 blob") is None; ok += 1  # pin-prefix ok; external-only refused when pins exist
        assert by_side("Context-agent") == "ravi" and by_side("testb-1655") == "ravi" \
            and by_side("Production-agent") == "ravi" and by_side("Execute-agent") == "noema" \
            and by_side("Reviews-agent") == "" and by_side("ravi-Context-agent") == "ravi" \
            and by_side("noema-Execute-agent") == "noema" and by_side("ravi-Execute-agent") == "" \
            and by_side("") == "" and by_side(None) == ""; ok += 1  # attribution table
    finally:
        jobs.INST = old; shutil.rmtree(d, ignore_errors=True)
    print(f"side_review selftest {ok}/{ok} PASS"); return 0

def main():
    ap = argparse.ArgumentParser(); s = ap.add_subparsers(dest="cmd", required=True)
    x = s.add_parser("stamp"); x.add_argument("instance"); x.add_argument("--by", required=True)
    x.add_argument("--verdict", choices=["yes", "no"], required=True); x.add_argument("--evidence", required=True)
    x = s.add_parser("revert"); x.add_argument("instance"); x.add_argument("--reason", required=True)
    x = s.add_parser("restamp-cross"); x.add_argument("instance"); x.add_argument("--by", required=True)
    x.add_argument("--verdict", choices=["yes", "no"], required=True); x.add_argument("--evidence", required=True)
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
    elif a.cmd == "restamp-cross": print(restamp_cross(a.instance, a.by, a.verdict, a.evidence))
    elif a.cmd == "check":
        try: e = check(a.tldr, a.resp)
        except OSError as ex: sys.exit(f"side-review check refused: unreadable {ex.filename}: {ex.strerror}")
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
