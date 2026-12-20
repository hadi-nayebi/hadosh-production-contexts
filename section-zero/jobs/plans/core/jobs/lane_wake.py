#!/usr/bin/env python3
"""lane_wake.py — what a side chat runs at the start of its TLDR wake (generic, video-agnostic).

  lane_wake.py --lane context --worker context-0145 [--tags pdf] [--claim]

1. kill-scan     : anything past kill_at -> KILLED (reported, never silently continued)
2. readiness     : PENDING/HELD -> CLAIMABLE where inputs are ready
3. own state     : this lane's RUNNING/CLAIMED/BLOCKED instances (A-445: one live job from an
                   earlier session no longer blocks the lane; a second parallel claim is
                   allowed up to LIVE_CAP=2 live, same-worker or cap reached = finish first)
4. next          : the next CLAIMABLE instance for this lane (deadline, then smallest)
5. --claim       : claim it and print the INSTRUCTION INJECTION: instance objective, targets,
                   kill time, lane overlay (plans/job_types/lanes/<lane>.md if present), type body
Exit codes: 0 = claimed/printed · 3 = nothing claimable · 4 = candidates exist but all skipped (side/standards; see SKIPPED) · 5 = own live job(s) at cap / same worker, finish first · 2 = usage.
Injection pipeline: INJECTORS (instance, history, lane+role overlay, standards) in fixed order, headed by one INJECTED: manifest line.
EDITING THIS FILE (A-96/C188): never edit lane_wake.py in place -- lanes import it every wake and a
half-written file is an IndentationError in a live lane (Production 2205). Edit a copy beside it
(lane_wake.py.candidate), run its --selftest, then `python3 core/jobs/lane_wake.py --promote
core/jobs/lane_wake.py.candidate`: compile-gated, temp+fsync+os.replace, dest never truncated.
"""
import os, sys, argparse, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import jobs, history, json as _j
import production_holds   # C173 production hold (read in pick)


def atomic_promote(candidate, dest=None):
    """A-96/C188: replace dest (default: this file) with candidate atomically.
    The candidate is compile-gated first, then copied to a temp file in dest's
    directory, fsynced and os.replace()d over dest, so a lane importing dest
    at any instant sees the whole old file or the whole new one, never a
    half-written edit. Any failure leaves dest byte-identical. Returns
    (ok, detail). Editing dest in place is the fault this replaces."""
    import tempfile
    dest = os.path.abspath(dest or __file__)
    if os.path.abspath(candidate) == dest:
        return False, "candidate is dest itself: edit a copy, then promote it (in-place edit is the A-96 fault)"
    try:
        with open(candidate, "rb") as fh: data = fh.read()
    except OSError as e:
        return False, f"candidate unreadable, {dest} untouched: {e}"
    try:
        compile(data, dest, "exec")
    except SyntaxError as e:
        return False, f"candidate does not compile, {dest} untouched: {e}"
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(dest), prefix=".lane_wake.promote-", suffix=".py")
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(data); fh.flush(); os.fsync(fh.fileno())
        try: os.chmod(tmp, os.stat(dest).st_mode)
        except OSError: pass
        os.replace(tmp, dest)
    except OSError as e:
        try: os.unlink(tmp)
        except OSError: pass
        return False, f"promote failed, {dest} untouched: {e}"
    return True, f"promoted {candidate} -> {dest} atomically ({len(data)} bytes, compile-gated)"


def standards_for(fm):
    """(path, {group: value}) from env / instance fill / the instance's pinned STANDARDS source / video.json.
    Both shapes: {standards:{...}} and groups-at-top-level (Context 2340 BLOCKED on this, 2026-12-15 23:40)."""
    pinned = next((x["path"] for x in (fm.get("source") or []) if isinstance(x, dict) and "STANDARDS" in x.get("path", "")), None)
    vj = os.environ.get("JOBS_VIDEO_JSON") or fm.get("video_json") or pinned or "video.json"
    try: doc = _j.load(open(vj))
    except OSError:
        if not (os.environ.get("JOBS_VIDEO_JSON") or fm.get("video_json") or pinned):
            raise OSError(f"no STANDARDS source pinned in instance fill and no video_json (mint fault, TLDR-1337; bare fallback {vj!r} absent)")
        raise
    return vj, doc.get("standards") or {k: v for k, v in doc.items() if not k.startswith("_")}


# ── the picker: one place that decides WHAT a side-chat worker gets (Hadi 2026-12-15 23:50: "an important hub… keep it objectively correct")
OPEN = ("CLAIMED", "RUNNING")            # live work; own BLOCKED is reported, the agent owns it (2330 stall)
# LIVE_CAP source (A-458, 2026-12-17): ruling A-445 (sprint 16:02 EST) -- a lane with
# one live job must still pick a second claimable job (parallel claim, or the live job
# deadline-reclaims); cap 2 is exactly that shape: one running + one parallel. No cap
# was measured wrong the same day: 16:34-16:47 EST four pre-claims sat unworked while
# lanes took other jobs (claims accumulate, work does not); at cap 2, lanes
# Context/TestB/Production finished 4 jobs by 17:00 EST. Plants 203/204/205 pin all
# three behaviours (1 live other-worker picks; same-worker finish-first; 2 live cap).
LIVE_CAP = 2                             # A-445/A-458: max live (CLAIMED/RUNNING) jobs per lane before FINISH-OWN-FIRST (source above)

def live_pick_block(live_entries, worker, cap=LIVE_CAP):
    """A-445 (2026-12-17): TestB picked none because its own live job
    PDF-FRESH-CHECK-U12-ravi-R101 (CLAIMED TestB-1555, kill_at +20m) blocked
    the whole lane at exit 5 while claimable work sat waiting; busy lanes
    fell to 3. One live job from an EARLIER session of this lane no longer
    blocks: the lane takes a second parallel claim (the live job still
    deadline-reclaims via kill_scan at kill_at, and the wake output names
    it so the agent can finish it first). Still blocked (exit 5) when the
    live job is THIS worker's own claim (in-session re-pick = finish it)
    or the lane already holds `cap` live jobs (no unbounded accumulation).
    live_entries = [(instance_id, claimed_by)] already filtered to OPEN.
    Returns the block reason, or None = pick may proceed."""
    if not live_entries: return None
    own = [i for i, by in live_entries if by == worker]
    if own: return f"own live job {', '.join(own)} claimed by this worker {worker}"
    if len(live_entries) >= cap:
        return (f"lane already holds {len(live_entries)} live jobs (cap {cap}): "
                + ", ".join(f"{i} by {by}" for i, by in live_entries))
    return None

def side_of(fm):
    """Explicit `side`, else read from the instance id (-ravi- / -noema-), else None. Unknown never passes a --side filter."""
    if fm.get("side"): return fm["side"]
    iid = fm.get("instance_id", "")
    for s in ("ravi", "noema"):
        if f"-{s}-" in iid or iid.endswith(f"-{s}"): return s
    return None

def own_live_entries(insts, lane, side=None):
    """W10 (2026-12-17 16:28): this lane's CLAIMED/RUNNING/BLOCKED entries, side-aware.
    Reviews and Learning exist on BOTH leads' lane maps, so claimed_by prefix alone
    made Noema's Reviews claims (PDF-FRESH-CHECK-U10-noema-R14 by Reviews-1452,
    PDF-LEGIBILITY-U14-noema-R13 by Reviews-1558) fill Ravi Reviews' LIVE_CAP and
    exit 5 FINISH OWN FIRST while Ravi Reviews held nothing and D64 other-side
    rounds sat >=30m unclaimed. A sided lane counts only its own side's instances,
    plus pool/unknown (fail closed: cannot prove the other side owns the claim)
    and other-side instances this side is running under the claim deadline
    (run_by_other_side '<side>-<lane> ...', side field kept). insts = all_inst()
    triples. Returns [(instance_id, lifecycle, claimed_by)]. Pure: selftest plants it."""
    out = []
    for _p, fm, _b in insts:
        if fm.get("lifecycle") not in OPEN + ("BLOCKED",): continue
        by = fm.get("claimed_by") or ""
        if by.split("-")[0] != lane: continue
        if side in ("ravi", "noema"):
            s = side_of(fm)
            if s in ("ravi", "noema") and s != side \
                    and not str(fm.get("run_by_other_side") or "").startswith(side + "-"):
                continue   # the other lead's same-named lane holds this, not us
        out.append((fm["instance_id"], fm["lifecycle"], by))
    return out

def _side_review_yes(fm):
    """A-732 mirror (jobs._review_gate): a TEST run closes DONE only with
    own-side side_review yes (by + evidence + verdict yes/true) already on
    the instance; production/adopted seal by review only. tldr0753/A-171:
    the picker offered other-side SUBMITTED runs (RAISE10-U7-noema-R23,
    FRESH-CHECK-U7-noema-R42) for cross-review before that stamp existed,
    the resp accepted, jobs.py review refused exit 1, the instance stayed
    SUBMITTED and the picker re-offered the same review every wake
    (Context 0747/0751/0754/0759). Offer cross/fallback review only when
    the closing stamp can actually land; own side stamps first."""
    if str(fm.get("run_kind") or "test").strip().lower() in ("production", "adopted"):
        return True
    sr = fm.get("side_review")
    return (isinstance(sr, dict) and bool(str(sr.get("by") or "").strip())
            and bool(str(sr.get("evidence") or "").strip())
            and str(sr.get("verdict")).strip().lower() in ("yes", "true"))

def reassigned_review_cands(insts, have, tags=None):
    """W10 (2026-12-17 16:38): deadline-reassigned SUBMITTED/IN_REVIEW runs offered
    to any non-maker lane (REVFALLBACK-0034), honouring --tags like every other
    candidate feed. Before, the reassigned append in main() skipped the tag check
    the role-fit feed applies, so Teamwork --tags forward (builder lane routed to
    ASSEMBLE builds) was still handed the overdue FRESH-CHECK review and claimed
    nothing. No tags = unchanged. Returns pick_all-shaped tuples. Pure."""
    want = set(tags.split(",")) if isinstance(tags, str) and tags else set(tags or [])
    return [(fm.get("deadline") or "9999", fm.get("estimated_minutes", 10), fm["instance_id"], p, fm, body)
            for p, fm, body in insts if fm.get("lifecycle") in ("SUBMITTED", "IN_REVIEW")
            and fm.get("reassigned_to") in jobs.FALLBACK_TARGETS and not fm.get("review")
            and _side_review_yes(fm)   # A-732: fallback DONE also needs own-side stamp first
            and fm.get("instance_id") not in have
            and (not want or want <= set(fm.get("filter_tags") or []))]

_LEAD_LANES = {}
def lead_lanes(side):
    """Lane names in one lead's map (job_types/lanes/lanes.<side>.yaml chats).
    Empty when unreadable: callers fail closed."""
    if side not in _LEAD_LANES:
        names = set()
        try:
            txt = open(os.path.join(HERE, "..", "..", "job_types", "lanes",
                                    f"lanes.{side}.yaml")).read()
            in_chats = False
            for line in txt.splitlines():
                if line.startswith("chats:"): in_chats = True; continue
                if in_chats:
                    if line and not line[0].isspace(): break
                    m = __import__("re").match(r"\s{2}([A-Za-z][A-Za-z0-9]*):", line)
                    if m: names.add(m.group(1))
        except OSError:
            names = set()
        _LEAD_LANES[side] = names
    return _LEAD_LANES[side]

def standards_gate(fm):
    """None if the instance can run, else the reason it can't (checked BEFORE claim, never after)."""
    req = fm.get("standards_groups") or fm.get("requires_standards") or []
    if not req: return None
    try: vj, std = standards_for(fm)
    except Exception as e: return f"standards unreadable ({e})"
    miss = [k for k in req if k not in std]
    return f"standards missing in {vj}: {miss}" if miss else None

# D21/D22 (Hadi 2026-12-16 03:13): a graduated type's remaining instances for the video are minted as
# run_kind: production and picked continuously by a production lane. Test-first fallback (03:59):
# a test lane picks its best test instance first and only when none is pickable may it take a
# graduated production instance, so lanes never idle beside waiting production. The Production
# lane takes production first; when none is pickable (production caught up) it falls back to its
# side's test rounds, held-type calibration first (MAIN-1905r, Hadi 19:00). Production never outranks test
# on a test lane.
# A production instance runs only when its type is graduated in the star ledger AND its pinned
# type_version IS the graduated version: the version the last star (confirmation) round ran.
# NOT versions_since_last_star: that list is first-seen-in-git timing and, when a type file
# landed late, includes the confirmation version itself (SEGMENT [16], DRAFT [14] at 03:44),
# which refused every production job; it also misses bumps it never saw (CONTEXT v11).
LEDGER = os.path.join(HERE, "..", "..", "job_types", "_plan_jobs", "star_ledger.json")

def _graduated_version(j):
    """Graduated version from the ledger (A-1505: highest version a counted
    both-pass round proved; stars[] caps at five, so stars[-1] lagged the
    type stamp on 7/11 types). Fallback for pre-A-1505 ledgers: version the
    last star round ran, else None."""
    gv = j.get("graduated_version")
    if isinstance(gv, int) and gv > 0:
        return str(gv)
    runs = {r.get("instance"): str(r.get("version")) for r in j.get("runs") or []}
    for r in reversed([r for r in j.get("rounds") or [] if r.get("result") == "star"]):
        vers = {runs[i] for i in (r.get("ravi"), r.get("noema")) if i in runs}
        if len(vers) == 1: return vers.pop()
        if vers: return None   # a star round on two versions proves neither: fail closed
    stars = j.get("stars") or []
    return str(stars[-1]["version_ravi"]) if stars and stars[-1].get("version_ravi") else None

def graduated_types(path=None):
    """{type: graduated version} for graduated types, from the star ledger (one numbers source).
    Graduated with no derivable version, or an unreadable ledger, = absent (fail closed)."""
    try: doc = _j.load(open(path or LEDGER))
    except Exception: return {}
    out = {}
    for j in doc.get("jobs") or []:
        if j.get("graduated") is True:
            v = _graduated_version(j)
            if v: out[j["type"]] = v
    return out

def run_kind_gate(fm, run_kind, grads):
    """None if this lane may run the instance, else why not. run_kind None = a test lane.
    Ordering (test before production fallback) is pick()'s job, not this gate's."""
    rk = fm.get("run_kind") or "test"
    if rk not in ("test", "production"): return f"run_kind {rk!r} unknown (test|production)"
    if str(fm.get("instance_id", "")).endswith("-PROD") and rk != "production":
        # queueR181 Panel PROD mint omitted run_kind, so a test lane ran an ungraduated
        # production job as a test round (Context-0356, 03:57): a -PROD id without the
        # field is a mint fault, refused everywhere until the mint is fixed.
        return "instance id ends -PROD but run_kind is not production (mint fault): refused"
    if run_kind == "production" and rk != "production":
        return "test run: a production lane never picks test rounds"
    if rk == "production":
        t = fm.get("type_id")
        if t not in grads: return f"type {t} not graduated (star ledger): production refused"
        if str(fm.get("type_version")) != grads[t]:
            return (f"type {t}@v{fm.get('type_version')} is not the graduated version v{grads[t]} "
                    f"(post-graduation bump, unproven): confirm it before production")
    return None

def lane_run_kind(lane, flag, cfgs=None):
    """Effective run_kind for a lane: the lanes.*.yaml chat entry may pin it (Production lane); a flag that
    contradicts the pin is a usage error (returns (None, reason)); no pin = the flag as given."""
    import glob, yaml
    if cfgs is None:
        cfgs = [yaml.safe_load(open(f)) or {} for f in glob.glob(os.path.join(jobs.TYPES, "lanes", "lanes.*.yaml"))]
    pins = {(c.get("chats") or {}).get(lane, {}).get("run_kind") for c in cfgs} - {None}
    if len(pins) > 1: return None, f"lane {lane} pinned to several run_kinds {sorted(pins)}"
    pin = next(iter(pins), None)
    if pin and flag and flag != pin: return None, f"lane {lane} is pinned run_kind {pin}; --run-kind {flag} refused"
    return (flag or pin), None

def in_pool(fm):
    """D28(a) ONE production pool (Hadi 2026-12-16 12:47). Production minted by EITHER side is offered
    to every lane whose role fits; claim lock + fresh-git claim check decide. Test rounds stay
    side-owned; a side-less production instance still passes neither side (wake2348 fail-closed)."""
    return fm.get("run_kind") == "production" and side_of(fm) in ("ravi", "noema", "pool")

def _review_wait_min(fm, now=None):
    """Minutes since submit (done_at, else the history transition into the current
    lifecycle -- review_deadline.submitted_at's rule), or None when unproven.
    An unparseable stamp never promotes: age unproven, build order stands."""
    import datetime as _dt
    t = None
    if fm.get("done_at"):
        try: t = jobs.parse_t(str(fm["done_at"]).replace("Z", "+00:00"))
        except Exception: t = None
    if t is None:
        for h in reversed(fm.get("history") or []):
            parts = str(h).split()
            if len(parts) >= 2 and parts[1].endswith("->" + str(fm.get("lifecycle"))):
                try: t = jobs.parse_t(parts[0].replace("Z", "+00:00"))
                except Exception: return None
                break
    if t is None: return None
    if t.tzinfo is None: t = t.replace(tzinfo=_dt.timezone.utc)
    now = now or jobs.now()
    if isinstance(now, str): now = _dt.datetime.fromisoformat(now.replace("Z", "+00:00"))
    if now.tzinfo is None: now = now.replace(tzinfo=_dt.timezone.utc)
    return (now - t).total_seconds() / 60

def cross_review_refusal(fm, lane, reader=None, now=None):
    """A-1564/A-1566 (REG62/REG63, 2026-12-19 21:26-21:37): ONE eligibility
    rule for every cross-review offer, whatever the reassignment mark.
    Before, the other-side branch checked input-producers only when
    reassigned_to was a FALLBACK_TARGET, so a check-review-reassigned
    copy (REG62-noema) was offered to TestB, which had claimed its
    depends_on_instances; the ravi-side branch never checked the
    partner copy, so REG62-ravi was offered to Context, which ran the
    noema partner; and no branch read the live review_claim, so
    Production stamped REG62-noema DONE while TestB's offered
    cross-review was running (review_choice offset cannot serialise
    lanes waking at different times). Refuses: a live review_claim by
    another lane (atomic allocation: banner makes the reviewer take
    jobs.py review-claim first, which refuses under a live claim),
    paired_makers (either copy, with or without run_by_other_side),
    maker lane + input-producer lanes (jobs.fallback_refusal), and
    the lane that claimed the partner copy. reader(iid)->fm plants
    deps/partner in selftest; default reads the instance files.
    Deterministic check-review reassignment itself is untouched: an
    eligible lane is still offered a check-review-reassigned copy."""
    if not lane: return None
    lt = str(lane).lower()
    _at = now
    if isinstance(_at, str):
        import datetime as _dt
        try: _at = _dt.datetime.fromisoformat(_at.replace("Z", "+00:00"))
        except Exception: _at = None
    _rc = jobs._live_review_claim(fm, at=_at)
    if _rc and jobs._lane_tok(_rc.get("by")) != lt:
        return (f"review already claimed by {_rc.get('by')} until {_rc.get('expires')} "
                f"(live review_claim): second offer withdrawn, never double-assigned")
    if lt in {jobs._lane_tok(m) for m in (fm.get("paired_makers") or [])} - {""}:
        return "this lane ran a copy of this round (paired_makers); its review must come from a lane that ran neither copy"
    _fr = jobs.fallback_refusal(fm, f"{lane}-agent", reader=reader)
    if _fr: return _fr
    iid = str(fm.get("instance_id") or "")
    _other = "noema" if "-ravi-" in iid else "ravi" if "-noema-" in iid else ""
    if _other:
        _pid = partner_id(iid, _other)
        if _pid != iid:
            try:
                _pfm = reader(_pid) if reader else jobs.read(jobs.inst_path(_pid))[0]
            except Exception:
                _pfm = None
            if _pfm and jobs._lane_tok(_pfm.get("claimed_by")) == lt:
                return f"this lane ran the partner copy {_pid}; its review must come from a lane that ran neither copy"
    return None

def _overdue_in_review(fm, lane, now=None):
    """A-239 (manifesto 03:00): an IN_REVIEW run past the 30m review deadline
    (STAMP_DEADLINE_MIN, Hadi 22:08) that this lane may stamp -- neither the
    maker lane nor an input-producer lane (jobs.fallback_refusal) -- outranks
    new builds. Before this, reviews were offered only with zero build work
    ((tests + prods) or reviews), so the deadline never drained while builds
    existed: 7-10 reviews sat 35-146m overdue. No lane named = eligibility
    unproven = no promotion. SUBMITTED (not yet side-reviewed) stays fallback."""
    if fm.get("lifecycle") != "IN_REVIEW" or fm.get("review") or not lane: return False
    if cross_review_refusal(fm, lane, now=now): return False
    age = _review_wait_min(fm, now)
    deadline = int(os.environ.get("SZ_REVIEW_DEADLINE_MIN", STAMP_DEADLINE_MIN))
    return age is not None and age > deadline

def pick_all(cands, side=None, gate=standards_gate, run_kind=None, grads=None, holds=None, lane=None, now=None, second_copy_ids=None, review_reader=None):
    """cands = next_for(top=N) tuples (deadline, est, id, path, fm, body), already priority-sorted.
    Returns (chosen or None, skipped [(id, reason)]). Pure: the selftest plants every rule.
    Test lane: best pickable test instance first; graduated production only as fallback when
    no test instance is pickable (production never outranks test, whatever its priority).
    Production lane: production only. Ineligible production is reported skipped either way.
    Builder-lane CROSS-review fallback (A-29 MAIN-1912f, corrected MAIN-1945u): with no pickable
    own-side build work, a builder (test) lane is offered the OTHER side's SUBMITTED test
    instances awaiting their cross-review. MAIN-1912f offered own-side SUBMITTED: the stamp
    `jobs.py review` is the instance's single review and moves it to DONE, and the star ledger
    counts only a review by the other side (review_ok), so an own-side lane stamp consumed the
    cross-review slot (ASSET-ADOPT-U6T-ravi-R5 DONE by Context-agent at 19:23, no star path left
    but a history cross-review line). Measured 16:40-19:40: 14 SUBMITTED waited 12-88 min for a
    lead cross-review while the 3 ravi lanes idled 116 of 134 wakes. Rules: other side only
    (unknown/pool side never passes), test run_kind only, never claimed work, never an
    already-stamped one, standards gate binds. Review does not outrank build work --
    A-732 (tldr0753): a test run is offered only with own-side side_review yes
    already stamped -- without it jobs.py review refuses the DONE stamp and the
    same review re-offers every wake. Except A-239: an IN_REVIEW run past the 30m review deadline that this lane may
    stamp (non-maker, non-input-producer) is offered BEFORE new builds, oldest first,
    or the deadline never drains while build work exists (manifesto 03:00).
    RAVI-ONLY (Hadi 2026-12-19 16:42 Noema stopped; sprint 16:51 Context=A,
    Reviews/TestB=B): a noema-side CLAIMABLE test copy in second_copy_ids
    (other_side_cands: partner copy not made by this lane) passes the side
    filter as this lane's second copy, no 30m claim-deadline wait; and a
    ravi-side SUBMITTED/IN_REVIEW test run with side_review yes is offered
    to a DIFFERENT Ravi lane as cross-review (never the maker lane, never
    an input-producer lane; jobs._review_gate single-lead stamp mirrors)."""
    tests, prods, skipped, spare, reviews = [], [], [], [], []
    if grads is None: grads = graduated_types()
    if holds is None: holds = production_holds.load()   # C173: held types offer no production (test/CAL still offered)
    for c in cands:
        fm = c[4]
        if fm.get("lifecycle") in ("SUBMITTED", "IN_REVIEW") and fm.get("run_by_other_side") and lane \
                and lane in set(fm.get("paired_makers") or []):
            skipped.append((c[2], "CLAIM DEADLINE run: this lane ran a copy of this round; its review must come from a lane that ran neither copy")); continue
        if fm.get("lifecycle") in ("SUBMITTED", "IN_REVIEW"):   # MAIN-1950r: IN_REVIEW = own side chat reviewed (C110), cross-review still owed
            _lc = fm.get("lifecycle")   # A-89/F1 (Context 1319): SKIPPED labels print the actual lifecycle, never a hardcoded SUBMITTED
            if run_kind == "production":
                skipped.append((c[2], f"{_lc} review work: production lane takes production/test fallback, not review")); continue
            if not side or side_of(fm) not in ("ravi", "noema"):
                skipped.append((c[2], f"side {side_of(fm)}: cross-review fallback needs a known other side")); continue
            if side_of(fm) == side:
                # RAVI-ONLY (Hadi 2026-12-19 16:42): the other Ravi lane is
                # the cross-reviewer now. Offer a ravi test run to a named
                # non-maker, non-input-producer lane once side_review yes
                # stands (A-732); no reassignment/deadline wait. Maker lane
                # and unnamed lane stay refused (independence unprovable).
                if side == "ravi" and lane and not fm.get("review") \
                        and (fm.get("run_kind") or "test") == "test" \
                        and jobs._lane_tok(fm.get("claimed_by")) \
                        and jobs._lane_tok(fm.get("claimed_by")) != lane.lower():
                    if not _side_review_yes(fm):
                        skipped.append((c[2], "awaiting side_review yes (A-732): Ravi-only cross-review stamp would refuse DONE without it; maker lane stamps first")); continue
                    _fr = cross_review_refusal(fm, lane, reader=review_reader, now=now)
                    if _fr: skipped.append((c[2], f"Ravi-only cross-review refused: {_fr}")); continue
                    why = gate(fm)
                    if why: skipped.append((c[2], why)); continue
                    reviews.append(c); continue
                # Hadi 22:08: review-deadline reassignment to fallback-lane makes an
                # own-side judgment run claimable by an independent reviewer lane
                # (never the maker lane); without reassignment the cross slot binds.
                # REVFALLBACK-0034 (Hadi 00:33): 'any-non-maker' target too; refuse maker lane
                # AND any lane that produced the run's inputs (jobs.fallback_refusal).
                if fm.get("reassigned_to") in jobs.FALLBACK_TARGETS and not fm.get("review") \
                        and (fm.get("run_kind") or "test") == "test" \
                        and not (lane and str(fm.get("claimed_by") or "").split("-")[0] == lane):
                    if not _side_review_yes(fm):
                        skipped.append((c[2], "awaiting own-side side_review yes (A-732): fallback stamp would refuse DONE without it; own side stamps first")); continue
                    _fr = cross_review_refusal(fm, lane, reader=review_reader, now=now) if lane else None
                    if _fr: skipped.append((c[2], f"deadline fallback refused: {_fr}")); continue
                    why = gate(fm)
                    if why: skipped.append((c[2], why)); continue
                    reviews.append(c); continue
                skipped.append((c[2], f"own-side {_lc}: cross-review needs a named non-maker lane (Ravi-only: the other Ravi lane; maker/unnamed lane stamp would close it to DONE with no star)")); continue
            if (fm.get("run_kind") or "test") != "test":
                skipped.append((c[2], f"{_lc} production: not a cross-review round")); continue
            if fm.get("review"):
                skipped.append((c[2], f"{_lc} but already review-stamped: not offered again")); continue
            if not _side_review_yes(fm):
                skipped.append((c[2], "awaiting own-side side_review yes (A-732): cross-review stamp would refuse DONE without it; own side stamps first, then picker re-offers")); continue
            if lane and jobs._lane_tok(fm.get("claimed_by")) == lane.lower():
                skipped.append((c[2], "maker lane: never offered its own run to review (A-239)")); continue
            if lane:
                # A-1564: eligibility binds EVERY reassignment mark
                # (check-review included) and none: maker, partner-copy
                # maker, input-producer and live-claim holder excluded.
                _fr = cross_review_refusal(fm, lane, reader=review_reader, now=now)
                if _fr: skipped.append((c[2], f"cross-review refused: {_fr}")); continue
            why = gate(fm)
            if why: skipped.append((c[2], why)); continue
            reviews.append(c); continue
        # watchdog1243 (Hadi 12:47, r-1070, D28 ruled): ONE production pool —
        # graduated production is minted once and any lane either side claims
        # it, so the side filter binds test rounds only. side=pool also passes.
        if fm.get("lifecycle", "CLAIMABLE") != "CLAIMABLE": skipped.append((c[2], f"lifecycle {fm.get('lifecycle')}: only CLAIMABLE is offered")); continue
        if side and side_of(fm) not in (side, "pool") and not in_pool(fm) \
                and c[2] not in (second_copy_ids or ()):
            skipped.append((c[2], f"side {side_of(fm)} != {side}")); continue
        # watchdog0500 (Forward 0454 F1): a named-lane instance (lane: Execute with its
        # report_file under that lane's folder, e.g. OPS-LANE-WAKEUP-noema-R3) was handed
        # to Forward; its check2 binds claimed_by to the report-folder lane, so the run
        # could only fail 1/2. Picker must respect the named lane. Generic instances
        # (no lane, or lane without a lane-folder report_file) stay pool/fallback-eligible.
        # sprint0517 (A-297): OPS-LANE-RESPOND instances bind the same way through
        # response_file/tldr_file under the lane folder (no report_file field), so the
        # guard reads all three lane-folder paths, not report_file alone.
        _nl = str(fm.get("lane") or "")
        _bound = next((k for k in ("report_file", "response_file", "tldr_file")
                       if f"/{_nl}/" in str(fm.get(k) or "")), None) if _nl else None
        if lane and _nl and _nl != lane and _bound:
            # W4 backlog: a RESPOND round's lane names the REPORT's lane, and
            # cross-side rounds respond to the other lead's report
            # (OPS-LANE-RESPOND-ravi-R8 lane Forward, -noema-R7 lane Context):
            # binding those to a lane the instance's own lead does not have
            # made both copies unpickable forever. Bind only when the named
            # lane is one of the instance side's own lanes (WAKEUP shape);
            # unknown side / unreadable map fails closed (binds).
            _own = lead_lanes(side_of(fm)) if side_of(fm) in ("ravi", "noema") else set()
            if not _own or _nl in _own:
                skipped.append((c[2], f"named lane {_nl} != {lane}: {_bound} binds this instance to {_nl}")); continue
        # sprint1439 (Context 1425 + TestB 1428, A-415): GATE4 put the critique check in
        # pickable_state (fallback) and the claim path, but not pick_all, so the picker offered
        # a critique-gated CLAIMABLE round first, the claim refused exit 1, and the lane idled
        # beside ready work. Skip it here like every other gate; the next candidate runs, and
        # critique_cands still offers the owed pass to an idle non-minting lane.
        # ENGFIX-1507a: one pickability rule for listing, pick and claim -- pickable_state
        # (lifecycle, held_on, claimed_by, GATE4 critique). Before, pick_all re-implemented only
        # the critique half, so a CLAIMABLE with a stale claimed_by/held_on was still offered
        # and --top listed it as CANDIDATE although claim would refuse it.
        _ps = pickable_state(dict(fm, lifecycle=fm.get("lifecycle", "CLAIMABLE")))
        if _ps:
            skipped.append((c[2], f"{_ps}: not offered (pickable_state, same rule as claim)"
                            + ("; owed pass is a CRITIQUE job" if _ps.startswith("critique gate") else ""))); continue
        # C208 picker guard, maker half (n-3152 permanent, n-3153/n-3154):
        # pickable_state refuses the empty/absent mark; a populated mark
        # must also refuse its maker lane on EVERY pick path, not only
        # idle_fallback_cands (ENGFIX-1507a) — normal pick and the D64
        # other-side path both funnel through pick_all, and neither
        # excluded a chain_makers lane. Scoped to the lane-level contract
        # (do_not_pick_when naming chain_makers: PDF-FRESH-CHECK,
        # JSON-REVIEW, PDF-RAISE10); declared-fill-only types
        # (PDF-LEGIBILITY) exclude at run level, and a lane-wide bar
        # there deadlocked R53 (PICKUP-0529). No-chain types untouched.
        if lane and "chain_makers" in str(fm.get("do_not_pick_when") or ""):
            _cm = fm.get("chain_makers") or []
            if isinstance(_cm, list) and lane.lower() in {
                    str(x).split("-")[0].strip().lower() for x in _cm}:
                skipped.append((c[2], f"chain_makers names {lane}: maker lane never offered its own chain to judge (C208)")); continue
        why = (run_kind_gate(fm, run_kind, grads)
               or production_holds.why_held(fm.get("type_id"), fm.get("run_kind"), fm.get("instance_id"), holds) or gate(fm))
        if why:
            # MAIN-1905r (Hadi 2026-12-16 19:00: "if all production jobs are completed then ... focus on
            # the other bottleneck: graduate more jobs and allocate more resources over there"): a test
            # round a Production lane may not take as production is kept as SPARE work, judged by the
            # test-lane rules (side filter already applied above: never cross-side, never claimed).
            if (run_kind == "production" and (fm.get("run_kind") or "test") == "test"
                    and not run_kind_gate(fm, None, grads) and not gate(fm)):
                spare.append(c)
            skipped.append((c[2], why)); continue
        (prods if (fm.get("run_kind") or "test") == "production" else tests).append(c)
    if run_kind == "production":
        if prods: return prods, skipped
        # Production caught up (coverage complete or held): idle production capacity goes to
        # graduation. Test rounds of a type under production hold come first (calibration releases
        # the hold, e.g. PANEL-IMAGE R1/R2), then the rest in their existing priority order.
        spare.sort(key=lambda c: 0 if (c[4].get("type_id") in holds or "-CAL" in str(c[2])) else 1)
        ids = {c[2] for c in spare}
        skipped = [(i, w) for i, w in skipped if i not in ids]
        return spare, skipped
    # CAL-FIRST on test lanes too (Hadi 2026-12-17 01:42, lane-pickup diagnostic): the
    # calibration chain head (PDF-SEG-CONTEXT-U4S1-noema-CAL, priority 30) sat CLAIMABLE
    # behind ~25 PDF rounds at priority 1-16 because CAL-first sorting existed only in the
    # production-lane spare branch above; Execute/Forward are test lanes, so the chain that
    # releases the C173 holds never reached the front. A calibration instance (calibration
    # field or -CAL id) outranks ordinary test rounds; order inside each class unchanged.
    tests.sort(key=lambda c: 0 if (c[4].get("calibration") or "-CAL" in str(c[2])) else 1)
    reviews.sort(key=lambda c: 0 if c[4].get("lifecycle") == "IN_REVIEW" else 1)   # MAIN-1950r: side-reviewed runs first (one stamp from a star)
    # A-239: overdue IN_REVIEW this lane may stamp outranks new builds, oldest
    # wait first; the rest of the review list keeps its fallback place behind builds.
    overdue = [c for c in reviews if _overdue_in_review(c[4], lane, now)]
    if overdue:
        overdue.sort(key=lambda c: -(_review_wait_min(c[4], now) or 0))
        _ids = {id(c) for c in overdue}
        return overdue + tests + prods + [c for c in reviews if id(c) not in _ids], skipped
    return (tests + prods) or reviews, skipped

# MAIN-1945u: review picks carry no claim lock, so two same-side lanes waking together would
# both review the oldest SUBMITTED (the second stamp fails DONE->DONE, minutes wasted). Each lane
# starts at its own offset in the review list; build picks are unaffected.
REVIEW_LANE_OFFSET = {"Context": 0, "TestB": 1, "Execute": 0, "Forward": 1, "Reviews": 2}

def review_choice(ordered, lane):
    if not ordered or ordered[0][4].get("lifecycle") not in ("SUBMITTED", "IN_REVIEW"): return ordered[0] if ordered else None
    # A-239: rotate only inside the LEADING review block. ordered may now be
    # [overdue reviews..., builds...]; rotating over the whole list would hand
    # an offset lane a build and leave the overdue review undrained.
    n = 0
    while n < len(ordered) and ordered[n][4].get("lifecycle") in ("SUBMITTED", "IN_REVIEW"): n += 1
    return ordered[REVIEW_LANE_OFFSET.get(lane, 0) % n]

def pick(cands, side=None, gate=standards_gate, run_kind=None, grads=None, holds=None, lane=None, now=None, second_copy_ids=None, review_reader=None):
    ordered, skipped = pick_all(cands, side, gate, run_kind, grads, holds, lane=lane, now=now, second_copy_ids=second_copy_ids, review_reader=review_reader)
    return (ordered[0] if ordered else None), skipped

# IDLE FALLBACK (Hadi 2026-12-17 00:13: "if you have 100 minted jobs you just do work on them…
# why the fuck you have to stay idle"). Measured cause: a lane offered only instances whose
# default_lane/side_chats named ITS role (Learning = condenser only, none minted; Context with
# every candidate own-submitted or reviewer-role), so it woke idle while its side had claimable
# work under another role. When a lane has nothing pickable (no build, no review) it takes its
# side's CLAIMABLE work from any lane role (builder/reviewer/condenser). Never 'lead' (main/Hadi
# gates: STAMP80/FINAL100), never a job judging output this lane made (depends_on claimed_by
# this lane), and every pick_all rule (side, run_kind, holds, standards, review gate) still binds.
FALLBACK_ROLES = ("builder", "reviewer", "condenser")

def pickable_state(fm, run_kind=None, grads=None, holds=None):
    """None if a lane could claim this instance now, else the reason. Used by the idle FALLBACK,
    the CLAIM DEADLINE and --idle-audit so none of them offers or counts BLOCKED/HELD/claimed/
    version-refused work (Learning was offered PDF-ASSEMBLE-U6-ravi-REG1, BLOCKED then HELD A-138)."""
    if fm.get("lifecycle") != "CLAIMABLE": return f"lifecycle {fm.get('lifecycle')}"
    if fm.get("held_on"): return "held_on set"
    _ph = jobs.prose_hold_reason(fm)  # A-1555: hold in objective/critique prose only
    if _ph: return "prose hold (not claimable): " + _ph
    if fm.get("claimed_by"): return "already claimed"
    # C208 picker second door (n-3148): mint now refuses a reviewer-role
    # round whose type contract names chain_makers with the mark empty,
    # but a legacy CLAIMABLE minted before the bind would still be
    # offered — chain_makers `or []` excludes nobody, so its own maker
    # could be handed the check. Refuse to offer it, naming the missing
    # mark; one rule here covers pick_all, idle fallback, other-side
    # and --top (all judge through pickable_state).
    if jobs.chain_makers_required(fm) and not jobs.chain_makers_present(fm):
        return "chain_makers missing/empty: reviewer-role round names no makers (C208) — stamp chain_makers with every maker_run of the chain before pickup"
    try:   # GATE4-1415: a self-passed test round is not pickable (CLAIMABLE needs a real non-minting pass)
        import jobs as _jobs
        if "critique" in fm and not _jobs.critique_gate_ok(fm): return "critique gate (no genuine non-minting pass)"   # pre-MINTCRIT rounds (no critique key) unchanged
    except ImportError:
        pass
    if grads is not None:
        why = run_kind_gate(fm, run_kind, grads)
        if why: return why
    if holds is not None:
        why = production_holds.why_held(fm.get("type_id"), fm.get("run_kind"), fm.get("instance_id"), holds)
        if why: return why
    return None

def idle_fallback_cands(insts, lane, own_names, side=None):
    """insts = [(path, fm, body)]; returns pick_all-shaped tuples (deadline, est, id, path, fm, body)
    priority-sorted, plus {iid: role}. Pure: selftest plants every rule."""
    insts = list(insts)   # all_inst() may be a generator: iterated twice below
    claimed = {fm.get("instance_id"): str(fm.get("claimed_by") or "").split("-")[0] for _, fm, _ in insts}
    out, roles = [], {}
    for p, fm, body in insts:
        if pickable_state(fm): continue                          # CLAIMABLE, not held, not claimed
        names = (set(fm.get("side_chats") or []) | {fm.get("default_lane")}) - {None}
        if names & set(own_names): continue                      # own role: normal path already judged it
        fit = [r for r in FALLBACK_ROLES if r in names]
        if not fit or names & {"lead", "main"}: continue          # lead work stays with main/Hadi
        # RAVI-ONLY: a noema test copy is this lane's second copy when the
        # partner copy was not made by this lane (never both copies).
        _second = (side == "ravi" and side_of(fm) == "noema"
                   and (fm.get("run_kind") or "test") == "test"
                   and partner_id(fm["instance_id"], "ravi") in claimed
                   and claimed.get(partner_id(fm["instance_id"], "ravi")) != lane)
        if side and side_of(fm) not in (side, "pool") and not in_pool(fm) and not _second: continue
        deps = fm.get("depends_on") or []
        deps = [deps] if isinstance(deps, str) else deps
        if any(claimed.get(d) == lane for d in deps if isinstance(d, str)): continue  # never judge own output
        # ENGFIX-1507a: a reviewer-role round (PDF-FRESH-CHECK) names its makers in chain_makers
        # (do_not_pick_when: the worker is in chain_makers); a lane that made a sha of the chain
        # is never handed the check of it through the cross-role path.
        _cm = fm.get("chain_makers") or []
        if isinstance(_cm, list) and lane and lane.lower() in {str(x).split("-")[0].strip().lower() for x in _cm}: continue
        out.append((int(fm.get("priority", 50)), fm.get("deadline") or "9999", fm.get("estimated_minutes", 10),
                    fm["instance_id"], p, fm, body)); roles[fm["instance_id"]] = fit[0]
    out.sort(key=lambda c: c[:4])
    return [c[1:] for c in out], roles

def role_fallback_tests(ordered, fb_ordered, lane=None, now=None):
    """ENGFIX-1507a: the cross-role FALLBACK used to fire only when `ordered` was EMPTY.
    pick_all returns (tests + prods) or reviews, so one graduated production instance
    (PDF-SEGMENT-U9-pool-PROD) made ordered non-empty and the lane took production while
    its own side's gate-passing reviewer-role test rounds (PDF-FRESH-CHECK U9-R13/U11-R18/
    U13-R19, CLAIMABLE, critique ok) were never offered: next_for filters by lane role
    (Context = builder; FRESH-CHECK default_lane/side_chats = reviewer) and the fallback
    that exists for exactly that never ran. Test rounds outrank production on a test lane
    (D21/D22), so when no own-role test round is claimable the fallback test rounds slot
    in after any leading overdue reviews and ahead of production; own-role tests keep
    their place and production stays last. Pure: selftest plants it."""
    def _is_test(c):
        return (c[4].get("run_kind") or "test") == "test" and c[4].get("lifecycle") not in ("SUBMITTED", "IN_REVIEW")
    if any(_is_test(c) for c in ordered):
        return ordered, []
    fb = [c for c in fb_ordered if _is_test(c)]
    if not fb:
        return ordered, []
    lead = [c for c in ordered if _overdue_in_review(c[4], lane, now)]
    lead_ids = {id(c) for c in lead}
    return lead + fb + [c for c in ordered if id(c) not in lead_ids], fb

def top_listing(cands, skipped, n):
    """ENGFIX-1507a: --top rows, judged by the same pickable_state as claim/pick.
    Before, --top printed every candidate not in `skipped` as CANDIDATE, so a
    self-passed critique round (critique_gate_ok False) and any held/claimed
    CLAIMABLE read as pickable in the listing while claim refused it.
    Returns [(iid, why_or_None)]; None = CANDIDATE."""
    sk = dict(skipped)
    out = []
    for c in cands[:n]:
        why = sk.get(c[2])
        if why is None and c[4].get("lifecycle") in (None, "CLAIMABLE"):
            why = pickable_state(dict(c[4], lifecycle=c[4].get("lifecycle", "CLAIMABLE")))
        out.append((c[2], why))
    return out

# CRITIQUE JOB (Hadi 2026-12-17 01:30 "every minted job ... iterated twice ... stop waiting for me to
# criticize it" + 01:31 "continue to do the same thing proactively rather than waiting for me"): jobs.py
# readiness keeps a round off CLAIMABLE until it carries >=2 critique passes (right_first_time, every
# run_kind since the 18:10 tightening). Production PENDING/HELD is offered critique the same as test
# (Ravi 2026-12-19; before this it deadlocked, 37 HELD on C173); production already CLAIMABLE is
# grandfathered -- stays claimable, never offered critique.
# So nobody has to remember the critique, an idle lane is offered the owed pass as a CRITIQUE job, ranked
# after its own build/review work and AHEAD of the idle FALLBACK. Pass 1 may come from either side; pass 2+
# never from the minting side (mint_critique.may_record also refuses it) nor from the lane that recorded an
# earlier pass. The critic runs `mint_critique.py audit --ids <id>`, records via `jobs.py critique`, and fixes
# a flagged round only through the engine (invalidate/reactivate/re-mint) or flags it.
CRITIQUE_STATES = ("PENDING", "HELD", "CLAIMABLE")

def critique_cands(insts, lane, side):
    """insts = [(path, fm, body)] -> [(pass_n, iid, fm)] owed passes this lane may record, best first. Pure."""
    import mint_critique as _mc
    out = []
    for p, fm, body in insts:
        _rk = str(fm.get("run_kind") or "")
        if fm.get("lifecycle") not in CRITIQUE_STATES or _rk not in ("test", "production"): continue
        if _rk == "production" and fm.get("lifecycle") == "CLAIMABLE": continue  # grandfathered (Ravi 2026-12-19)
        n = _mc.critique_needed(fm)
        if not n: continue
        prev = [str(x.get("by", "")).split("-")[0].lower() for x in _mc.own_passes(fm)]  # A-987 inherited redo stamps exclude nobody
        if lane.lower() in prev: continue                                    # a second look, never the same lane
        # SINGLE-LEAD (Hadi 2026-12-19 16:42): eligibility is mint_critique's
        # own may_record rule -- distinct stream from minter/earlier critics/
        # input producers, side label alone never refuses, no deadline wait.
        # The old minting-side exclusion here idled Ravi lanes beside pass-2
        # debt mint_critique would accept (REG48 shape); one rule, both places.
        if not _mc.may_record(fm, n, lane, side)[0]: continue
        rank = {"PENDING": 0, "CLAIMABLE": 1, "HELD": 2}[fm["lifecycle"]]   # inputs-ready mints first
        out.append((rank, int(fm.get("priority", 50)), n, fm.get("instance_id"), fm))
    out.sort(key=lambda c: c[:4])
    return [(c[2], c[3], c[4]) for c in out]

CRITIQUE_PACE_MIN = 10    # A-1523: pass-2 debt older than this preempts build work (lane cadence 3m)
CRITIQUE_PACE_DEBT = 4    # A-1523: >=4 PENDING pass-2+ owed (two pairs) preempts at any age

def _critique_debt_age_min(fm, now):
    """Minutes since the newest critique pass (the moment the next pass became
    owed), or None when no pass carries a timestamp. Pure."""
    import datetime as _dt
    ats = []
    for c in fm.get("critique") or []:
        if isinstance(c, dict) and c.get("at"):
            try: ats.append(_dt.datetime.fromisoformat(str(c["at"]).replace("Z", "+00:00")))
            except Exception: pass
    if not ats: return None
    t = max(ats)
    if t.tzinfo is None: t = t.replace(tzinfo=_dt.timezone.utc)
    return max(0.0, (now - t).total_seconds() / 60.0)

def critique_preempts(insts, lane, side, now=None):
    """r-1571 + A-1523 (manifesto 19:00: 9 minted, 2 clean pass-2, 4 PENDING,
    CLAIMABLE 0): owed critique pass 2+ outranks own build work when approve
    is falling behind mint -- (a) the other side has zero CLAIMABLE test
    rounds (its lanes starve on our critique debt), or (b) >=CRITIQUE_PACE_DEBT
    PENDING pass-2+ passes are owed to this lane, or (c) the oldest such debt
    is >=CRITIQUE_PACE_MIN old. Before A-1523 only (a) fired, so a fed side
    kept building while PENDING debt aged and minting outran approve. Pure;
    returns (pass_n, iid, fm) or None. Pass 1 never preempts."""
    if side not in ("ravi", "noema"): return None
    import datetime as _dt
    now = now or _dt.datetime.now(_dt.timezone.utc)
    insts = list(insts)
    cands = [(n, iid, fm) for n, iid, fm in critique_cands(insts, lane, side) if n >= 2]
    if not cands: return None
    other = "noema" if side == "ravi" else "ravi"
    other_starved = not any(fm.get("lifecycle") == "CLAIMABLE"
                            and str(fm.get("run_kind") or "") == "test"
                            and side_of(fm) == other for _p, fm, _b in insts)
    pending = [c for c in cands if c[2].get("lifecycle") == "PENDING"]
    aged = [c for c in pending
            if (_critique_debt_age_min(c[2], now) or 0) >= CRITIQUE_PACE_MIN]
    if other_starved or len(pending) >= CRITIQUE_PACE_DEBT or aged:
        return (aged or cands)[0]
    return None

def critique_job_text(n, iid, lane, side, fm=None):
    try:
        import mint_critique as _mc
        _f = fm if fm is not None else _mc.load(_mc.inst_path(iid))[0]
        # A-740 (Context 0341): offer computed from a snapshot; pass 1 landed
        # 21s after the offer (ravi-mint-0340) and the lane burned its wake on
        # a refused record. Recheck critique_needed on the freshest fm at
        # offer-print time; a moved pass is named, never re-offered.
        _owed = _mc.critique_needed(_f)
        if _owed != n:
            _lc = str(_f.get("lifecycle") or "").strip()
            if _lc and _lc not in _mc.CRITIQUE_LIFECYCLES:
                # Cancelled-pair race (TestB 20:27): snapshot offered the pass,
                # pair cancelled before print. Name it, never re-offer.
                return (f"CRITIQUE JOB STALE: {iid} is {_lc}, out of the critique pool; "
                        f"do not record pass {n}. Re-run lane_wake.py --claim to take the next pick.\n"
                        f"  report: picked: CRITIQUE-STALE {iid} {_lc} since offer, pass {n} not recorded")
            return (f"CRITIQUE JOB STALE: pass {n} on {iid} already recorded "
                    f"(pass {_owed} owed next); do not record pass {n}. "
                    f"Re-run lane_wake.py --claim to take the next pick.\n"
                    f"  report: picked: CRITIQUE-STALE {iid} pass {n} already recorded, pass {_owed} owed")
        if n >= 2 and _mc.minting_side(_f) == side:
            return (f"CRITIQUE JOB (APPROVAL DEADLINE fallback, UNBLOCK-2210): pass {n} on {iid} owed >= {_mc.APPROVAL_DEADLINE_MIN}m; this lane did not mint it or produce its inputs.\n"
                    f"  1. python3 plans/core/jobs/mint_critique.py audit --ids {iid}\n"
                    f"  2. read the round: objective, sources, depends_on, held_on; judge whether it can run and teaches something new\n"
                    f"  3. python3 plans/core/jobs/mint_critique.py record {iid} --pass {n} --by {lane} --side {side} --fallback "
                    f"--verdict clean|flagged --note \"<what you checked, what you found>\"\n"
                    f"  report: picked: CRITIQUE-FALLBACK {iid} pass {n} — <verdict>")
    except Exception:
        pass
    return (f"CRITIQUE JOB: pass {n} on {iid} (no claim; Hadi 01:30 create->criticize->update, 01:31 proactive).\n"
            f"  1. python3 plans/core/jobs/mint_critique.py audit --ids {iid}   (inputs exist+pass, same input both sides,\n"
            f"     distinct objective, exact held_on, priority, PDF focus, current type version;\n"
            f"     pass 2+ clean/fixed is refused while C1e stale pin, C75 phantom overlay/thirteen-arrow,\n"
            f"     C70 unparseable check or C6 font mismatch fire -- record flagged, never clean, A-1569)\n"
            f"  2. read the round: objective, sources, depends_on, held_on; judge whether it can run and teaches something new\n"
            f"  3. python3 plans/core/jobs/jobs.py critique {iid} --pass {n} --by {lane} --side {side} "
            f"--verdict clean|fixed|flagged --note \"<what you checked, what you found>\" [--fix \"<engine op>\"]\n"
            f"  4. flagged -> fix through the engine only (jobs.py invalidate/reactivate/mint) and record the fix, or leave the flag\n"
            f"  report: picked: CRITIQUE {iid} pass {n} — <verdict>")

def idle_audit(insts, lane_cfgs, gate=standards_gate, grads=None, holds=None):
    """Per side: claimable count and each lane's pick (normal / fallback / none + why). Pure-ish."""
    lines = []
    for side, chats in lane_cfgs.items():
        _g = graduated_types() if grads is None else grads
        _h = production_holds.load() if holds is None else holds
        mine = [x for x in insts if (side_of(x[1]) == side or in_pool(x[1]))
                and not pickable_state(x[1], x[1].get("run_kind") or "test", _g, _h)]   # pickable only, not merely listed CLAIMABLE
        idle = []
        for lane, rk in chats.items():
            names = {lane} | {r for r, ls in ROLE_MAP.get(side, {}).items() if lane in ls}
            normal = [(x[1].get("deadline") or "9999", x[1].get("estimated_minutes", 10), x[1]["instance_id"], x[0], x[1], x[2])
                      for x in insts if x[1].get("lifecycle") in ("CLAIMABLE", "SUBMITTED", "IN_REVIEW")
                      and (set(x[1].get("side_chats") or []) | {x[1].get("default_lane")}) & names]
            _sc = {c[2] for c in other_side_cands(insts, lane, side)[0]} if side == "ravi" else None
            o, sk = pick_all(normal, side, gate=gate, run_kind=rk, grads=grads, holds=holds, lane=lane, second_copy_ids=_sc)
            if o: continue
            fb, _r = idle_fallback_cands(insts, lane, names, side)
            o2, sk2 = pick_all(fb, side, gate=gate, run_kind=rk, grads=grads, holds=holds, lane=lane, second_copy_ids=_sc)
            if o2: idle.append(f"{lane}→FALLBACK {o2[0][2]}"); continue
            os_c, os_age = other_side_cands(insts, lane, side)
            o3, sk3 = pick_all(os_c, None, gate=gate, run_kind=rk, grads=grads, holds=holds, lane=lane)
            if o3: idle.append(f"{lane}→OTHER-SIDE {o3[0][2]} ({os_age.get(o3[0][2])}m unclaimed)")
            else:
                why = (sk + sk2)[0][1][:60] if (sk + sk2) else "no instance names its roles or a fallback role"
                idle.append(f"{lane}→NONE ({why})")
        lines.append(f"IDLE-AUDIT {side}: claimable {len(mine)} · " + ("; ".join(idle) if idle else "every lane picks normally"))
    return lines

# CLAIM DEADLINE (Hadi 2026-12-17 00:13 "why the fuck you have to stay idle" + 00:40 "Why no Noema
# hasn't run it yet fix it right the fuck now"). Mirror of the 30m review deadline (Hadi 22:08; review-wait
# p90 28m, bottleneck audit 21:42): a TEST instance CLAIMABLE and unclaimed by its own side for >=30 min
# may be run by an idle lane of the OTHER side. Measured 00:40: 11 noema rounds CLAIMABLE in git since
# before 00:03 while every ravi lane idled with its own runs IN_REVIEW. The instance keeps its side field;
# the claim records run_by_other_side + paired_makers, and no lane that ran either copy of the round may
# review it (pick_all review branch). Never lead work, never production, never output this lane made.
CLAIM_DEADLINE_MIN = 30   # source: Hadi 2026-12-17 00:13/00:40 no-idle rulings; same bound as the 30m review deadline (Hadi 22:08, review p90 28m)

def claimable_since(fm):
    """datetime the round became CLAIMABLE+approved, or None.
    Newest '->CLAIMABLE' history line; W4 fallback: rounds flipped without
    that line (FRESH-U6/LEG-U6 pairs) were invisible to the D64 claim
    deadline forever -- age them from the newest non-minting critique pass
    (the approval that made them pickable), never from mint time."""
    import datetime as _dt
    for h in reversed(fm.get("history") or []):
        h = str(h)
        if "->CLAIMABLE" in h:
            try: return _dt.datetime.fromisoformat(h.split()[0])
            except Exception: return None
    ats = []
    for c in fm.get("critique") or []:
        if isinstance(c, dict) and int(c.get("pass") or 0) >= 2 and c.get("at"):
            try: ats.append(_dt.datetime.fromisoformat(str(c["at"]).replace("Z", "+00:00")))
            except Exception: pass
    return max(ats) if ats else None

# OVERDUE-FIRST (W3 2026-12-17 02:30 EST; Noema flag: picker priority-sorted, not oldest-first —
# PDF-SEG-CONTEXT-U4S1-noema-CAL priority 30 sat CLAIMABLE since 05:08Z, ~2.4 h, while fresher priority-17
# rounds kept winning every wake). Source of the bound: CLAIM_DEADLINE_MIN, Hadi 2026-12-17 00:40 ("Why no
# Noema hasn't run it yet fix it right the fuck now") — a CLAIMABLE round unclaimed >= 30 min is overdue.
# Overdue CLAIMABLE candidates go first, oldest claimable_since first; everything else keeps the
# next_for priority order (Hadi 2026-12-15 23:26). pick_all still applies every rule (side, run_kind,
# holds, standards, build-before-review), so this only reorders, never widens what is offered. Pure.
def overdue_first(cands, now=None, deadline_min=None):
    import datetime as _dt
    deadline_min = CLAIM_DEADLINE_MIN if deadline_min is None else deadline_min
    now = now or _dt.datetime.now(_dt.timezone.utc)
    over, rest = [], []
    for c in cands:
        fm = c[4]
        since = claimable_since(fm) if fm.get("lifecycle") == "CLAIMABLE" else None
        if since is not None and since.tzinfo is None: since = since.replace(tzinfo=_dt.timezone.utc)
        if since is not None and (now - since).total_seconds() / 60.0 >= deadline_min:
            over.append((since, c))
        else:
            rest.append(c)
    over.sort(key=lambda x: x[0])
    return [c for _, c in over] + rest

def other_side_cands(insts, lane, side, now=None, deadline_min=CLAIM_DEADLINE_MIN):
    """Idle lane of `side` may take the OTHER side's test instance CLAIMABLE >= deadline_min.
    RAVI-ONLY (Hadi 2026-12-19 16:42): side=ravi taking a noema copy waits
    0m -- Noema will never claim it, the Ravi lane IS the second copy
    (Context=A / Reviews-TestB=B); age is still recorded. Never a copy
    whose partner this lane already made (one lane, both copies).
    Returns pick_all-shaped tuples priority-sorted, plus {iid: age_min}. Pure: selftest plants every rule."""
    import datetime as _dt
    insts = list(insts)
    now = now or _dt.datetime.now(_dt.timezone.utc)
    claimed = {fm.get("instance_id"): str(fm.get("claimed_by") or "").split("-")[0] for _, fm, _ in insts}
    out, ages = [], {}
    for p, fm, body in insts:
        if pickable_state(fm): continue                          # CLAIMABLE, not held, not claimed
        if (fm.get("run_kind") or "test") != "test": continue
        s = side_of(fm)
        if s not in ("ravi", "noema") or s == side: continue
        if claimed.get(partner_id(fm["instance_id"], side)) == lane: continue   # maker lane never runs both copies
        if lane in set(fm.get("paired_makers") or []): continue
        names = (set(fm.get("side_chats") or []) | {fm.get("default_lane")}) - {None}
        if names & {"lead", "main"}: continue
        # PICKUP-0529 (2026-12-19): the deps guard excluded every lane that made ANY
        # input, so PDF-LEGIBILITY-U8-noema-R53 (deps claimed by Context/TestB/
        # Production -- every live Ravi lane) was D64-eligible only for Ravi Reviews,
        # a live:false lane with no cron: claim deadline deadlocked. Independence for
        # a minted maker_run is run-level (claim/checklist refuse exact maker_run/
        # chain_makers run ids; own-side TestB ran the ravi twin with TestB in
        # chain_makers), so exclude the maker lane only. No maker_run minted: keep
        # the deps guard, fail closed.
        _maker_lane = str(fm.get("maker_run") or "").split("-")[0]
        if _maker_lane:
            if _maker_lane == lane: continue
        else:
            deps = fm.get("depends_on_instances") or fm.get("depends_on") or []
            deps = [deps] if isinstance(deps, str) else deps
            if any(claimed.get(d) == lane for d in deps if isinstance(d, str)): continue
        t = claimable_since(fm)
        _ravi_only = (side == "ravi" and s == "noema")
        if t is None and not _ravi_only: continue
        if t is not None and t.tzinfo is None: t = t.replace(tzinfo=_dt.timezone.utc)
        age = max(0.0, (now - t).total_seconds() / 60) if t is not None else 0.0
        if age < deadline_min and not _ravi_only: continue
        out.append((int(fm.get("priority", 50)), fm.get("deadline") or "9999", fm.get("estimated_minutes", 10),
                    fm["instance_id"], p, fm, body)); ages[fm["instance_id"]] = int(age)
    out.sort(key=lambda c: c[:4])
    return [c[1:] for c in out], ages

def empty_pick_choice(insts, lane, side, run_kind=None, now=None, gate=standards_gate, grads=None, holds=None):
    """A-509: own side nothing pickable (`ordered` empty in main). D64 other-side
    overdue eligible work outranks critique debt: the CRITIQUE exit(5) used to fire
    first, so Ravi lanes never claimed Noema's overdue CLAIMABLE rounds (32 ready,
    oldest ~253m, 2026-12-17 18:22) while any critique pass was owed. Critique is
    still offered when no other-side round is pick_all-eligible (other lanes with
    no D64 work still drain critique debt). Returns
    (kind, ordered, os_ages, critique, skipped), kind in other-side|critique|none.
    Pure: selftest plants every rule."""
    insts = list(insts)
    os_c, os_ages = other_side_cands(insts, lane, side, now=now)
    if os_c:
        ordered, skipped = pick_all(os_c, None, gate=gate, run_kind=run_kind,
                                    grads=grads, holds=holds, lane=lane, now=now)
        if ordered:
            return "other-side", ordered, os_ages, [], skipped
    else:
        skipped = []
    cq = critique_cands(insts, lane, side)
    if cq:
        return "critique", [], os_ages, cq, skipped
    return "none", [], os_ages, [], skipped

def partner_id(iid, side):
    return _re_moc.sub(r"-(ravi|noema)-", "-" + side + "-", iid, count=1)

ROLE_MAP = {}   # side -> {role: [lanes]}, filled by _load_role_map() at audit time

def _load_role_map():
    import glob, yaml
    cfgs = {}
    for f in glob.glob(os.path.join(jobs.TYPES, "lanes", "lanes.*.yaml")):
        c = yaml.safe_load(open(f)) or {}
        s = c.get("lead")
        if not s: continue
        ROLE_MAP[s] = c.get("roles") or {}
        cfgs[s] = {ln: (v or {}).get("run_kind") for ln, v in (c.get("chats") or {}).items()
                   if "lead" not in ((v or {}).get("roles") or [])}
    return cfgs

def claim_first(ordered, refusal_fn, claim_fn):
    """ENGFIX2-1528 (A-414 Production 1423 / A-415 TestB 1428 / Context 1425: lane_wake --claim
    exit 1 on PDF-LEGIBILITY-U14-ravi-R26 and PDF-FRESH-CHECK-U9-ravi-R18, GATE4 critique gate not
    met, nothing claimed while other candidates waited). Root cause: the claim step called
    jobs.claim on ordered[0] only; any SystemExit it raised (critique gate, lifecycle moved since
    the pick, redo not_by, claim lock) aborted the wake rc=1. Now each candidate runs the refusal
    checks, then the claim; a claim refusal is logged and the next candidate is tried.
    Returns (chosen, claimed_fm, [(iid, why)]). Pure: selftest plants it."""
    refused = []
    for c in ordered:
        why = refusal_fn(c)
        if why: refused.append((c[2], why)); continue
        try:
            return c, claim_fn(c), refused
        except SystemExit as e:
            refused.append((c[2], f"claim refused: {e}"))
    return None, None, refused


def first_unrefused(ordered, refusal_fn):
    """(chosen, [(iid, refusal)]): a claim refusal on the top candidate (stale local
    claim ledger after kill+reactivate, fresh-git claim by another) must fall through
    to the next eligible candidate, never exit picked-none while claimable work sits
    behind it (Context 1553/1556: R14 ledger-refused, R20 never tried) [L:picker]."""
    refused = []
    for c in ordered:
        why = refusal_fn(c)
        if why: refused.append((c[2], why)); continue
        return c, refused
    return None, refused


# ── TLDR-2210a (Noema n-2348 YES x2 + A-89/C188): stamp deadline, resp-debt escalation, review-instead
STAMP_DEADLINE_MIN = 30   # source: Hadi 2026-12-16 22:08 review deadline 30m (review-wait p90 28m, bottleneck audit 21:42; n-2348) -- overdue green checks trigger reassignment, mint proceeds

def _green_checks(fm):
    """Sealed with checks green: explicit checks k/n must be k==n>0; else seal_output is the seal proof."""
    c = fm.get("checks")
    if isinstance(c, str) and "/" in c:
        try:
            k, n = (int(x) for x in c.split("/", 1)); return n > 0 and k == n
        except ValueError:
            return False
    if fm.get("checks_failed"): return False
    return bool(fm.get("seal_output"))

def stamp_deadline_blocks(instances, now=None, deadline_min=STAMP_DEADLINE_MIN):
    """{type_id: [(instance_id, age_min)]} oldest first: SUBMITTED/IN_REVIEW instances past the
    stamp deadline with green checks (C110). Minting more of that type while its finished runs
    wait unstamped only grows the review wall (n-2348: oldest was ~178m); mint paths refuse the
    type and the block list is main's stamp action list. Unparseable done_at never blocks."""
    import datetime as _dt
    now = now or _dt.datetime.now(_dt.timezone.utc)
    if isinstance(now, str): now = _dt.datetime.fromisoformat(now.replace("Z", "+00:00"))
    if now.tzinfo is None: now = now.replace(tzinfo=_dt.timezone.utc)
    blocks = {}
    for fm in instances:
        if fm.get("lifecycle") not in ("SUBMITTED", "IN_REVIEW") or not _green_checks(fm): continue
        try:
            done = _dt.datetime.fromisoformat(str(fm.get("done_at")).replace("Z", "+00:00"))
        except (TypeError, ValueError):
            continue
        if done.tzinfo is None: done = done.replace(tzinfo=_dt.timezone.utc)
        age = (now - done).total_seconds() / 60
        if age > deadline_min:
            blocks.setdefault(fm.get("type_id"), []).append((fm.get("instance_id"), round(age)))
    for v in blocks.values(): v.sort(key=lambda x: -x[1])
    return blocks

def main_stamp_actions(blocks):
    """Main action list lines for stamp-deadline blocks, oldest instance first across types."""
    rows = [(age, tid, iid) for tid, v in blocks.items() for iid, age in v]
    return [f"MAIN ACTION reassign-review {iid} ({tid}, waiting {age}m > {STAMP_DEADLINE_MIN}m, checks green) "
            f"— review_deadline.py reassign {iid} (minting not blocked, Hadi 22:08)"
            for age, tid, iid in sorted(rows, reverse=True)]

def review_instead(fms, lane, side, reader=None):
    """A-89/C188: the NONE-branch 'Review instead' list must offer only what this lane can
    cross-review: other side's SUBMITTED/IN_REVIEW test runs, unstamped, not own lane's make.
    Context 2130/2133 listed own-side ASSET-ADOPT-U7T-ravi-R8 + PDF-PANEL-IMAGE-u4p2-P2-ravi-R1,
    which ravi lanes cannot stamp without consuming the cross-review slot (MAIN-1945u)."""
    fms = list(fms)
    if reader is None:
        _by_id = {fm.get("instance_id"): fm for fm in fms}
        def reader(iid):
            if iid in _by_id: return _by_id[iid]
            try: return jobs.read(jobs.inst_path(str(iid)))[0]
            except Exception: return None
    out = []
    for fm in fms:
        if fm.get("lifecycle") not in ("SUBMITTED", "IN_REVIEW"): continue
        if not side or side_of(fm) not in ("ravi", "noema"): continue
        if side_of(fm) == side and side != "ravi": continue   # RAVI-ONLY: other Ravi lane cross-reviews
        if (fm.get("run_kind") or "test") != "test" or fm.get("review"): continue
        if not _side_review_yes(fm): continue   # A-732: not cross-reviewable until own side stamps
        if cross_review_refusal(fm, lane, reader=reader): continue   # A-1564/A-1566: maker/partner/input-producer/live-claim never listed
        out.append(fm["instance_id"])
    return out

def review_banner(fm, iid, side, lane):
    """Review-pick injection lines. Sprint 2241: a deadline-reassigned own-side
    judgment run was offered as 'CROSS-review fallback for the ravi side' with
    stamp by=ravi-Context-agent (uppercase lane fails the ledger by-regex,
    A-91), so Context re-reviewed u4p2-P2 three wakes and never stamped,
    waiting on a cross-review the deadline had already reassigned. Name the
    reassignment and the stamp that closes it."""
    if fm.get("reassigned_to") in jobs.FALLBACK_TARGETS:
        return [f"REVIEW {iid} ({fm.get('type_id')}@v{fm.get('type_version')}, maker {fm.get('claimed_by')}) — "
                f"DEADLINE-REASSIGNED fallback review: cross-review expired ({fm.get('reassign_reason','')}); "
                f"this lane is the independent reviewer, do NOT claim, rebuild, or wait for the other side.",
                f"FIRST take the atomic review claim: python3 plans/core/jobs/jobs.py review-claim {iid} --by {lane}-agent "
                f"(refused under another lane's live claim = do NOT review, never double-assigned); then RESPONDER stamps the fallback review: python3 plans/core/jobs/jobs.py review {iid} "
                f"--by {lane}-agent --verdict yes|no --evidence \"<what was checked>\" "
                f"(judgment fallback drains lifecycle; star stays other-side, D59)"]
    _own = side_of(fm) == side == "ravi"
    return [f"REVIEW {iid} ({fm.get('type_id')}@v{fm.get('type_version')}, maker {fm.get('claimed_by')}) — "
            + (f"RAVI-ONLY CROSS-review by the other Ravi lane (Hadi 2026-12-19 16:42), do NOT claim or rebuild it."
               if _own else
               f"CROSS-review fallback for the {side_of(fm)} side's run "
               f"(MAIN-1945u; A-239: overdue IN_REVIEW outranks builds), do NOT claim or rebuild it."),
            f"FIRST take the atomic review claim: python3 plans/core/jobs/jobs.py review-claim {iid} --by {lane}-agent "
            f"(refused under another lane's live claim = do NOT review, never double-assigned); then RESPONDER (side-chat agent) stamps the cross-review: python3 plans/core/jobs/jobs.py review {iid} "
            f"--by {side}-{str(lane).lower()}-agent --verdict yes|no --evidence \"<what was checked>\""]


_WAKE_RX = None
def resp_debt(names):
    """Missing-resp debt in one lane dir's filenames (lane_pair_check.census rule): a wake is
    debt when a later wake exists without its -resp; newest unanswered is pending, not debt."""
    global _WAKE_RX
    if _WAKE_RX is None:
        import re as _re; _WAKE_RX = _re.compile(r"^(\d{8}-\d{4})\.md$")
    names = set(names)
    wakes = sorted(m.group(1) for n in names if (m := _WAKE_RX.match(n)))
    return [w for w in wakes[:-1] if w + "-resp.md" not in names]

def resp_debt_escalation(lane, names):
    """n-2348 escalation-only: resp debt never blocks the builder pick (a gate idling the builder
    for the agent's missing resp punishes the wrong object); it escalates in the wake output so
    the responding agent/main close resps. Returns the escalation stamp line or None."""
    debt = resp_debt(names)
    if not debt: return None
    return (f"ESCALATION resp-debt {lane} debt={len(debt)} oldest {debt[0]}: builder pick NOT blocked "
            f"(OPS-LANE-TLDR v12 escalation-only, n-2348); agent/main close the missing resps")

# ── mint-on-claim (sprint 14:27/14:34, Hadi 12:19 mint >=2 rounds ahead): lanes claim faster
# than the 5-min sprint mints, so depth collapses between sprints and a lane sits empty while
# rounds are owed. The claim itself tops the type up: after a test claim stands, mint until each
# side holds >=2 open (CLAIMABLE/HELD/PENDING) test instances of the type. Mechanical sources
# only, never a guessed input: (1) pair copy-mint — the claimed round missing its other side is
# copy-minted on the claimed round's exact pins (existing practice, n-2184); (2) next-round fills
# leads/sprint authored ahead in job_types/_plan_jobs/mint_queue.json (same fill shape jobs.mint
# takes; pipeline.py/mint_followons.py hold no next-input source for test rounds — pipeline only
# prints MINT-AHEAD THIN, mint_followons mints graduated production follow-ons). No queue entry =
# mint nothing and log why. Never production, never a held type, never past graduation (stars +
# distinct rounds in flight capped at 5), never at a moved type version. A mint failure logs and
# the claim stands. OPEN FOR NOEMA (D36 mint-on-claim proposal): queue as the next-input source,
# both-sides top-up on either side's claim, held type mints no test top-up either, cap arithmetic.
MINT_QUEUE = os.path.join(HERE, "..", "..", "job_types", "_plan_jobs", "mint_queue.json")
MINT_AHEAD_DEPTH = 2
DEPTH_STATES = ("CLAIMABLE", "HELD", "PENDING")          # open ahead: claimable now + HELD-chain
INFLIGHT_STATES = DEPTH_STATES + ("CLAIMED", "RUNNING", "SUBMITTED", "SEALED", "IN_REVIEW")   # MAIN-2021p: IN_REVIEW/SEALED rounds still in flight for the graduation cap (C110/C147)
import re as _re_moc
# Suffix (group 3, preserved verbatim by the pair copy-mint swap): optional variant
# letter (R4C) and/or hyphen segments (redo -R1-R, version -R2-V11; 15:00 manifesto:
# redo ids never matched, so their Noema counterpart was never copy-minted). Segments
# are uppercase-led alnum only — trailing hyphen / lowercase / digit-led = junk, no match.
ROUND_RE = _re_moc.compile(r"-(ravi|noema)-R(\d+)((?:[A-Z])?(?:-[A-Z][A-Z0-9]*)*)$")

def round_of(iid):
    m = ROUND_RE.search(str(iid or ""))
    return (m.group(1), int(m.group(2))) if m else None

def ledger_stars(path=None):
    """{type: stars earned} from the star ledger; unreadable = {} (cap then rests on rounds in flight)."""
    try: doc = _j.load(open(path or LEDGER))
    except Exception: return {}
    return {j["type"]: len(j.get("stars") or []) for j in doc.get("jobs") or [] if j.get("type")}

def load_mint_queue(path=None):
    """(entries, error): entries = [{type, fill}] authored ahead; missing file = empty, no error."""
    p = path or MINT_QUEUE
    if not os.path.exists(p): return [], None
    try:
        doc = _j.load(open(p)); q = doc["queue"]
        if not isinstance(q, list): raise ValueError("queue is not a list")
        return q, None
    except Exception as e:
        return [], f"mint_queue.json unreadable ({e})"

_GATE_TREE = None
def queue_gate_errs(entry, gate_fn=None):
    """A-126 landed-tree gate (n-2367, third recurrence): a queued fill whose
    source is absent at the landed head or whose pin is stale vs head must
    not mint silently. Returns [named errors]; empty = may mint. Refusal
    leaves the entry queued for the lead -- never guess a repin (registry
    re-pin at mint-on-claim, n-2359, is a separate decision, not here).
    Gate unreadable = refuse (fail closed), named in the log."""
    if gate_fn is not None:
        return list(gate_fn(entry) or [])
    global _GATE_TREE
    try:
        import mint_queue_gate
        if _GATE_TREE is None:
            _mk = lambda: mint_queue_gate.Tree(os.environ.get("SZ_REPO") or REPO,
                                               os.environ.get("SZ_HEAD_REF") or "FETCH_HEAD")
            _GATE_TREE = _mk()
            if getattr(_GATE_TREE, "error", None):
                # ASKSW2 (A-224): a concurrent fetch can leave FETCH_HEAD unreadable for a moment;
                # one retry before refusing every entry this wake. Still fails closed after it.
                import time as _t; _t.sleep(GATE_RETRY_S)
                _GATE_TREE = _mk()
        return mint_queue_gate.validate_entry(entry, _GATE_TREE)
    except BaseException as e:
        return [f"mint_queue gate unavailable ({str(e).splitlines()[0] if str(e) else e}) -- refusing (fail closed)"]

GATE_RETRY_S = 2   # ASKSW2 (A-224) one landed-head retry delay

def _swap_fill(fm, new_iid, new_side):
    """Copy-mint fill from the claimed instance: declared instance_fill keys + routing fields,
    instance id and lead inbox swapped everywhere they occur. Same source pins, same input."""
    import copy
    old_iid, old_side = fm["instance_id"], side_of(fm)
    keys = jobs.declared_fill_keys(fm.get("instance_fill") or [])
    fill = {k: copy.deepcopy(fm[k]) for k in keys if k in fm}
    for k in ("scope", "priority", "depends_on_instances", "parent_instance", "deadline"):
        if k in fm: fill[k] = copy.deepcopy(fm[k])
    def swap(v):
        if isinstance(v, str):
            return (v.replace(old_iid, new_iid)
                     .replace(f"inbox_{old_side}", f"inbox_{new_side}")
                     .replace(f"registry-test-{old_side}.json", f"registry-test-{new_side}.json")
                     .replace(f"({old_side})", f"({new_side})")
                     .replace(f"{old_side} side", f"{new_side} side"))
        if isinstance(v, list): return [swap(x) for x in v]
        if isinstance(v, dict): return {k: swap(x) for k, x in v.items()}
        return v
    fill = swap(fill)
    # A-6: a swapped per-side registry path needs its own blob pin, not the
    # other side's — recompute source sha for any registry-test-<new> source.
    for s in fill.get("source") or []:
        if isinstance(s, dict) and f"registry-test-{new_side}.json" in str(s.get("path") or "") and s.get("sha"):
            for cand in (s["path"], os.path.join(HERE, "..", "..", "..", s["path"]),
                         os.path.join(HERE, "..", "..", s["path"].removeprefix("plans/"))):
                try: data = open(cand, "rb").read()
                except OSError: continue
                import hashlib as _hl
                s["sha"] = _hl.sha1(b"blob %d\0" % len(data) + data).hexdigest(); break
    fill.update(instance_id=new_iid, side=new_side, run_kind="test")
    if fill.get("lead_inbox"): fill["lead_inbox"] = f"inbox_{new_side}"
    return fill

def mint_on_claim(claimed, instances, mint_fn=None, grads=None, holds=None, stars=None,
                  queue=None, queue_path=None, type_version=None, gate_fn=None):
    """Top up after a test claim stands. instances = fm dicts (claimed included, CLAIMED).
    Returns (minted_ids, log_lines, queue_changed). Never raises: a mint failure logs, claim stands.
    queue given = in-memory (selftest; caller owns it, mutated copy returned via queue_changed flag
    only) — pass queue_path=None with queue to keep it off disk. Default: read/write MINT_QUEUE."""
    logs, minted = [], []
    try:
        tid = claimed.get("type_id"); iid = claimed.get("instance_id")
        if (claimed.get("run_kind") or "test") != "test":
            return [], [f"{iid}: run_kind {claimed.get('run_kind')} — mint-on-claim tops up test rounds only"], False
        if grads is None: grads = graduated_types()
        if tid in grads:
            return [], [f"{tid} graduated (v{grads[tid]}): no test top-up past graduation"], False
        if holds is None: holds = production_holds.load()
        if production_holds.BROKEN in holds or tid in holds:
            return [], [f"{tid} under production hold: mint-on-claim mints nothing for a held type"], False
        _blocks = stamp_deadline_blocks(instances)
        if tid in _blocks:   # Hadi 22:08: minting never blocks on review wait; the review expires instead
            logs += ([f"{tid} review-deadline: {len(_blocks[tid])} SUBMITTED/IN_REVIEW instance(s) past "
                      f"{STAMP_DEADLINE_MIN}m unstamped — mint proceeds, cross-review reassigned "
                      f"(core/jobs/review_deadline.py)"]
                     + main_stamp_actions({tid: _blocks[tid]}))
        got = round_of(iid)
        if not got:
            return [], [f"{iid}: no -(ravi|noema)-R<n> round in id — next round not mechanical, mint nothing"], False
        side, rnd = got
        if type_version is None:
            type_version = jobs.read(jobs.type_path(tid))[0].get("version")
        if str(type_version) != str(claimed.get("type_version")):
            return [], [f"{tid} type file v{type_version} != claimed round v{claimed.get('type_version')} "
                        f"— version moved, lead mints the next round, mint nothing"], False
        if mint_fn is None: mint_fn = jobs.mint
        mine = [f for f in instances if f.get("type_id") == tid and (f.get("run_kind") or "test") == "test"]
        depth = {s: sum(1 for f in mine if side_of(f) == s and f.get("lifecycle") in DEPTH_STATES
                        and f.get("instance_id") != iid) for s in ("ravi", "noema")}
        inflight_rounds = {round_of(f.get("instance_id"))[1] for f in mine
                           if f.get("lifecycle") in INFLIGHT_STATES and round_of(f.get("instance_id"))}
        if stars is None: stars = ledger_stars().get(tid, 0)
        room = 5 - stars - len(inflight_rounds)   # new rounds that can still earn a star before graduation
        existing = {f.get("instance_id") for f in instances}
        # (1) pair copy-mint: claimed round missing its other side
        other = "noema" if side == "ravi" else "ravi"
        pair_iid = ROUND_RE.sub(lambda m: f"-{other}-R{m.group(2)}{m.group(3) or ''}", iid)
        # pair copy unconditional on depth (n-2227: depth gate skipped U2-R21 pair; broken pair != top-up)
        if pair_iid not in existing:
            try:
                mint_fn(tid, _swap_fill(claimed, pair_iid, other))
                minted.append(pair_iid); existing.add(pair_iid); depth[other] += 1
                logs.append(f"copy-minted pair {pair_iid} on {iid} pins (depth {other} {depth[other]})")
            except BaseException as e:
                logs.append(f"copy-mint {pair_iid} failed ({str(e).splitlines()[0] if str(e) else e}); claim stands")
        # (2) next rounds from the authored-ahead queue, both sides to depth
        need = {s: MINT_AHEAD_DEPTH - depth[s] for s in depth if depth[s] < MINT_AHEAD_DEPTH}
        if not need:
            logs.append(f"{tid} depth ravi {depth['ravi']} noema {depth['noema']} >= {MINT_AHEAD_DEPTH}: nothing minted")
            return minted, logs, False
        if room <= 0:
            logs.append(f"{tid} stars {stars} + rounds in flight {sorted(inflight_rounds)} reach graduation: "
                        f"no new round minted (depth short {need} until a round resolves)")
            return minted, logs, False
        on_disk = queue is None
        if on_disk:
            queue, err = load_mint_queue(queue_path)
            if err: logs.append(f"{err}: mint nothing"); return minted, logs, False
        queue = list(queue); changed = False; new_rounds = set()
        i = 0
        while need and i < len(queue):
            entry = queue[i]; fill = (entry or {}).get("fill") or {}
            fiid = fill.get("instance_id"); fgot = round_of(fiid)
            if entry.get("type") != tid or not fgot or fgot[0] not in need:
                i += 1; continue
            if (fill.get("run_kind") or "test") != "test":
                logs.append(f"queue {fiid}: run_kind {fill.get('run_kind')} — mint-on-claim never mints production; entry left"); i += 1; continue
            if fill.get("side") != fgot[0]:
                logs.append(f"queue {fiid}: side {fill.get('side')!r} != id side {fgot[0]}; entry left"); i += 1; continue
            if fiid in existing:
                logs.append(f"queue {fiid}: already minted — entry dropped"); queue.pop(i); changed = True; continue
            if fgot[1] <= rnd:
                logs.append(f"queue {fiid}: round {fgot[1]} <= claimed round {rnd}; entry left for lead"); i += 1; continue
            if fgot[1] not in inflight_rounds and fgot[1] not in new_rounds and len(new_rounds) >= room:
                logs.append(f"queue {fiid}: round would pass graduation cap (stars {stars}, room {room}); entry left"); i += 1; continue
            if on_disk or gate_fn is not None:
                gerrs = queue_gate_errs(entry, gate_fn)
                if gerrs:
                    logs.append(f"queue {fiid}: mint_queue gate REFUSED -- " + "; ".join(gerrs) + "; entry left, mint nothing")
                    i += 1; continue
            try:
                mint_fn(tid, dict(fill))
            except BaseException as e:
                logs.append(f"mint {fiid} failed ({str(e).splitlines()[0] if str(e) else e}); claim stands, entry left at queue head")
                break
            queue.pop(i); changed = True; minted.append(fiid); existing.add(fiid)
            new_rounds.add(fgot[1]); depth[fgot[0]] += 1
            need[fgot[0]] -= 1
            if need[fgot[0]] <= 0: del need[fgot[0]]
            logs.append(f"minted {fiid} from mint_queue (depth {fgot[0]} {depth[fgot[0]]})")
        if need:
            logs.append(f"{tid} depth short {need}: no mechanical next-input source "
                        f"(mint_queue.json holds no usable {tid} fill for {sorted(need)}) — mint nothing, "
                        f"lead/sprint enqueues fills ahead; inputs are never guessed")
        if changed and on_disk:
            p = queue_path or MINT_QUEUE
            tmp = p + ".tmp"
            with open(tmp, "w") as fh: _j.dump({"_about": MINT_QUEUE_ABOUT, "queue": queue}, fh, indent=1)
            os.replace(tmp, p)
        return minted, logs, changed
    except BaseException as e:
        logs.append(f"mint-on-claim failed ({str(e).splitlines()[0] if str(e) else e}); claim stands")
        return minted, logs, False

def mint_on_empty(side, instances, mint_fn=None, grads=None, holds=None, stars=None,
                  queue=None, queue_path=None, lane_names=None, type_lanes_fn=None, gate_fn=None):
    """A-109 mint-on-empty: mint_on_claim only fires after a claim, so a lane with
    nothing claimable never drains mint_queue (deadlock: claimable 0 on all lanes
    while authored fills sat queued, sprint 22:42). When pick finds no build work
    for a builder (test) lane, mint ONE usable queued fill for this lane's side
    before the review fallback / picked-none; the claim that follows copy-mints
    the pair and tops depth up via mint_on_claim. Same guards as mint_on_claim's
    queue section: test fills side == id side == lane side; production reservoir
    fills (Hadi 2026-12-17 01:46 mint-all, n-2392: 40 pool fills had NO consumer --
    mint-on-claim/on-empty both refused production, so the reservoir could never
    drain) mint only when the type is graduated, not production-held, side pool,
    lane fits and the landed-tree gate passes. Not already
    minted (stale entry dropped), never a graduated or production-held type, and
    never a new round past the graduation cap (stars + distinct rounds in flight
    < 5; completing an in-flight round's pair adds no round, so it may mint at
    room 0). Lane fit: the type's default_lane/side_chats must meet this lane.
    Returns (minted_ids, log_lines, queue_changed); never raises."""
    logs, minted = [], []
    try:
        if side not in ("ravi", "noema"):
            return [], [f"side {side!r}: mint-on-empty needs a known lane side, mint nothing"], False
        if grads is None: grads = graduated_types()
        if holds is None: holds = production_holds.load()
        if stars is None: stars = ledger_stars()
        if mint_fn is None: mint_fn = jobs.mint
        if type_lanes_fn is None:
            def type_lanes_fn(tid):
                tfm, _ = jobs.read(jobs.type_path(tid))
                return set(tfm.get("side_chats") or []) | {tfm.get("default_lane")}
        on_disk = queue is None
        if on_disk:
            queue, err = load_mint_queue(queue_path)
            if err: return [], [f"{err}: mint nothing"], False
        queue = list(queue); changed = False
        existing = {f.get("instance_id") for f in instances}
        i = 0
        while i < len(queue):
            entry = queue[i] or {}; fill = entry.get("fill") or {}
            tid = entry.get("type"); fiid = fill.get("instance_id"); fgot = round_of(fiid)
            if (fill.get("run_kind") or "test") == "production":
                # reservoir production fill: pool side, graduated + unheld only
                if not tid or fill.get("side") != "pool":
                    i += 1; continue
                if fiid in existing:
                    logs.append(f"queue {fiid}: already minted — entry dropped"); queue.pop(i); changed = True; continue
                if tid not in grads:
                    logs.append(f"queue {fiid}: {tid} not graduated: production reservoir fill left"); i += 1; continue
                if production_holds.BROKEN in holds or tid in holds:
                    logs.append(f"queue {fiid}: {tid} under production hold: mint nothing for a held type; entry left"); i += 1; continue
                if lane_names is not None:
                    try: tl = type_lanes_fn(tid)
                    except BaseException as e:
                        logs.append(f"queue {fiid}: {tid} lanes unreadable ({str(e).splitlines()[0] if str(e) else e}); entry left"); i += 1; continue
                    if not (tl & set(lane_names)):
                        logs.append(f"queue {fiid}: {tid} lanes {sorted(x for x in tl if x)} do not fit this lane {sorted(lane_names)}; entry left"); i += 1; continue
                if on_disk or gate_fn is not None:
                    gerrs = queue_gate_errs(entry, gate_fn)
                    if gerrs:
                        logs.append(f"queue {fiid}: mint_queue gate REFUSED -- " + "; ".join(gerrs) + "; entry left, mint nothing")
                        i += 1; continue
                try:
                    mint_fn(tid, dict(fill))
                except BaseException as e:
                    logs.append(f"mint {fiid} failed ({str(e).splitlines()[0] if str(e) else e}); entry left, next fill tried")
                    i += 1; continue   # ASKSW2 (A-178): one failing fill must not block every later fill each wake
                queue.pop(i); changed = True; minted.append(fiid)
                logs.append(f"minted {fiid} from mint_queue (mint-on-empty production reservoir: graduated {tid}, pool)")
                break
            if not tid or not fgot or fgot[0] != side:
                i += 1; continue   # other side's fill: that side's empty lane mints it
            if fill.get("side") != fgot[0]:
                logs.append(f"queue {fiid}: side {fill.get('side')!r} != id side {fgot[0]}; entry left"); i += 1; continue
            if fiid in existing:
                logs.append(f"queue {fiid}: already minted — entry dropped"); queue.pop(i); changed = True; continue
            if tid in grads:
                logs.append(f"queue {fiid}: {tid} graduated (v{grads[tid]}): no test mint past graduation; entry left"); i += 1; continue
            if production_holds.BROKEN in holds or tid in holds:
                logs.append(f"queue {fiid}: {tid} under production hold: mint nothing for a held type; entry left"); i += 1; continue
            if lane_names is not None:
                try: tl = type_lanes_fn(tid)
                except BaseException as e:
                    logs.append(f"queue {fiid}: {tid} lanes unreadable ({str(e).splitlines()[0] if str(e) else e}); entry left"); i += 1; continue
                if not (tl & set(lane_names)):
                    logs.append(f"queue {fiid}: {tid} lanes {sorted(x for x in tl if x)} do not fit this lane {sorted(lane_names)}; entry left"); i += 1; continue
            inflight = {round_of(f.get("instance_id"))[1] for f in instances
                        if f.get("type_id") == tid and (f.get("run_kind") or "test") == "test"
                        and f.get("lifecycle") in INFLIGHT_STATES and round_of(f.get("instance_id"))}
            room = 5 - stars.get(tid, 0) - len(inflight)
            if fgot[1] not in inflight and room <= 0:
                logs.append(f"queue {fiid}: round would pass graduation cap ({tid} stars {stars.get(tid, 0)} + "
                            f"rounds in flight {sorted(inflight)} reach graduation, room {room}); entry left"); i += 1; continue
            if on_disk or gate_fn is not None:
                gerrs = queue_gate_errs(entry, gate_fn)
                if gerrs:
                    logs.append(f"queue {fiid}: mint_queue gate REFUSED -- " + "; ".join(gerrs) + "; entry left, mint nothing")
                    i += 1; continue
            try:
                mint_fn(tid, dict(fill))
            except BaseException as e:
                logs.append(f"mint {fiid} failed ({str(e).splitlines()[0] if str(e) else e}); entry left, next fill tried")
                i += 1; continue   # ASKSW2 (A-178): R7 input_sha repeat left FRESH-CHECK at head and starved the lane
            queue.pop(i); changed = True; minted.append(fiid)
            logs.append(f"minted {fiid} from mint_queue (mint-on-empty: no build work claimable for {side})")
            break   # one fill per wake: the claim copy-mints the pair, mint_on_claim tops up
        if changed and on_disk:
            p = queue_path or MINT_QUEUE; tmp = p + ".tmp"
            with open(tmp, "w") as fh: _j.dump({"_about": MINT_QUEUE_ABOUT, "queue": queue}, fh, indent=1)
            os.replace(tmp, p)
        return minted, logs, changed
    except BaseException as e:
        logs.append(f"mint-on-empty failed ({str(e).splitlines()[0] if str(e) else e}); picked-none stands")
        return minted, logs, False

MINT_QUEUE_ABOUT = ("Next-input fills authored ahead by leads/sprint, consumed by lane_wake mint-on-claim "
                    "(claim tops each side to >=2 open test instances). Entry: {type, fill} with fill in "
                    "jobs.mint shape, run_kind test, instance_id <TYPE>-<scope>-<side>-R<n>. No entry = "
                    "picker mints nothing and logs why; inputs are never guessed.")

def mint_commit(iids, worker, side, queue_changed=False, runner=subprocess.run):
    """Queue the mint-on-claim commit (minted instances + queue) so the other side sees them."""
    jc = os.path.join(HERE, "..", "..", "context", "jobcommit.py")
    files = [f"plans/job_instances/{i}.md" for i in iids]
    if queue_changed: files.append("plans/job_types/_plan_jobs/mint_queue.json")
    cmd = [sys.executable, jc, f"MINTONCLAIM-{worker}", f"mint-on-claim top-up {', '.join(iids)}",
           "--files"] + files + ["--author", side or "ravi"]   # ASKSW2 (A-241/A-231): one argv per path; jobcommit never splits commas
    try:
        r = runner(cmd, capture_output=True, text=True, timeout=120, env=_jc_env())
    except Exception as e:
        return False, f"jobcommit raised {e}"
    return r.returncode == 0, (r.stdout + r.stderr).strip()[-300:]

# ── instruction injection pipeline: fixed order, each injector returns (name, summary, text) or None
def inj_instance(fm, lane):
    return ("instance", fm["instance_id"], f"CLAIMED {fm['instance_id']} · kill at {fm.get('kill_at')} ({fm.get('kill_at_minutes')} min)\n"
            f"OBJECTIVE: {fm.get('objective')}\nTARGET FILES: {fm.get('target_files')}\nTARGET PATHS: {fm.get('target_paths')}\n"
            f"MAY CREATE: {fm.get('may_create_paths')}\nSOURCE: {fm.get('source')}\n")

def inj_history(fm, lane):
    hb = history.history_block(fm)
    if not hb: return None
    n = sum(1 for l in hb.splitlines() if l.strip().startswith("- "))
    rd = [l for l in hb.splitlines() if l.startswith("READ these files first (git): ")]
    m = len([x for x in rd[0].split(": ", 1)[1].split(", ") if x.strip()]) if rd else 0
    return ("history", f"{n} lines, {m} files", hb + "\nAnswer `history_read:` in your TLDR: each file above and what you did differently.")

def inj_overlay(fm, lane):
    names = [lane] + sorted(jobs.lane_names(lane) - {lane})
    got = [(n, os.path.join(jobs.TYPES, "lanes", n + ".md")) for n in names]
    got = [(n, f) for n, f in got if os.path.exists(f)]
    if not got: return None
    return ("overlay", ",".join(n for n, _ in got), "\n".join(f"LANE OVERLAY ({n}):\n" + open(f).read() for n, f in got))

def inj_standards(fm, lane):
    req = fm.get("standards_groups") or fm.get("requires_standards") or []
    if not req: return None
    vj, std = standards_for(fm)
    out = [f"PROJECT STANDARDS from {vj} — defined for this project; apply them where relevant:"]
    for k in req: out.append(f"--- video · {k} ---\n" + _j.dumps(std[k], indent=1, ensure_ascii=False))
    import re as _re   # unit (and rare beat) standards are APPENDED, never replace the video's (Hadi 2026-12-15 02:07)
    vdir = os.path.dirname(os.path.abspath(vj))
    for uf in [f for f in (fm.get("target_files") or []) if f.endswith(".json")]:
        up = uf if os.path.isabs(uf) else (uf if os.path.exists(uf) else os.path.join(vdir, uf))
        try: unit = _j.load(open(up))
        except Exception: continue
        ustd = unit.get("standards") or {}
        for k in [k for k in req if ustd.get(k)]:
            out.append(f"--- unit {unit.get('id', uf)} · {k} (added for this unit) ---\n" + _j.dumps(ustd[k], indent=1, ensure_ascii=False))
        for tp in fm.get("target_paths") or []:
            m = _re.match(r"/beats/(\d+)", tp); beats = unit.get("beats") or []
            if m and int(m.group(1)) < len(beats):
                b = beats[int(m.group(1))]
                for k in [k for k in req if (b.get("standards") or {}).get(k)]:
                    out.append(f"--- beat {b.get('id')} · {k} (this beat only) ---\n" + _j.dumps(b["standards"][k], indent=1, ensure_ascii=False))
    return ("standards", ",".join(req), "\n".join(out))

LAYER_CONTRACT = """LAYER CONTRACT (you are the WORKER; map plans/job_types/lanes/RESPONSIBILITIES.md). Why each line: you hold one job's
context; the side-chat agent is a different session, so it is the first review and owns communication; the lead sees both
sides and owns Hadi, stars and cross-lead review.
- Already done for you: the claim (lane_wake is the only claimer). If the type says to claim or write claimed_by, verify
  claimed_by = you and move on; do not claim again.
- You do: the type's steps, its checks, the seal, one commit, the TLDR with `actions:`.
- The type's 'submit note' / 'note to the lead inbox' is the job's submit RECORD: write it exactly at the path its
  deliverable check names (evidence the check reads), nothing more. It is not a message. (Older types still name a lead
  inbox path; types move it to <instance_id>.files/submit.md at their next version, check_types W-LAYER lists them.)
- You never: post to team channels or HQ, write any other note, message or voice anything to Hadi or Noema, review or judge
  your own output, decide accept/reject/rerun, reactivate or redo. Each of those goes in `actions:` for the agent."""

def inj_layer(fm, lane):
    return ("layer", "worker", LAYER_CONTRACT)

def floor_lint(text, source, descriptive=False):
    """D32/C164 one-sided bias gate (Hadi 2026-12-16 13:21-13:22; Noema queueR278):
    every injected skill line is tagged `floor:` (forbids a bad trait, carrying its
    bad example / measured defect) or `decision:` (sourced Hadi ruling / std id).
    Untagged lines and copy-this-look lines refuse injection (raise, before claim).
    Headings/blank lines are structure, not bias. descriptive=True (STYLE_PAIRS.md,
    whose tables/prose describe the approved range and bind nothing) lints only
    normative bullet/numbered lines — but a copy-look imperative anywhere refuses."""
    import re as _re
    bad = []
    for n, raw in enumerate(text.splitlines(), 1):
        ln = raw.strip()
        if not ln or ln.startswith("#") or ln == "---":
            continue
        body = _re.sub(r"^(?:[-*+]|\d+[.)])\s+", "", ln)
        normative = body != ln or body.lower().startswith(("floor:", "decision:"))
        low = body.lower()
        # copy-this-look narrows legitimate variation even when tagged; a negated
        # form ("never copy the look") is a floor, not a target.
        m = _re.search(r"\b(copy|match|replicate|imitate)\b[^.]{0,40}\b(look|style|appearance)\b"
                       r"|\bcopy this\b|\b(look|style) (exactly )?like the (approved|example)", low)
        if m and not _re.search(r"\b(never|not|no|don'?t|do not)\b[^.]{0,30}$", low[:m.start()]):
            bad.append(f"{source}:{n} copy-look line refused: {ln[:90]}"); continue
        if descriptive and not normative:
            continue
        if low.startswith("floor:"):
            if not _re.search(r"\bbad:|\bbad example\b|\bcite\b|\bmeasured\b|\bdefect\b", low):
                bad.append(f"{source}:{n} floor: without bad example/measured defect: {ln[:90]}")
        elif low.startswith("decision:"):
            if not _re.search(r"hadi[^)]*\d|\bstd\s*[a-z]?\d|\bsource:", low):
                bad.append(f"{source}:{n} decision: without sourced Hadi ruling/std id: {ln[:90]}")
        else:
            bad.append(f"{source}:{n} untagged skill/style line (floor:/decision: required): {ln[:90]}")
    if bad:
        raise ValueError("FLOOR LINT (D32 one-sided bias) refuses injection — " + "; ".join(bad[:4])
                         + (f"; +{len(bad) - 4} more" if len(bad) > 4 else ""))
    return True

def skill_for(fm):
    """D18 injector source: (relpath, text, sha256) or None (merged with Noema queueR141).
    Declared `skill:` front matter must exist non-empty or raise (STOP before claim).
    Undeclared: _skills/<TYPE>.skill.md injects by convention when present, absent = no
    skill. Lines marked [contested ...] park out of the injection until settled."""
    import hashlib
    declared = fm.get("skill"); rel = None
    if declared:
        rel = str(declared)
        for pre in ("plans/job_types/", "job_types/"):
            if rel.startswith(pre): rel = rel[len(pre):]
    else:
        cand = os.path.join("_skills", f"{fm.get('type_id')}.skill.md")
        if os.path.exists(os.path.join(jobs.TYPES, cand)): rel = cand
    if not rel: return None
    path = os.path.join(jobs.TYPES, rel)
    text = open(path).read()  # declared-but-missing raises here, before claim
    if not text.strip(): raise ValueError(f"skill file empty: {path}")
    body = "\n".join(ln for ln in text.splitlines() if "[contested" not in ln.lower()).strip() + "\n"
    floor_lint(body, os.path.join("plans/job_types", rel))   # D32/C164: untagged/copy-look refuses before claim
    return (os.path.join("plans/job_types", rel), body, hashlib.sha256(body.encode()).hexdigest())

def inj_skill(fm, lane):
    try: got = skill_for(fm)
    except ValueError as e:
        return ("skill", f"{fm.get('type_id')}@FLOOR-LINT",
                f"JOB SKILL STOP: {e}. Do not run on unlinted craft; BLOCKED in your TLDR actions for the agent.")
    if not got: return None
    p, body, sha = got
    if fm.get("skill_sha") and fm["skill_sha"] != sha:   # skill moved after claim: the pin is the round's craft
        return ("skill", f"{fm.get('type_id')}@PIN-MISMATCH",
                f"JOB SKILL STOP: {p} sha {sha[:12]} != pinned skill_sha {fm['skill_sha'][:12]}. "
                "Do not run on unpinned craft; BLOCKED in your TLDR actions for the agent.")
    return ("skill", f"{fm.get('type_id')}@{sha[:12]}",
            f"JOB SKILL ({p}, sha256 {sha} — craft, not contract; the type's checks still decide):\n" + body)

# D32/C164 style examples (Hadi 2026-12-16 13:21-13:22; Noema queueR278): approved pages of the
# unit's space + contrast pair + BAD examples at pickup, pinned by sha like skill_sha so both
# sides of a round saw the same examples. One-sided bias only: examples show the approved RANGE,
# never a target to copy; floors (skill) forbid bad traits, decisions cite sourced Hadi rulings.
STYLE_TYPES = {"PDF-SEG-DRAFT", "PDF-PANEL-IMAGE", "PDF-SEG-IMAGE", "PDF-ASSEMBLE",
               "PDF-LEGIBILITY", "PDF-FRESH-CHECK"}   # design set; a type may also declare style_examples: true (false = opt out)
STYLE_EXAMPLES = {  # git-landed approved PDFs (example PNGs cannot land: jobcommit binary route is job_instances-only)
    "workshop": [("context/units/unit-01/unit-01-APPROVED-v9.pdf", 3, "U1 v9 FINAL 100"),
                 ("context/units/unit-03-APPROVED-v5.pdf", 6, "U3 v5 FINAL"),
                 ("context/units/unit-04-APPROVED-v7.pdf", 2, "U4 v7 FINAL")],
    "computer_space": [("context/units/unit-05-APPROVED-v7.pdf", 4, "U5 v7 FINAL"),
                       ("context/units/unit-05-APPROVED-v7.pdf", 17, "U5 v7 FINAL")],
}
STYLE_BAD = [("job_instances/PDF-ASSEMBLE-U12-ravi-R1/unit-12.pdf", 2, "photo/cinematic, typed captions, no balloons (~30/100 Ravi, shown Hadi 12-16)"),
             ("context/units/unit-06/unit-06-storyboard-v4.pdf", 2, "bent arrows, no fading grid, confusable axes (Hadi 75, 2026-12-14)")]

def style_space(unit):
    """Unit id -> space (Hadi 2026-12-13 07:13); outside 1-14 is a STOP, never a guess."""
    if unit is None or not 1 <= unit <= 14: raise ValueError(f"style: unit {unit!r} outside 1-14, space unknown (STOP, not a guess)")
    return "workshop" if unit <= 4 or unit == 14 else "computer_space"

def style_for(fm, root=None):
    """(space, text, sha256) or None. Declared/opted types only; missing library/example raises
    (STOP before claim, same place skill_for raises). sha covers STYLE_PAIRS.md + every listed
    example/bad file's bytes, so a moved example after claim is a pin mismatch, never silent."""
    import hashlib, re as _re
    if fm.get("style_examples") is False: return None
    if not fm.get("style_examples") and fm.get("type_id") not in STYLE_TYPES: return None
    raw = (fm.get("scope") or {}).get("unit") or fm.get("unit")
    m = _re.search(r"(\d+)", str(raw or ""))
    space = style_space(int(m.group(1)) if m else None)
    root = root or os.path.abspath(os.path.join(HERE, "..", ".."))
    pairs = open(os.path.join(root, "plan", "style_library", "STYLE_PAIRS.md"), "rb").read()
    floor_lint(pairs.decode(), "plans/plan/style_library/STYLE_PAIRS.md", descriptive=True)   # D32/C164
    h = hashlib.sha256(pairs); lines = []
    for kind, items in (("APPROVED RANGE (examples, not targets — render the named page, do not copy the look)", STYLE_EXAMPLES[space]),
                        ("BAD (what the floors refuse; measured defect + source in STYLE_PAIRS.md)", STYLE_BAD)):
        lines.append(kind + ":")
        for rel, page, label in items:
            # queueR309: queueR306 degraded a missing BAD example loudly while
            # unit-06-storyboard-v4.pdf was absent from git; that file landed
            # (r-1248/r-1250), so the degradation expiry is met — absence of
            # ANY listed example, approved or BAD, STOPs before claim again.
            # A contrast object that silently vanishes is a false pin.
            h.update(open(os.path.join(root, rel), "rb").read())
            lines.append(f"- plans/{rel} p{page} ({label})")
    other = "computer_space" if space == "workshop" else "workshop"
    text = (f"STYLE EXAMPLES (D32, space={space}; contrast space={other} — read the pair in STYLE_PAIRS below, "
            f"do not copy the other space's setting into this unit; one-sided bias: floors forbid bad traits, "
            f"nothing here narrows legitimate variation):\n" + "\n".join(lines) +
            "\n--- plans/plan/style_library/STYLE_PAIRS.md ---\n" + pairs.decode())
    return (space, text, h.hexdigest())

def inj_style(fm, lane, root=None):
    try: got = style_for(fm, root)
    except ValueError as e:
        if "FLOOR LINT" not in str(e): raise
        return ("style", "FLOOR-LINT",
                f"STYLE EXAMPLES STOP: {e}. Do not run on unlinted examples; BLOCKED in your TLDR actions for the agent.")
    if not got: return None
    space, text, sha = got
    if fm.get("style_sha") and fm["style_sha"] != sha:
        return ("style", f"{space}@PIN-MISMATCH",
                f"STYLE EXAMPLES STOP: library sha {sha[:12]} != pinned style_sha {fm['style_sha'][:12]}. "
                "Do not run on unpinned examples; BLOCKED in your TLDR actions for the agent.")
    return ("style", f"{space}@{sha[:12]}", text)

INJECTORS = [inj_instance, inj_layer, inj_history, inj_overlay, inj_standards, inj_skill, inj_style]   # add a new injection here, with a selftest plant

CLAIM_RECEIPT_DIR = os.path.expanduser(os.environ.get("SZ_CLAIM_RECEIPT_DIR", "~/workspace/scratch/claims"))

def claim_receipt(iid, worker, inj, out_dir=None):
    """A-175 (Production 0050, PDF-SEG-DRAFT-U7S1-noema-REG1 sealed BLOCKED): --claim printed the whole
    ~36 KB instruction injection to stdout; the worker's runtime safety check treated that instruction-dense
    tool output as untrusted and halted before step 2. Production 0053 (same type, same other-side path)
    redirected the claim output to a file, read it, and finished DONE. So the claim writes the injection to
    a file (atomic tmp+rename) and prints a compact factual receipt: CLAIMED line, INJECTED manifest, file
    path + sha256 + size. The file is the picker's own output; the worker reads it as a file. --inline keeps
    the old stdout form."""
    import hashlib
    d = out_dir or CLAIM_RECEIPT_DIR
    os.makedirs(d, exist_ok=True)
    path = os.path.join(d, f"{worker}-{iid}.md")
    tmp = path + ".tmp"
    with open(tmp, "w") as fh: fh.write(inj)
    os.replace(tmp, path)
    raw = inj.encode()
    lines = inj.splitlines()
    manifest = next((l for l in lines if l.startswith("INJECTED: ")), "INJECTED: none")
    claimed = next((l for l in lines if l.startswith("CLAIMED ")), f"CLAIMED {iid}")
    return (f"{claimed}\n{manifest}\n"
            f"INSTRUCTIONS FILE: {path} · sha256 {hashlib.sha256(raw).hexdigest()} · {len(raw)} bytes · {len(lines)} lines\n"
            "contents: instance objective/targets, layer contract, history, standards, skill, style, type instructions "
            "(written by lane_wake for this claim; read it in full with the read tool before step 2)")

def inject(fm, body, lane, injectors=None):
    parts = [r for r in (f(fm, lane) for f in (injectors or INJECTORS)) if r]
    manifest = " · ".join(f"{n}({s})" for n, s, _ in parts) + f" · type({fm.get('type_id')}@v{fm.get('type_version')})"
    return (f"INJECTED: {manifest}\n(copy this line into your TLDR as `injected:` so the agent can check you received it)\n\n"
            + "\n".join(t for _, _, t in parts) + "\nTYPE INSTRUCTIONS:\n" + body)

def selftest():
    import tempfile
    d = tempfile.mkdtemp(); ok = 0
    bare = os.path.join(d, "STANDARDS.draft.json"); _j.dump({"transcript": [1], "visual": [2], "_about": "x"}, open(bare, "w"))
    wrap = os.path.join(d, "video.json"); _j.dump({"standards": {"transcript": [1]}}, open(wrap, "w"))
    fm = {"source": [{"path": "plans/context/compartments/unit-07.json"}, {"path": bare}]}
    vj, std = standards_for(fm); assert vj == bare and std["visual"] == [2] and "_about" not in std; ok += 1   # 1 pinned bare shape (2340 F1)
    assert standards_for({"video_json": wrap})[1]["transcript"] == [1]; ok += 1                                 # 2 wrapped shape
    try: standards_for({"video_json": os.path.join(d, "nope.json")}); raise AssertionError
    except AssertionError: raise
    except Exception: ok += 1                                                                                   # 3 unreadable refuses
    C = lambda iid, **k: ("9999", 10, iid, "p", dict(instance_id=iid, **k), "BODY")
    assert side_of({"instance_id": "X-U7-noema-R4"}) == "noema" and side_of({"instance_id": "X-U7-R4"}) is None; ok += 1  # 4 side read from id
    ch, sk = pick([C("A-noema-R4"), C("B-U7-R4"), C("C-ravi-R4")], side="ravi", gate=lambda fm: None)
    assert ch[2] == "C-ravi-R4" and len(sk) == 2; ok += 1                                       # 5 no-side and other-side never leak (2340 picked Noema's)
    ch, sk = pick([C("P-noema-PROD", run_kind="production", type_id="T", type_version=10)], side="ravi", gate=lambda fm: None, grads={"T": "10"})
    assert ch[2] == "P-noema-PROD" and sk == []; ok += 1                                       # 5b one pool: other-side production pickable (Hadi 12:47)
    ch, sk = pick([C("A-noema-R4", run_kind="test")], side="ravi", gate=lambda fm: None, grads={"T": "10"})
    assert ch is None and len(sk) == 1; ok += 1                                                # 5c test rounds stay side-bound
    ch, sk = pick([C("A-ravi", standards_groups=["audio"], video_json=bare), C("B-ravi")], side="ravi")
    assert ch[2] == "B-ravi" and "missing" in sk[0][1]; ok += 1                                 # 6 a standards-blocked job is skipped, the next runs
    ch, _ = pick([C("A-ravi", standards_groups=["visual"], video_json=bare)], side="ravi"); assert ch; ok += 1   # 7 present standards pass
    out = inject({"instance_id": "A", "type_id": "T", "type_version": 3, "standards_groups": ["visual"], "video_json": bare}, "BODY", "Zz",
                 [inj_instance, inj_standards])
    assert out.startswith("INJECTED: instance(A) · standards(visual) · type(T@v3)") and out.index("PROJECT STANDARDS") < out.index("TYPE INSTRUCTIONS"); ok += 1  # 8 manifest + order
    assert "BLOCKED" not in OPEN; ok += 1                                                        # 9 own BLOCKED never stalls the lane (2330)
    assert INJECTORS.index(inj_layer) == 1 and "lane_wake is the only claimer" in LAYER_CONTRACT and "never: post" in LAYER_CONTRACT; ok += 1  # 10 layer contract injected right after the instance (Hadi 23:57)
    import hashlib as _h
    skd = os.path.join(d, "_skills"); os.makedirs(skd); open(os.path.join(skd, "T.skill.md"), "w").write("- floor: never craft badly; bad: planted defect [selftest]\ndisputed [contested by noema]\n")
    _old = jobs.TYPES; jobs.TYPES = d
    try:
        got = skill_for({"type_id": "T"}); assert got and got[2] == _h.sha256(b"- floor: never craft badly; bad: planted defect [selftest]\n").hexdigest() and "disputed" not in got[1]; ok += 1  # 11 skill found, contested parked, sha of injected body (D18)
        r = inj_skill({"type_id": "T", "skill_sha": got[2]}, "Zz"); assert r[1].startswith("T@") and "floor:" in r[2]; ok += 1  # 12 pinned skill injected
        r = inj_skill({"type_id": "T", "skill_sha": "0" * 64}, "Zz"); assert "PIN-MISMATCH" in r[1] and "STOP" in r[2]; ok += 1  # 13 moved skill refuses, never silent
        assert inj_skill({"type_id": "NOPE"}, "Zz") is None; ok += 1  # 14 no skill file = no injection, no invented craft
        try: skill_for({"type_id": "T", "skill": "_skills/NOPE.skill.md"}); raise AssertionError
        except AssertionError: raise
        except Exception: ok += 1  # 15 declared-but-missing skill refuses before claim (queueR141)
    finally: jobs.TYPES = _old
    # 16-27 D21/D22 production + test-first fallback (Hadi 03:13, 03:59): only graduated types at
    # their graduated version; test lane takes test first, production only when no test pickable
    G = {"T": "10"}
    ch, sk = pick([C("P-ravi-PROD", run_kind="production", type_id="T", type_version=10), C("Q-ravi", type_id="T", type_version=10)], side="ravi", gate=lambda fm: None, grads=G)
    assert ch[2] == "Q-ravi" and sk == []; ok += 1                                            # 16 test available -> test picked, production never outranks it
    ch, sk = pick([C("Q-ravi", type_id="T", type_version=10), C("P-ravi-PROD", run_kind="production", type_id="T", type_version=10)], side="ravi", gate=lambda fm: None, run_kind="production", grads=G)
    assert ch[2] == "P-ravi-PROD" and "test run" in sk[0][1]; ok += 1                         # 17 a production lane never picks a test round
    ch, sk = pick([C("P-ravi-PROD", run_kind="production", type_id="U", type_version=3)], side="ravi", gate=lambda fm: None, run_kind="production", grads=G)
    assert ch is None and "not graduated" in sk[0][1]; ok += 1                                # 18 ungraduated type refused
    ch, sk = pick([C("P-ravi-PROD", run_kind="production", type_id="T", type_version=12)], side="ravi", gate=lambda fm: None, run_kind="production", grads=G)
    assert ch is None and "post-graduation bump" in sk[0][1]; ok += 1                         # 19 post-graduation bump refused
    # 20 regression (03:44 ledger): versions_since_last_star includes the confirmation version
    # itself (SEGMENT [16]); graduated version comes from the confirmation round, so v16 runs
    led = os.path.join(d, "led.json"); _j.dump({"jobs": [
        {"type": "T", "graduated": True, "current_version": 16, "versions_since_last_star": [16],
         "rounds": [{"result": "star", "ravi": "T-ravi-CONF", "noema": "T-noema-CONF"}],
         "runs": [{"instance": "T-ravi-CONF", "version": "16"}, {"instance": "T-noema-CONF", "version": "16"}]},
        {"type": "U", "graduated": False}]}, open(led, "w"))
    g = graduated_types(led)
    ch, sk = pick([C("P-ravi-PROD", run_kind="production", type_id="T", type_version=16)], side="ravi", gate=lambda fm: None, run_kind="production", grads=g)
    assert g == {"T": "16"} and ch[2] == "P-ravi-PROD" and graduated_types(os.path.join(d, "nope.json")) == {}; ok += 1  # 20 confirmation version picked; unreadable ledger = nothing graduated (fail closed)
    P = [{"chats": {"Production": {"roles": ["builder"], "run_kind": "production"}, "Context": {"roles": ["builder"]}}}]
    assert lane_run_kind("Production", None, P) == ("production", None) and lane_run_kind("Context", None, P) == (None, None) \
        and lane_run_kind("Production", "test", P)[0] is None; ok += 1                       # 21 pinned lane forces production, contradicting flag refused
    ch, sk = pick([C("P-ravi-PROD", run_kind="production", type_id="T", type_version=10)], side="ravi", gate=lambda fm: None, grads=G)
    assert ch[2] == "P-ravi-PROD"; ok += 1                                                    # 22 no test pickable -> test lane falls back to graduated production
    ch, sk = pick([C("P-ravi-PROD", run_kind="production", type_id="U", type_version=3),
                   C("Q-ravi-PROD", run_kind="production", type_id="T", type_version=11)], side="ravi", gate=lambda fm: None, grads=G)
    assert ch is None and "not graduated" in sk[0][1] and "post-graduation bump" in sk[1][1]; ok += 1  # 23 fallback still refuses ungraduated and bumped (v11, absent from since-list) production
    ch, sk = pick([C("P-ravi-PROD", type_id="T", type_version=10)], side="ravi", gate=lambda fm: None, grads=G)
    assert ch is None and "mint fault" in sk[0][1]; ok += 1                                   # 24 -PROD id without run_kind refused (Panel queueR181, Context-0356)
    ch, sk = pick([C("Q-ravi", type_id="T", type_version=10, standards_groups=["audio"], video_json=bare),
                   C("P-ravi-PROD", run_kind="production", type_id="T", type_version=10)], side="ravi", grads=G)
    assert ch[2] == "P-ravi-PROD" and "missing" in sk[0][1]; ok += 1                          # 25 test present but unpickable -> fallback still runs
    class R:  # planted claim-gate runners (r-1034 duplicate claim)
        def __init__(s, rc, out=""): s.returncode, s.stdout, s.stderr = rc, out, ""
    live = "lifecycle: CLAIMED\nclaimed_by: Forward-0830\n"
    assert fresh_claim_state("X", "Execute-0834", runner=lambda *a, **k: R(0, live))[0] is not None; ok += 1  # 26 fresh-git CLAIMED by another refuses
    assert fresh_claim_state("X", "Forward-0830", runner=lambda *a, **k: R(0, live)) == (None, None); ok += 1  # 27 own claim on fresh git passes
    _ref, _note = fresh_claim_state("X", "W", runner=lambda *a, **k: R(128))
    assert _ref is None and _note and "no evidence" in _note; ok += 1                     # 28 missing blob = no evidence, named not silent (n-2143)
    _seen = {}
    def _path_runner(cmd, **k): _seen["cmd"] = cmd; return R(0, live)
    fresh_claim_state("X", "W", runner=_path_runner)
    assert "FETCH_HEAD:section-zero/jobs/plans/job_instances/X.md" in _seen["cmd"]; ok += 1  # 31 real tree path prefix (n-2143: bare plans/ was dead live)
    seen = {}
    def fake_jc(cmd, **k): seen["cmd"] = cmd; return R(0, "queued")
    okc, _ = claim_commit("X-U1-ravi-PROD", "Context-0935", "ravi", runner=fake_jc)
    assert okc and "CLAIM-Context-0935" in seen["cmd"] and "plans/job_instances/X-U1-ravi-PROD.md" in seen["cmd"]; ok += 1  # 29 claim commit queues instance file under worker id
    assert claim_commit("X", "W", "ravi", runner=lambda *a, **k: R(3, "claim lost"))[0] is False; ok += 1  # 30 failed claim commit refuses the wake
    assert "re-queue the same CLAIM commit" in EXIT6_ROUTE and "never reactivate" in EXIT6_ROUTE and "HELD" in EXIT6_ROUTE; ok += 1  # 32 exit-6 route wording (n-2143c)
    # MAIN-1250p one production pool, real path
    ch, sk = pick([C("P-U9-noema-PROD", run_kind="production", type_id="T", type_version=10)], side="ravi", gate=lambda fm: None, run_kind="production", grads=G)
    assert ch and ch[2] == "P-U9-noema-PROD"; ok += 1                                         # pool a: ravi lane picks a noema-minted CLAIMABLE production instance
    ch, sk = pick([C("T-U9-noema-R2", type_id="T", type_version=10)], side="ravi", gate=lambda fm: None, grads=G)
    assert ch is None and "side noema != ravi" in sk[0][1]; ok += 1                           # pool b: ravi lane never picks a noema test round
    ch, sk = pick([C("P-U9-noema-PROD", run_kind="production", type_id="T", type_version=10, lifecycle="CLAIMED", claimed_by="Execute-1240")],
                  side="ravi", gate=lambda fm: None, run_kind="production", grads=G)
    assert ch is None and "only CLAIMABLE" in sk[0][1]; ok += 1                               # pool c: an instance CLAIMED by noema is never offered
    ch, sk = pick([C("P-U9-PROD", run_kind="production", type_id="T", type_version=10)], side="ravi", gate=lambda fm: None, run_kind="production", grads=G)
    assert ch is None; ok += 1                                                                # pool d: side-less production passes neither side
    import inspect as _insp
    assert "side=None" in _insp.getsource(main).split("jobs.next_for(")[1].split("\n")[0]; ok += 1  # pool e: main never pre-filters side in next_for (dead-live fault 1250)
    _sv = os.environ.pop("JOBS_VIDEO_JSON", None); _cwd3 = os.getcwd(); os.makedirs(os.path.join(d, "empty"), exist_ok=True); os.chdir(os.path.join(d, "empty"))
    try:
        try: standards_for({"source": [{"path": "plans/context/units/unit-01/STAMPS.md"}]}); raise AssertionError
        except OSError as e: assert "no STANDARDS source pinned" in str(e); ok += 1  # TLDR-1337 unpinned mint named, not bare video.json ENOENT
    finally:
        os.chdir(_cwd3)
        if _sv is not None: os.environ["JOBS_VIDEO_JSON"] = _sv
    # C173 production hold (Hadi 2026-12-16 12:53 + 13:54): planted
    H = {"T": {"reason": "calibration", "release_condition": "both agree", "agreed_by": ["ravi"]}}
    ch, sk = pick([C("P-ravi-PROD", run_kind="production", type_id="T", type_version=10)], side="ravi", gate=lambda fm: None, run_kind="production", grads=G, holds=H)
    assert ch is None and "production hold on T" in sk[0][1]; ok += 1                       # 41 held type: CLAIMABLE production not offered
    ch, sk = pick([C("P-ravi-PROD", run_kind="production", type_id="T", type_version=10)], side="ravi", gate=lambda fm: None, run_kind="production", grads=G, holds={})
    assert ch and ch[2] == "P-ravi-PROD"; ok += 1                                             # 42 same instance offered when no hold (hold is the only cause)
    ch, sk = pick([C("Q-ravi-R5", run_kind="test", type_id="T", type_version=10)], side="ravi", gate=lambda fm: None, grads=G, holds=H)
    assert ch and ch[2] == "Q-ravi-R5"; ok += 1                                               # 43 test round of a held type still offered
    ch, sk = pick([C("T-U4S1-ravi-CAL", run_kind="test", type_id="T", type_version=10)], side="ravi", gate=lambda fm: None, grads=G, holds=H)
    assert ch and ch[2] == "T-U4S1-ravi-CAL"; ok += 1                                         # 44 calibration instance still offered
    ch, sk = pick([C("L-ravi-R8", run_kind="test", type_id="U", type_version=1, priority=1),
                   C("T-U4S1-ravi-CAL", run_kind="test", type_id="T", type_version=10, priority=30, calibration="C173")],
                  side="ravi", gate=lambda fm: None, grads=G, holds=H)
    assert ch and ch[2] == "T-U4S1-ravi-CAL"; ok += 1                                         # 44b CAL-first on a test lane: chain head outranks priority-1 rounds (01:42 diagnostic)
    ch, sk = pick([C("L-ravi-R8", run_kind="test", type_id="U", type_version=1, priority=1),
                   C("M-ravi-R9", run_kind="test", type_id="U", type_version=1, priority=2)],
                  side="ravi", gate=lambda fm: None, grads=G, holds=H)
    assert ch and ch[2] == "L-ravi-R8"; ok += 1                                               # 44c no CAL present: priority order unchanged
    ch, sk = pick([C("P-ravi-PROD", run_kind="production", type_id="T", type_version=10)], side="ravi", gate=lambda fm: None, run_kind="production", grads=G,
                  holds={production_holds.BROKEN: "h unreadable: production refused (fail closed)"})
    assert ch is None and "fail closed" in sk[0][1]; ok += 1                                  # 45 broken hold file: production refused
    _hb = history.history_block
    try:
        history.history_block = lambda fm: "HISTORY x\nREAD these files first (git): a.md, b.md\n"
        r = inj_history({"instance_id": "A", "type_id": "T"}, "Zz")
        assert r[1] == "0 lines, 2 files"; ok += 1  # queueR287 manifest counts READ files, not lines only (r-1122)
    finally: history.history_block = _hb
    # 47-56 mint-on-claim (sprint 14:27/14:34): claim tops each side to >=2 open test instances
    def MF(iid, lc="CLAIMABLE", **k):
        return dict(instance_id=iid, type_id="T", type_version=3, lifecycle=lc, run_kind="test",
                    side=side_of({"instance_id": iid}), **k)
    claimed = MF("T-U1-ravi-R1", "CLAIMED", objective="T ravi side round 1", source=[{"path": "s.md"}],
                 target_files=["plans/job_instances/T-U1-ravi-R1.md", "plans/hq/inbox_ravi/T-U1-ravi-R1-submit.md"],
                 lead_inbox="inbox_ravi", instance_fill=["objective", "source", "target_files", "lead_inbox"])
    def Q(iid): return {"type": "T", "fill": {"instance_id": iid, "side": side_of({"instance_id": iid}),
                                              "run_kind": "test", "objective": "o", "source": [{"path": "s.md"}],
                                              "target_files": [f"plans/job_instances/{iid}.md"]}}
    queue = [Q("T-U2-ravi-R2"), Q("T-U2-noema-R2"), Q("T-U3-ravi-R3"), Q("T-U3-noema-R3")]
    fills = []
    minted, logs, _ = mint_on_claim(claimed, [claimed], mint_fn=lambda t, f: fills.append(f) or f["instance_id"],
                                    grads={}, holds={}, stars=0, queue=list(queue), type_version=3)
    open_ravi = [i for i in minted if "-ravi-" in i]; open_noema = [i for i in minted if "-noema-" in i]
    assert len(open_ravi) >= 2 and len(open_noema) >= 2 and "T-U1-noema-R1" in minted, (minted, logs); ok += 1  # 47 claiming the last open leaves >=2 open per side (pair copy + queue rounds)
    pair_fill = fills[0]
    assert pair_fill["lead_inbox"] == "inbox_noema" and "T-U1-noema-R1" in pair_fill["target_files"][0] \
        and "inbox_noema/T-U1-noema-R1-submit.md" in pair_fill["target_files"][1] \
        and pair_fill["source"] == claimed["source"], pair_fill; ok += 1  # 48 copy-mint swaps id/inbox, pins identical
    def boom(t, f): raise AssertionError("mint called")
    deep = [claimed, MF("T-U1-noema-R1"), MF("T-U2-ravi-R2"), MF("T-U3-ravi-R3", "HELD"),
            MF("T-U2-noema-R2"), MF("T-U3-noema-R3", "HELD")]
    minted, logs, _ = mint_on_claim(claimed, deep, mint_fn=boom, grads={}, holds={}, stars=0,
                                    queue=list(queue), type_version=3)
    assert minted == [] and "nothing minted" in logs[-1]; ok += 1  # 49 depth already >=2 (CLAIMABLE+HELD) mints nothing
    _pf=[]
    _deep2=[claimed, MF("T-U2-noema-R2"), MF("T-U3-noema-R3","HELD"), MF("T-U2-ravi-R2"), MF("T-U3-ravi-R3","HELD")]
    minted, logs, _ = mint_on_claim(claimed, _deep2, mint_fn=lambda t,f:_pf.append(f) or f["instance_id"], grads={}, holds={}, stars=0, queue=[], type_version=3)
    assert minted == ["T-U1-noema-R1"], (minted,logs); ok += 1  # 49b pair copy-mint unconditional on other-side depth (n-2227 R21)
    minted, logs, _ = mint_on_claim(claimed, [claimed], mint_fn=boom, grads={}, stars=0,
                                    holds={"T": {"reason": "calibration"}}, queue=list(queue), type_version=3)
    assert minted == [] and "production hold" in logs[0]; ok += 1  # 50 held-production type mints nothing
    def fail_mint(t, f): raise SystemExit("mint T: fill broken (planted)")
    minted, logs, _ = mint_on_claim(claimed, [claimed, MF("T-U1-noema-R1")], mint_fn=fail_mint, grads={},
                                    holds={}, stars=0, queue=list(queue), type_version=3)
    assert minted == [] and any("claim stands" in l for l in logs) and claimed["lifecycle"] == "CLAIMED"; ok += 1  # 51 mint failure leaves claim intact
    minted, logs, _ = mint_on_claim(claimed, [claimed, MF("T-U1-noema-R1")], mint_fn=boom, grads={},
                                    holds={}, stars=0, queue=[], type_version=3)
    assert minted == [] and any("no mechanical next-input source" in l for l in logs); ok += 1  # 52 no queue entry: mint nothing, log why, never guess
    minted, logs, _ = mint_on_claim(claimed, [claimed], mint_fn=boom, grads={"T": "3"}, holds={},
                                    stars=5, queue=list(queue), type_version=3)
    assert minted == [] and "graduated" in logs[0]; ok += 1  # 53 never mint past graduation
    minted, logs, _ = mint_on_claim(claimed, [claimed, MF("T-U1-noema-R1")], mint_fn=boom, grads={},
                                    holds={}, stars=4, queue=list(queue), type_version=3)
    assert minted == [] and any("reach graduation" in l for l in logs); ok += 1  # 54 stars+inflight cap: no round past the 5th star
    minted, logs, _ = mint_on_claim(claimed, [claimed, MF("T-U1-noema-R1"), MF("T-U9-ravi-R9", "IN_REVIEW"), MF("T-U9-noema-R9", "SEALED")],
                                    mint_fn=boom, grads={}, holds={}, stars=3, queue=list(queue), type_version=3)
    assert minted == [] and any("reach graduation" in l for l in logs), logs; ok += 1  # 54b MAIN-2021p: IN_REVIEW/SEALED round still in flight for the cap (C110)
    after = [claimed] + [MF(i) for i in ("T-U1-noema-R1", "T-U2-ravi-R2", "T-U2-noema-R2", "T-U3-ravi-R3")]
    minted, logs, _ = mint_on_claim(claimed, after, mint_fn=boom, grads={}, holds={}, stars=0,
                                    queue=[Q("T-U3-noema-R3")], type_version=3)
    assert minted == []; ok += 1  # 55 idempotent: top-up at depth mints nothing
    prod = dict(MF("T-U1-ravi-PROD", "CLAIMED"), run_kind="production")
    minted, logs, _ = mint_on_claim(prod, [prod], mint_fn=boom, grads={}, holds={}, stars=0,
                                    queue=list(queue), type_version=3)
    assert minted == [] and "test rounds only" in logs[0]; ok += 1  # 56 production claim never tops up
    # 56a-e A-109 mint-on-empty: empty builder lane drains one usable queued fill, guards hold
    _tl = lambda tid: {"builder"}
    minted, logs, _qc = mint_on_empty("ravi", [], mint_fn=lambda t, f: f["instance_id"], grads={}, holds={},
                                      stars={}, queue=[Q("T-U2-noema-R2"), Q("T-U2-ravi-R2"), Q("T-U3-ravi-R3")],
                                      lane_names={"builder"}, type_lanes_fn=_tl)
    assert minted == ["T-U2-ravi-R2"] and _qc, (minted, logs); ok += 1  # 56a empty+queued fill mints own side, one per wake
    minted, logs, _ = mint_on_empty("ravi", [], mint_fn=boom, grads={"T": "3"}, holds={}, stars={"T": 5},
                                    queue=[Q("T-U2-ravi-R2")], lane_names={"builder"}, type_lanes_fn=_tl)
    assert minted == [] and any("graduated" in l for l in logs); ok += 1  # 56b graduated fill does not mint
    minted, logs, _ = mint_on_empty("ravi", [], mint_fn=boom, grads={}, holds={"T": {"reason": "calibration"}},
                                    stars={}, queue=[Q("T-U2-ravi-R2")], lane_names={"builder"}, type_lanes_fn=_tl)
    assert minted == [] and any("production hold" in l for l in logs); ok += 1  # 56c held fill does not mint
    minted, logs, _qc = mint_on_empty("ravi", [MF("T-U2-ravi-R2")], mint_fn=boom, grads={}, holds={}, stars={},
                                      queue=[Q("T-U2-ravi-R2")], lane_names={"builder"}, type_lanes_fn=_tl)
    assert minted == [] and _qc and any("already minted" in l for l in logs); ok += 1  # 56d already-minted fill does not mint, entry dropped
    minted, logs, _ = mint_on_empty("ravi", [MF("T-U9-ravi-R3", "IN_REVIEW"), MF("T-U9-ravi-R4", "IN_REVIEW"),
                                             MF("T-U9-ravi-R5", "IN_REVIEW")],
                                    mint_fn=boom, grads={}, holds={}, stars={"T": 2},
                                    queue=[Q("T-U2-ravi-R6")], lane_names={"builder"}, type_lanes_fn=_tl)
    assert minted == [] and any("graduation cap" in l for l in logs), logs; ok += 1  # 56e cap-bound (stars 2 + 3 in flight): no new round
    # 56f-g A-126 mint_queue gate at consume (n-2367): refused fill never mints, entry left
    _gate = lambda e: ["source absent at head: plans/x.pdf (planted)"] if "R2" in e["fill"]["instance_id"] else []
    minted, logs, _qc = mint_on_empty("ravi", [], mint_fn=lambda t, f: f["instance_id"], grads={}, holds={},
                                      stars={}, queue=[Q("T-U2-ravi-R2"), Q("T-U3-ravi-R3")],
                                      lane_names={"builder"}, type_lanes_fn=_tl, gate_fn=_gate)
    assert minted == ["T-U3-ravi-R3"] and any("gate REFUSED" in l and "absent at head" in l for l in logs), (minted, logs); ok += 1  # 56f mint-on-empty: gate-refused fill skipped named, next usable mints
    minted, logs, _ = mint_on_claim(claimed, [claimed, MF("T-U1-noema-R1")],
                                    mint_fn=lambda t, f: f["instance_id"], grads={}, holds={}, stars=0,
                                    queue=[Q("T-U2-ravi-R2"), Q("T-U2-noema-R2")], type_version=3,
                                    gate_fn=lambda e: ["stale pin for plans/registry.json (planted)"])
    assert minted == [] and sum("gate REFUSED" in l for l in logs) == 2, (minted, logs); ok += 1  # 56g mint-on-claim: every gate-refused fill left, nothing minted
    # 56h-j production reservoir consumer (n-2392 gap): pool production fill mints
    # only graduated+unheld; held/ungraduated production fills never mint
    def QP(iid): return {"type": "T", "fill": {"instance_id": iid, "side": "pool",
                                               "run_kind": "production", "objective": "o",
                                               "source": [{"path": "s.md"}],
                                               "target_files": [f"plans/job_instances/{iid}.md"]}}
    minted, logs, _qc = mint_on_empty("ravi", [], mint_fn=lambda t, f: f["instance_id"], grads={"T": "3"},
                                      holds={}, stars={"T": 5}, queue=[QP("T-U7-pool-PROD")],
                                      lane_names={"builder"}, type_lanes_fn=_tl)
    assert minted == ["T-U7-pool-PROD"] and _qc, (minted, logs); ok += 1  # 56h graduated pool production reservoir fill mints on empty
    minted, logs, _ = mint_on_empty("ravi", [], mint_fn=boom, grads={"T": "3"},
                                    holds={"T": {"reason": "calibration"}}, stars={"T": 5},
                                    queue=[QP("T-U7-pool-PROD")], lane_names={"builder"}, type_lanes_fn=_tl)
    assert minted == [] and any("production hold" in l for l in logs); ok += 1  # 56i held production reservoir fill never mints
    minted, logs, _ = mint_on_empty("ravi", [], mint_fn=boom, grads={}, holds={}, stars={},
                                    queue=[QP("T-U7-pool-PROD")], lane_names={"builder"}, type_lanes_fn=_tl)
    assert minted == [] and any("not graduated" in l for l in logs); ok += 1  # 56j ungraduated production reservoir fill never mints
    def _failR2(t, f):
        if "R2" in f["instance_id"]: raise RuntimeError("input_sha repeats R1 (planted)")
        return f["instance_id"]
    _q = [Q("T-U2-ravi-R2"), Q("T-U3-ravi-R3")]
    minted, logs, _qc = mint_on_empty("ravi", [], mint_fn=_failR2, grads={}, holds={}, stars={},
                                      queue=_q, lane_names={"builder"}, type_lanes_fn=_tl)
    assert minted == ["T-U3-ravi-R3"] and any("T-U2-ravi-R2 failed" in l for l in logs), (minted, logs); ok += 1  # 56k ASKSW2 A-178: failing test fill skipped, next mints
    _qp = [QP("T-U7-pool-PROD"), QP("T-U8-pool-PROD")]
    _failU7 = lambda t, f: (_ for _ in ()).throw(RuntimeError("planted")) if "U7" in f["instance_id"] else f["instance_id"]
    minted, logs, _qc = mint_on_empty("ravi", [], mint_fn=_failU7, grads={"T": "3"}, holds={}, stars={"T": 5},
                                      queue=_qp, lane_names={"builder"}, type_lanes_fn=_tl)
    assert minted == ["T-U8-pool-PROD"], (minted, logs); ok += 1  # 56l ASKSW2 A-178: failing production fill skipped, next mints
    _cap = []
    def _jc(cmd, **k):
        _cap.append(cmd)
        class _R: returncode = 0; stdout = "QUEUED"; stderr = ""
        return _R()
    mint_commit(["T-U2-ravi-R2", "T-U2-noema-R2"], "TestB-0000", "ravi", queue_changed=True, runner=_jc)
    _fi = _cap[0].index("--files"); _au = _cap[0].index("--author")
    assert _cap[0][_fi + 1:_au] == ["plans/job_instances/T-U2-ravi-R2.md", "plans/job_instances/T-U2-noema-R2.md",
                                     "plans/job_types/_plan_jobs/mint_queue.json"] and not any("," in x for x in _cap[0][_fi + 1:_au]), _cap; ok += 1  # 56m ASKSW2 A-241: one argv per --files path
    import mint_queue_gate as _mqg
    global _GATE_TREE, GATE_RETRY_S
    _saved = (_mqg.Tree, _mqg.validate_entry, _GATE_TREE, GATE_RETRY_S)
    _built = []
    class _FT:
        def __init__(self, repo, head, prefix=None):
            _built.append(1); self.error = "landed head 'FETCH_HEAD' unreadable (planted race)" if len(_built) == 1 else None
    try:
        _mqg.Tree = _FT; _mqg.validate_entry = lambda e, tr: [tr.error] if tr.error else []
        _GATE_TREE = None; GATE_RETRY_S = 0
        _ge = queue_gate_errs(Q("T-U2-ravi-R2"))
        assert _ge == [] and len(_built) == 2, (_ge, _built); ok += 1  # 56n ASKSW2 A-224: transient head error retried once, entry not refused
    finally:
        _mqg.Tree, _mqg.validate_entry, _GATE_TREE, GATE_RETRY_S = _saved
    import tempfile as _tf
    _lp = os.path.join(_tf.mkdtemp(), "ledger.jsonl")
    record_claim("T-U1-ravi-R1", "Context-1441", path=_lp, now=1000.0)
    assert "Context-1441" in (claim_ledger_refusal("T-U1-ravi-R1", "TestB-1443", path=_lp, now=1100.0) or ""); ok += 1  # 57 collision refused
    assert claim_ledger_refusal("T-U1-ravi-R1", "Context-1441", path=_lp, now=1100.0) is None; ok += 1  # 58 same worker allowed
    assert claim_ledger_refusal("T-U1-ravi-R1", "TestB-1443", path=_lp, now=1000.0 + CLAIM_WINDOW_S + 1) is None; ok += 1  # 59 stale claim expires
    assert claim_ledger_refusal("T-OTHER", "TestB-1443", path=_lp, now=1100.0) is None; ok += 1  # 60 other instance unaffected
    _ord, _ = pick_all([C("A-ravi-R14"), C("B-ravi-R20"), C("P-ravi-PROD", run_kind="production", type_id="T", type_version=10)], side="ravi", gate=lambda fm: None, grads=G)
    assert [c[2] for c in _ord] == ["A-ravi-R14", "B-ravi-R20", "P-ravi-PROD"]; ok += 1  # 61 ordered: tests in priority order, production fallback last
    _cg = [{"pass": 1, "by": "Execute-0150", "verdict": "clean", "note": "checked"},
           {"pass": 2, "by": "Forward-0151", "verdict": "clean", "note": "checked", "side": "noema"}]
    _ord61, _sk61 = pick_all([C("G-ravi-R1", run_kind="test", writer="Ravi", critique=[]),
                          C("H-ravi-R1", run_kind="test", writer="Ravi", critique=_cg)],
                         side="ravi", gate=lambda fm: None, grads=G, holds={})
    assert [c[2] for c in _ord61] == ["H-ravi-R1"] and "critique gate" in _sk61[0][1], (_ord61, _sk61); ok += 1  # 61a critique-gated CLAIMABLE skipped, next runs (Context 1425/TestB 1428)
    _ord61b, _ = pick_all([C("G-ravi-PROD", run_kind="production", type_id="T", type_version=10, critique=[])],
                       side="ravi", gate=lambda fm: None, grads=G, holds={})
    assert [c[2] for c in _ord61b] == ["G-ravi-PROD"]; ok += 1  # 61b CLAIMABLE production grandfathered: pickable without critique (flip gated by right_first_time)
    _ch, _ref = first_unrefused(_ord, lambda c: "ledger" if c[2] == "A-ravi-R14" else None)
    assert _ch[2] == "B-ravi-R20" and _ref == [("A-ravi-R14", "ledger")]; ok += 1  # 62 top refusal falls through, never picked-none
    _ch, _ref = first_unrefused(_ord, lambda c: "no")
    assert _ch is None and len(_ref) == 3; ok += 1  # 63 all refused = none, every refusal named
    def _cl62(c):   # ENGFIX2-1528 plant: jobs.claim raising the GATE4 SystemExit on the top candidate
        if c[2] == "A-ravi-R14": raise SystemExit("A-ravi-R14: critique gate not met (GATE4 self-pass refused)")
        return {"instance_id": c[2], "lifecycle": "CLAIMED"}
    _ch, _cfm, _ref = claim_first(_ord, lambda c: None, _cl62)
    assert _ch[2] == "B-ravi-R20" and _cfm["lifecycle"] == "CLAIMED" and _ref[0][0] == "A-ravi-R14" \
        and "critique gate" in _ref[0][1]; ok += 1  # 63a claim SystemExit on top skips to next, never rc=1 (A-414/A-415)
    _ch, _cfm, _ref = claim_first(_ord, lambda c: None, lambda c: (_ for _ in ()).throw(SystemExit("no")))
    assert _ch is None and _cfm is None and len(_ref) == 3; ok += 1  # 63b every claim refused = none, each named
    assert pickable_state({"lifecycle": "CLAIMABLE", "objective": "x. HELD after critique: U9 paused"}) and \
        pickable_state({"lifecycle": "CLAIMABLE", "critique": [{"note": "HELD next on pause, not claimable"}]}) and \
        pickable_state({"lifecycle": "CLAIMABLE", "objective": "ordinary round"}) is None; ok += 1  # A-1555 prose hold refused, clean offered
    assert pickable_state({"lifecycle": "CLAIMABLE", "run_kind": "test", "critique": []}) and \
        pickable_state({"lifecycle": "CLAIMABLE"}) is None; ok += 1  # 63c claim-time refusal reuses pickable_state
    record_release("T-U1-ravi-R1", "sprint", path=_lp, now=1200.0)
    assert claim_ledger_refusal("T-U1-ravi-R1", "TestB-1443", path=_lp, now=1300.0) is None; ok += 1  # 64 release unblocks reactivated instance
    record_claim("T-REACT", "Forward-2003", path=_lp, now=1000.0)
    assert claim_ledger_refusal("T-REACT", "Execute-2100", path=_lp, now=1600.0) is not None; ok += 1  # 64a dead claim refuses without reactivation evidence
    assert claim_ledger_refusal("T-REACT", "Execute-2100", path=_lp, now=1600.0, reactivated_at=1500.0) is None; ok += 1  # 64b BLOCKED->CLAIMABLE reactivation supersedes older ledger row (watchdog2053)
    record_claim("T-REACT", "Forward-2105", path=_lp, now=1550.0)
    assert claim_ledger_refusal("T-REACT", "Execute-2100", path=_lp, now=1600.0, reactivated_at=1500.0) is not None; ok += 1  # 64c claim after reactivation still refuses
    # 64w-z pickstall-2320: window is the instance kill rule (Reviews-2248 held U9T-noema-R9 60 m on a 10 m job)
    _lp3 = os.path.join(_tf.mkdtemp(), "ledger.jsonl"); record_claim("ADOPT-noema-R9", "Reviews-2248", path=_lp3, now=5000.0)
    assert claim_window_s({"kill_at_minutes": 10}) == 600 and claim_window_s({}) == CLAIM_WINDOW_S \
        and claim_window_s({"kill_at_minutes": "x"}) == CLAIM_WINDOW_S and claim_window_s({"kill_at_minutes": 999}) == CLAIM_WINDOW_S; ok += 1  # 64w window from kill_at, fallback + ceiling
    assert "Reviews-2248" in (claim_ledger_refusal("ADOPT-noema-R9", "Forward-2254", path=_lp3, now=5000.0 + 300, window_s=600) or ""); ok += 1  # 64x live claim inside kill window still refuses
    assert claim_ledger_refusal("ADOPT-noema-R9", "Forward-2302", path=_lp3, now=5000.0 + 601, window_s=600) is None; ok += 1  # 64y dead past kill_at: freed (was refused to 3600 s)
    assert claim_ledger_refusal("ADOPT-noema-R9", "Forward-2302", path=_lp3, now=5000.0 + 601) is not None; ok += 1  # 64z default call keeps old 3600 s behaviour (callers opt in)
    assert reactivated_at({"history": ["2026-12-17T01:30:54+00:00 BLOCKED->CLAIMABLE attempt 1: x"]}) == 1797471054.0; ok += 1  # 64d history transition parses
    assert reactivated_at({"history": ["2026-12-17T01:00:00+00:00 CLAIMABLE->BLOCKED x"]}) is None; ok += 1  # 64e non-CLAIMABLE transition ignored
    redo = MF("PDF-FRESH-CHECK-U8-ravi-R1-R", "CLAIMED", objective="redo ravi side",
              source=[{"path": "s.md"}], lead_inbox="inbox_ravi",
              target_files=["plans/job_instances/PDF-FRESH-CHECK-U8-ravi-R1-R.md"],
              instance_fill=["objective", "source", "target_files", "lead_inbox"])
    _fills = []
    minted, logs, _ = mint_on_claim(redo, [redo], mint_fn=lambda t, f: _fills.append(f) or f["instance_id"],
                                    grads={}, holds={}, stars=0, queue=[], type_version=3)
    assert minted == ["PDF-FRESH-CHECK-U8-noema-R1-R"] \
        and _fills[0]["target_files"] == ["plans/job_instances/PDF-FRESH-CHECK-U8-noema-R1-R.md"] \
        and _fills[0]["lead_inbox"] == "inbox_noema", (minted, logs); ok += 1  # 65 redo id (-R1-R) copy-mints its Noema counterpart, suffix preserved
    assert round_of("PDF-FRESH-CHECK-U10-ravi-R2-V11") == ("ravi", 2) \
        and ROUND_RE.sub(r"-noema-R\2\3", "PDF-FRESH-CHECK-U10-ravi-R2-V11") == "PDF-FRESH-CHECK-U10-noema-R2-V11" \
        and round_of("PDF-LEGIBILITY-U14-noema-R3C") == ("noema", 3); ok += 1  # 66 similar suffixes (-V11, variant letter) still parse + swap
    assert all(round_of(i) is None for i in ("T-ravi-R1-", "T-ravi-R1-r", "T-ravi-R1-1",
                                             "T-ravi-R1-R-", "T-ravi-R1XYZ", "T-ravi-R-1")); ok += 1  # 67 junk suffixes never match (no guessed round)
    _adopt = MF("ASSET-ADOPT-U5T-ravi-R4", "CLAIMED",
                objective="ASSET-ADOPT round R4 (ravi): adopt into plans/context/assets/registry-test-ravi.json",
                source=[{"path": "plans/context/assets/registry-test-ravi.json", "sha": "0" * 40}],
                target_files=["plans/context/assets/registry-test-ravi.json",
                              "plans/job_instances/ASSET-ADOPT-U5T-ravi-R4.md",
                              "plans/hq/inbox_ravi/ASSET-ADOPT-U5T-ravi-R4-submit.md"],
                registry_file="plans/context/assets/registry-test-ravi.json", lead_inbox="inbox_ravi",
                instance_fill=["objective", "source", "target_files", "registry_file", "lead_inbox"])
    _af = _swap_fill(_adopt, "ASSET-ADOPT-U5T-noema-R4", "noema")
    assert _af["registry_file"] == "plans/context/assets/registry-test-noema.json" \
        and "registry-test-noema.json" in _af["objective"] and "(noema)" in _af["objective"] \
        and _af["target_files"][0] == "plans/context/assets/registry-test-noema.json" \
        and _af["source"][0]["path"] == "plans/context/assets/registry-test-noema.json" \
        and _af["source"][0]["sha"] != "0" * 40, _af; ok += 1  # 67b A-6 copy-mint rewrites per-side registry + repins its blob sha
    # 68-74 D32/C164 inj_style: space by unit, opt-in types only, pin mismatch STOPs, unknown unit STOPs
    _sr = os.path.join(d, "style_root"); os.makedirs(os.path.join(_sr, "plan", "style_library"))
    open(os.path.join(_sr, "plan", "style_library", "STYLE_PAIRS.md"), "w").write("SHARED x DIFFERENT y BAD z\n")
    for _rel, _pg, _lb in STYLE_EXAMPLES["workshop"] + STYLE_EXAMPLES["computer_space"] + STYLE_BAD:
        os.makedirs(os.path.dirname(os.path.join(_sr, _rel)), exist_ok=True)
        open(os.path.join(_sr, _rel), "wb").write(b"%PDF planted " + _rel.encode())
    _sf = lambda u, **k: dict(type_id="PDF-PANEL-IMAGE", scope={"unit": f"unit-{u:02d}"}, **k)
    r = inj_style(_sf(3), "Zz", _sr); assert r[1].startswith("workshop@") and "unit-01-APPROVED" in r[2] and "not targets" in r[2]; ok += 1  # 68 U3 workshop set
    r = inj_style(_sf(9), "Zz", _sr); assert r[1].startswith("computer_space@") and "unit-05-APPROVED" in r[2] and "do not copy the other space" in r[2]; ok += 1  # 69 U9 computer set + contrast warning
    assert inj_style(_sf(14), "Zz", _sr)[1].startswith("workshop@"); ok += 1  # 70 U14 workshop again (exit)
    assert inj_style({"type_id": "PDF-SEGMENT", "scope": {"unit": "unit-09"}}, "Zz", _sr) is None \
        and inj_style(_sf(9, style_examples=False), "Zz", _sr) is None; ok += 1  # 71 undeclared type / opt-out gets nothing
    _sha = style_for(_sf(9), _sr)[2]
    r = inj_style(_sf(9, style_sha="0" * 64), "Zz", _sr); assert "PIN-MISMATCH" in r[1] and "STOP" in r[2]; ok += 1  # 72 moved library refuses, never silent
    assert inj_style(_sf(9, style_sha=_sha), "Zz", _sr)[1].endswith(_sha[:12]); ok += 1  # 73 pinned sha injects
    try: style_for(_sf(15), _sr); raise AssertionError
    except AssertionError: raise
    except ValueError: ok += 1  # 74 unit outside 1-14 STOPs before claim, no guessed space
    r = inj_style({"type_id": "PDF-SEGMENT", "scope": {"unit": "unit-09"}, "style_examples": True}, "Zz", _sr)
    assert r[1].startswith("computer_space@") and "unit-05-APPROVED" in r[2]; ok += 1  # 74h C164 fm declaration alone (type not in STYLE_TYPES) injects — the type-file style_examples: true path
    # 74i C164: every STYLE_TYPES type file declares style_examples: true (the fm mint copies into
    # instances) — SEG-DRAFT/PANEL-IMAGE lacked it until DEV-2344b; a missing declaration fails here
    import glob as _glob
    _proot = os.path.abspath(os.path.join(HERE, "..", ".."))
    for _tid in sorted(STYLE_TYPES):
        _hits = [h for h in _glob.glob(os.path.join(_proot, "job_types", "*", _tid + ".md"))
                 if not os.path.basename(os.path.dirname(h)).startswith("_")]
        assert len(_hits) == 1 and jobs.read(_hits[0])[0].get("style_examples") is True, (_tid, _hits)
    ok += 1
    # 74j C164: style_sha pinned at claim end-to-end — picker computes style_for, jobs.claim writes
    # the pin into the instance fm, inj_style then injects against that pin (never PIN-MISMATCH);
    # style=False (no examples) clears a stale pin instead of leaving it
    _inst0 = jobs.INST; jobs.INST = os.path.join(d, "inst74j"); os.makedirs(jobs.INST)
    try:
        _fm74 = dict(instance_id="C164-PIN-TEST", type_id="PDF-SEG-DRAFT", style_examples=True,
                     scope={"unit": "unit-09"}, lifecycle="CLAIMABLE", kill_at_minutes=20)
        jobs.write(jobs.inst_path("C164-PIN-TEST"), dict(_fm74, style_sha="0" * 64), "BODY\n")
        _st = style_for(_fm74, _sr); assert _st and _st[0] == "computer_space"
        _claimed = jobs.claim("C164-PIN-TEST", "selftest", skill=None, style=_st[2])
        assert _claimed["style_sha"] == _st[2] and jobs.read(jobs.inst_path("C164-PIN-TEST"))[0]["style_sha"] == _st[2]
        assert inj_style(_claimed, "Zz", _sr)[1].endswith(_st[2][:12]); ok += 1
        jobs.write(jobs.inst_path("C164-PIN-TEST2"), dict(_fm74, instance_id="C164-PIN-TEST2", style_sha="0" * 64), "BODY\n")
        assert "style_sha" not in jobs.claim("C164-PIN-TEST2", "selftest", skill=None, style=False); ok += 1
    finally:
        jobs.INST = _inst0
    # 75 failed claim-commit records in the ledger (watchdog1628): the
    # next wake's refusal names the failed claimer and first_unrefused
    # falls through instead of re-handing the unclaimable instance
    _lp2 = os.path.join(_tf.mkdtemp(), "ledger.jsonl")
    record_claim("ASSET-PLAN-U3-noema-R13", "Execute-1628", path=_lp2, now=2000.0)
    assert "Execute-1628" in (claim_ledger_refusal("ASSET-PLAN-U3-noema-R13", "Execute-1633", path=_lp2, now=2100.0) or ""); ok += 1
    # 74b-g D32/C164 floor lint plants: untagged refused, floor/decision pass, copy-look refused
    def _lint_refuses(txt, **kw):
        try: floor_lint(txt, "plant", **kw); return False
        except ValueError as e: return "FLOOR LINT" in str(e)
    assert _lint_refuses("- always use a dark void background\n"); ok += 1  # 74b untagged line refused
    assert floor_lint("- floor: never typed captions under panels; bad: U12 assemble p2, ~30/100\n", "plant"); ok += 1  # 74c floor: with bad example passes
    assert floor_lint("- decision: 13 arrows from one origin (Hadi 2026-12-14 19:20)\n", "plant"); ok += 1  # 74d decision: sourced passes
    assert _lint_refuses("- decision: copy this look exactly (Hadi 2026-12-14)\n") \
        and _lint_refuses("copy the approved style in every panel\n", descriptive=True); ok += 1  # 74e copy-look refused even tagged/descriptive
    assert _lint_refuses("- floor: never typed captions\n") and _lint_refuses("- decision: 13 arrows\n"); ok += 1  # 74f floor without bad example / decision without source refused
    assert floor_lint("# head\n\n- floor: never copy the look of one approved page; bad: planted defect\n", "plant"); ok += 1  # 74g negated copy is a floor, headings/blank are structure
    # 75 failed claim-commit records in the ledger (watchdog1628): the
    # next wake's refusal names the failed claimer and first_unrefused
    # falls through instead of re-handing the unclaimable instance
    _lp2 = os.path.join(_tf.mkdtemp(), "ledger.jsonl")
    record_claim("ASSET-PLAN-U3-noema-R13", "Execute-1628", path=_lp2, now=2000.0)
    assert "Execute-1628" in (claim_ledger_refusal("ASSET-PLAN-U3-noema-R13", "Execute-1633", path=_lp2, now=2100.0) or ""); ok += 1
    # 76-78 watchdog1643: stale jobcommit detected pre-claim, fresh passes, env pinned
    _jd = _tf.mkdtemp(); _jp = os.path.join(_jd, "jobcommit.py")
    open(_jp, "w").write("L = os.path.expanduser('~/workspace/section-zero/polish/plans/')\n")
    assert "stale" in (jobcommit_stale(_jp) or ""); ok += 1
    open(_jp, "w").write("def plans_root(env=None, here=None): pass\nL = plans_root()\n")
    assert jobcommit_stale(_jp) is None; ok += 1
    assert _jc_env()["SZ_PLANS_ROOT"].endswith("plans"); ok += 1
    # 87 queueR309: BAD example absence STOPs again (R306 degradation expired
    # when unit-06-storyboard-v4.pdf landed, r-1248); approved absence STOPs
    _bad0 = os.path.join(_sr, STYLE_BAD[1][0]); os.unlink(_bad0)
    try:
        inj_style(_sf(13), "Zz", _sr); raise AssertionError
    except FileNotFoundError: ok += 1
    open(_bad0, "wb").write(b"%PDF planted " + STYLE_BAD[1][0].encode())
    _ap0 = os.path.join(_sr, STYLE_EXAMPLES["computer_space"][0][0]); os.unlink(_ap0)
    try:
        style_for(_sf(9), _sr); raise AssertionError
    except FileNotFoundError: ok += 1
    # MAIN-1905r planted: Production lane falls back to graduation when production is caught up
    _H = {"T": {"reason": "calibration"}}
    ch, sk = pick([C("A-ravi-R4", run_kind="test", type_id="U", type_version=1),
                   C("B-ravi-R1", run_kind="test", type_id="T", type_version=10)], side="ravi", gate=lambda fm: None,
                  run_kind="production", grads=G, holds=_H)
    assert ch and ch[2] == "B-ravi-R1" and sk == [], (ch, sk); ok += 1   # 89 empty production -> picks test, held-type calibration first
    ch, sk = pick([C("B-ravi-R1", run_kind="test", type_id="T", type_version=10),
                   C("P-ravi-PROD", run_kind="production", type_id="T", type_version=10)], side="ravi", gate=lambda fm: None,
                  run_kind="production", grads=G, holds={})
    assert ch[2] == "P-ravi-PROD" and "test run" in sk[0][1]; ok += 1     # 90 production present -> production picked, test skipped
    ch, sk = pick([C("B-noema-R1", run_kind="test", type_id="T", type_version=10),
                   C("D-ravi-R2", run_kind="test", type_id="T", type_version=10, lifecycle="CLAIMED", claimed_by="Context-1")],
                  side="ravi", gate=lambda fm: None, run_kind="production", grads=G, holds={})
    assert ch is None and len(sk) == 2; ok += 1                           # 91 fallback never cross-side, never steals a claimed one
    ch, sk = pick([C("B-ravi-R1", run_kind="test", type_id="T", type_version=10)], side="ravi",
                  gate=lambda fm: "standards gate: refused", run_kind="production", grads=G, holds={})
    assert ch is None and sk; ok += 1                                     # 92 fallback still obeys the standards gate
    # A-29 planted: builder lane with no own-side build work falls back to own-side review
    _sr = {"by": "Execute-agent", "verdict": "yes", "evidence": "checks green"}
    _sub = lambda iid, **k: C(iid, lifecycle="SUBMITTED", claimed_by="Context-1838", side_review=_sr, **k)
    ch, sk = pick([_sub("P-ravi-R1"), C("Q-ravi-R2", run_kind="test", type_id="T", type_version=10)],
                  side="ravi", gate=lambda fm: None, grads=G, holds={})
    assert ch[2] == "Q-ravi-R2"; ok += 1                                  # 93 build work outranks review fallback
    ch, sk = pick([C("P-noema-R1", run_kind="test", type_id="T", type_version=10), _sub("P-noema-R2")],
                  side="ravi", gate=lambda fm: None, grads=G, holds={})
    assert ch[2] == "P-noema-R2" and len(sk) == 1; ok += 1                # 94 only other-side build work -> other side's SUBMITTED cross-review picked
    ch, sk = pick([_sub("P-ravi-R1"), _sub("P-R9")], side="ravi", gate=lambda fm: None, grads=G, holds={})
    assert ch is None and len(sk) == 2 and "own-side SUBMITTED" in sk[0][1]; ok += 1  # 95 unnamed lane: independence unprovable, own-side SUBMITTED refused; unknown side never passes; A-89 label = actual lifecycle
    # RAVI-ONLY plants (Hadi 2026-12-19 16:42, A-1482/A-1487): Context=A cross-reviews TestB=B's ravi copy; maker lane refused
    _reg = C("PDF-SEG-DRAFT-U7S5-ravi-REG48", lifecycle="IN_REVIEW", claimed_by="TestB-1655",
             side_review={"by": "TestB-agent", "verdict": "yes", "evidence": "checks 5/5"})
    ch, sk = pick([_reg], side="ravi", gate=lambda fm: None, grads=G, holds={}, lane="Context")
    assert ch and ch[2].endswith("ravi-REG48"); ok += 1                   # other Ravi lane offered the cross-review, no deadline wait
    ch, sk = pick([_reg], side="ravi", gate=lambda fm: None, grads=G, holds={}, lane="TestB")
    assert ch is None and "own-side IN_REVIEW" in sk[0][1]; ok += 1       # maker lane never reviews its own copy
    assert review_instead([_reg[4]], "Context", "ravi") == ["PDF-SEG-DRAFT-U7S5-ravi-REG48"]; ok += 1  # review-instead lists it for Context
    assert review_instead([_reg[4]], "TestB", "ravi") == []; ok += 1      # never for the maker lane
    assert "RAVI-ONLY CROSS-review" in review_banner(_reg[4], _reg[2], "ravi", "Context")[0] \
        and "--by ravi-context-agent" in review_banner(_reg[4], _reg[2], "ravi", "Context")[1]; ok += 1  # banner stamps the single-lead identity jobs gate accepts
    _nocopy = C("PDF-SEG-DRAFT-U7S5-noema-REG48", run_kind="test", type_id="T", type_version=10)
    ch, sk = pick([_nocopy], side="ravi", gate=lambda fm: None, grads=G, holds={}, lane="Context",
                  second_copy_ids={"PDF-SEG-DRAFT-U7S5-noema-REG48"})
    assert ch and ch[2].endswith("noema-REG48"); ok += 1                  # second copy passes the side filter when other_side_cands cleared it
    ch, sk = pick([_nocopy], side="ravi", gate=lambda fm: None, grads=G, holds={}, lane="Context")
    assert ch is None and "side noema != ravi" in sk[0][1]; ok += 1       # uncleared noema copy still side-filtered (partner-maker guard lives in other_side_cands)
    ch, sk = pick([C("P-ravi-R1", lifecycle="CLAIMED", claimed_by="Context-1"),
                   _sub("P-noema-R2", review={"by": "Context-agent", "verdict": "yes"})],
                  side="ravi", gate=lambda fm: None, grads=G, holds={})
    assert ch is None and len(sk) == 2; ok += 1                           # 96 never steals claimed work, never re-offers stamped review
    ch, sk = pick([_sub("P-noema-R1")], side="ravi",
                  gate=lambda fm: "standards gate: refused", grads=G, holds={})
    assert ch is None and sk; ok += 1                                     # 97 review fallback still obeys the standards gate
    ch, sk = pick([_sub("P-noema-R1")], side="ravi", gate=lambda fm: None,
                   run_kind="production", grads=G, holds={})
    assert ch is None and sk[0][1].startswith("SUBMITTED review work"); ok += 1  # 98 production lane does not take review fallback; A-89 label = actual lifecycle
    ch, sk = pick([_sub("P-noema-PROD", run_kind="production")], side="ravi", gate=lambda fm: None, grads=G, holds={})
    assert ch is None and sk[0][1].startswith("SUBMITTED production"); ok += 1  # 99 SUBMITTED production is not a cross-review round; A-89 label = actual lifecycle
    ch, sk = pick([_sub("P-noema-R3")], side="noema", gate=lambda fm: None, grads=G, holds={})
    assert ch is None and "own-side" in sk[0][1]; ok += 1                 # 100 mirror: noema lane never stamps its own side
    ch, sk = pick([_sub("P-ravi-R3")], side="noema", gate=lambda fm: None, grads=G, holds={})
    assert ch[2] == "P-ravi-R3"; ok += 1                                  # 101 mirror: noema lane cross-reviews a ravi SUBMITTED
    _r = [_sub("R-noema-R1"), _sub("R-noema-R2")]
    assert review_choice(_r, "Context")[2] == "R-noema-R1" and review_choice(_r, "TestB")[2] == "R-noema-R2"; ok += 1  # 102 two lanes start on different reviews
    assert review_choice(_r[:1], "TestB")[2] == "R-noema-R1"; ok += 1     # 103 a single review is still taken by any lane
    _b = [C("B-ravi-R1", run_kind="test")] + _r
    assert review_choice(_b, "TestB")[2] == "B-ravi-R1"; ok += 1          # 104 build work is never rotated away
    _ir = lambda iid, **k: C(iid, lifecycle="IN_REVIEW", claimed_by="Context-1838", side_review=_sr, **k)
    ch, sk = pick([_sub("S-noema-R1"), _ir("S-noema-R2")], side="ravi", gate=lambda fm: None, grads=G, holds={})
    assert ch[2] == "S-noema-R2"; ok += 1                                 # 108 MAIN-1950r: side-reviewed (IN_REVIEW) other-side run offered first
    ch, sk = pick([_ir("S-ravi-R2")], side="ravi", gate=lambda fm: None, grads=G, holds={})
    assert ch is None and "own-side IN_REVIEW" in sk[0][1] and "SUBMITTED" not in sk[0][1]; ok += 1  # 109 unnamed lane refused own-side IN_REVIEW; A-89/F1 label must not say SUBMITTED (Context 1319 REG44/45)
    # A-89/F1 plants: every other SKIPPED label in the review branch prints the actual lifecycle too
    ch, sk = pick([_ir("S-noema-R8")], side="ravi", gate=lambda fm: None, run_kind="production", grads=G, holds={})
    assert ch is None and sk[0][1].startswith("IN_REVIEW review work"); ok += 1  # A-89 IN_REVIEW on a production lane labels IN_REVIEW, not SUBMITTED
    ch, sk = pick([_ir("S-noema-PROD", run_kind="production")], side="ravi", gate=lambda fm: None, grads=G, holds={})
    assert ch is None and sk[0][1].startswith("IN_REVIEW production"); ok += 1   # A-89 IN_REVIEW production labels IN_REVIEW
    ch, sk = pick([_ir("S-noema-R9", review={"by": "Context-agent", "verdict": "yes"})], side="ravi", gate=lambda fm: None, grads=G, holds={})
    assert ch is None and sk[0][1].startswith("IN_REVIEW but already review-stamped"); ok += 1  # A-89 stamped IN_REVIEW labels IN_REVIEW
    ch, sk = pick([_sub("S-noema-R10", review={"by": "Context-agent", "verdict": "yes"})], side="ravi", gate=lambda fm: None, grads=G, holds={})
    assert ch is None and sk[0][1].startswith("SUBMITTED but already review-stamped"); ok += 1  # A-89 stamped SUBMITTED still labels SUBMITTED
    assert review_choice([_ir("S-noema-R2"), _ir("S-noema-R3")], "TestB")[2] == "S-noema-R3"; ok += 1  # 110 IN_REVIEW reviews rotate like SUBMITTED
    # A-732 plants (tldr0753): no own-side side_review yes -> never offered for cross/fallback review
    ch, sk = pick([C("S-noema-R5", lifecycle="SUBMITTED", claimed_by="Execute-1838")],
                  side="ravi", gate=lambda fm: None, grads=G, holds={}, lane="Context")
    assert ch is None and "A-732" in sk[0][1]; ok += 1                     # SUBMITTED unstamped: stamp would refuse, not offered (0747 loop)
    ch, sk = pick([C("S-noema-R6", lifecycle="IN_REVIEW", claimed_by="Execute-1838",
                     side_review={"by": "Execute-agent", "verdict": "yes"})],
                  side="ravi", gate=lambda fm: None, grads=G, holds={}, lane="Context")
    assert ch is None and "A-732" in sk[0][1]; ok += 1                     # side_review without evidence still refuses in jobs gate: not offered
    ch, sk = pick([C("S-noema-R7", lifecycle="SUBMITTED", claimed_by="Execute-1838", side_review=_sr)],
                  side="ravi", gate=lambda fm: None, grads=G, holds={}, lane="Context")
    assert ch[2] == "S-noema-R7"; ok += 1                                  # stamped SUBMITTED offered: closing stamp can land
    ch, sk = pick([C("J-ravi-R8", lifecycle="IN_REVIEW", side="ravi", run_kind="test",
                     claimed_by="TestB-0200", reassigned_to="fallback-lane")],
                  side="ravi", gate=lambda fm: None, grads=G, holds={}, lane="Context")
    assert ch is None and "A-732" in sk[0][1]; ok += 1                     # own-side fallback also waits for own-side stamp
    assert review_instead([{"instance_id": "A-U7T-noema-R9", "lifecycle": "SUBMITTED", "claimed_by": "Execute-1"}],
                          "Context", "ravi") == []; ok += 1               # review-instead list excludes unstamped
    assert reassigned_review_cands([("", {"instance_id": "X-ravi-R1", "lifecycle": "SUBMITTED",
                                          "reassigned_to": "fallback-lane"}, "")], set()) == []; ok += 1  # reassigned feed excludes unstamped
    assert kill_side("ravi") == "ravi" and kill_side("noema") == "noema"; ok += 1  # 106 kill-scan wired to the lane's own side (n-2307)
    assert kill_side(None) is None and kill_side("pool") is None; ok += 1          # 107 unknown/pool side scans side-less: sided instances undecided, never cross-killed
    # TLDR-2210a plants (n-2348 stamp mint-block + resp-debt escalation; A-89/C188 review-instead)
    _now = "2026-12-16T22:10:00+00:00"
    _old = {"instance_id": "T-U1-ravi-R1", "type_id": "T", "lifecycle": "SUBMITTED",
            "done_at": "2026-12-16T21:00:00+00:00", "seal_output": "x.json"}
    _blk = stamp_deadline_blocks([_old], now=_now)
    assert _blk == {"T": [("T-U1-ravi-R1", 70)]}, _blk; ok += 1        # 111 >30m SUBMITTED green blocks its type
    assert stamp_deadline_blocks([dict(_old, done_at="2026-12-16T21:50:00+00:00")], now=_now) == {}; ok += 1  # 112 fresh submit no block
    assert stamp_deadline_blocks([dict(_old, checks="2/3")], now=_now) == {}; ok += 1   # 113 checks not green no block
    assert STAMP_DEADLINE_MIN == 30; ok += 1  # A-103 plant: sourced deadline (Hadi 22:08, p90 28m), change needs a new source
    assert stamp_deadline_blocks([dict(_old, done_at="2026-12-16T21:41:00+00:00")], now=_now) == {}; ok += 1  # 29m inside deadline
    assert stamp_deadline_blocks([dict(_old, done_at="2026-12-16T21:39:00+00:00")], now=_now) == {"T": [("T-U1-ravi-R1", 31)]}; ok += 1  # 31m past deadline
    assert "MAIN ACTION reassign-review T-U1-ravi-R1" in main_stamp_actions(_blk)[0]; ok += 1  # 114 action = reassign review, mint not blocked (Hadi 22:08)
    _claimed = {"instance_id": "T-U2-ravi-R2", "type_id": "T", "type_version": 1, "run_kind": "test"}
    _m, _logs, _ = mint_on_claim(_claimed, [_claimed, _old], mint_fn=lambda t, f: (_ for _ in ()).throw(AssertionError("mint attempted")),
                                 grads={}, holds={}, stars=0, queue=[], type_version=1)
    assert any("review-deadline" in l and "mint proceeds" in l for l in _logs) and any("MAIN ACTION reassign-review" in l for l in _logs), _logs; ok += 1  # 115 overdue review logged, mint not blocked (Hadi 22:08)
    _re = {"instance_id": "J-ravi-R1", "type_id": "PDF-LEGIBILITY", "lifecycle": "IN_REVIEW", "side": "ravi",
           "run_kind": "test", "claimed_by": "Context-2000", "reassigned_from": "noema-cross-review",
           "reassigned_to": "fallback-lane", "side_review": _sr}
    _c = (0, 5, "J-ravi-R1", "x", _re, "")
    assert pick([_c], side="ravi", gate=lambda fm: None, grads={}, holds={}, lane="Reviews")[0] is _c; ok += 1  # 115b expired judgment offered to independent fallback lane
    _b = review_banner({"type_id": "PDF-PANEL-IMAGE", "type_version": 9, "claimed_by": "TestB-1",
                        "reassigned_to": "fallback-lane", "reassign_reason": "deadline"}, "X-ravi-R1", "ravi", "Context")
    assert "DEADLINE-REASSIGNED" in _b[0] and "--by Context-agent" in _b[1] and "wait for the other side" in _b[0]; ok += 1  # 115c reassigned banner names fallback stamp
    _b2 = review_banner({"type_id": "PDF-PANEL-IMAGE", "type_version": 9, "claimed_by": "TestB-1", "side": "noema"}, "X-noema-R1", "ravi", "Context")
    assert "CROSS-review" in _b2[0] and "--by ravi-context-agent" in _b2[1]; ok += 1  # 115d cross banner by-vocabulary lowercase (A-91)
    assert pick([_c], side="ravi", gate=lambda fm: None, grads={}, holds={}, lane="Context")[0] is None; ok += 1  # 115c maker lane never offered its own run
    # A-239 plants (manifesto 03:00): overdue IN_REVIEW outranks new builds in pick_all
    _now239 = "2026-12-17T08:00:00+00:00"
    _build239 = C("Q-ravi-R2", run_kind="test", type_id="T", type_version=10)
    _od = lambda iid, done, claimed_by="Execute-0200", **k: C(iid, lifecycle="IN_REVIEW", claimed_by=claimed_by,
                                   side_review={"by": "Forward-agent", "verdict": "yes", "evidence": "ok"}, done_at=done, **k)
    ch, sk = pick([_build239, _od("S-noema-R9", "2026-12-17T06:00:00+00:00")],
                  side="ravi", gate=lambda fm: None, grads=G, holds={}, lane="Context", now=_now239)
    assert ch[2] == "S-noema-R9"; ok += 1  # A-239 build work + overdue IN_REVIEW (120m) -> review first
    ch, sk = pick([_build239, _od("S-noema-R9", "2026-12-17T06:00:00+00:00", claimed_by="Context-0200")],
                  side="ravi", gate=lambda fm: None, grads=G, holds={}, lane="Context", now=_now239)
    assert ch[2] == "Q-ravi-R2" and any("maker lane" in w for _, w in sk); ok += 1  # A-239 maker lane never offered its own run (build stands)
    ch, sk = pick([_build239, _od("S-noema-R9", "2026-12-17T07:45:00+00:00")],
                  side="ravi", gate=lambda fm: None, grads=G, holds={}, lane="Context", now=_now239)
    assert ch[2] == "Q-ravi-R2"; ok += 1  # A-239 not-yet-due IN_REVIEW (15m) does not outrank builds
    _ord239, _ = pick_all([_build239, _od("S-noema-R8", "2026-12-17T07:00:00+00:00"),
                           _od("S-noema-R9", "2026-12-17T06:00:00+00:00")],
                          side="ravi", gate=lambda fm: None, grads=G, holds={}, lane="Context", now=_now239)
    assert [c[2] for c in _ord239] == ["S-noema-R9", "S-noema-R8", "Q-ravi-R2"], _ord239; ok += 1  # A-239 oldest overdue first, builds after
    assert review_choice(_ord239, "TestB")[2] == "S-noema-R8"; ok += 1  # A-239 rotation stays inside the leading review block, never onto a build
    ch, sk = pick([_build239, C("J-ravi-R7", lifecycle="IN_REVIEW", side="ravi", run_kind="test",
                                claimed_by="TestB-0200", reassigned_to="fallback-lane", side_review=_sr,
                                done_at="2026-12-17T06:30:00+00:00")],
                  side="ravi", gate=lambda fm: None, grads=G, holds={}, lane="Context", now=_now239)
    assert ch[2] == "J-ravi-R7"; ok += 1  # A-239 own-side deadline-reassigned overdue also outranks builds (LEGIBILITY-U6-R10 shape)
    ch, sk = pick([_build239, C("S-noema-R6", lifecycle="SUBMITTED", claimed_by="Execute-0200",
                                done_at="2026-12-17T06:00:00+00:00")],
                  side="ravi", gate=lambda fm: None, grads=G, holds={}, lane="Context", now=_now239)
    assert ch[2] == "Q-ravi-R2"; ok += 1  # A-239 overdue SUBMITTED (not side-reviewed) stays fallback behind builds
    _fms = [{"instance_id": "A-U7T-ravi-R8", "lifecycle": "SUBMITTED", "claimed_by": "TestB-1"},
            {"instance_id": "P-u4p2-P2-ravi-R1", "lifecycle": "IN_REVIEW", "claimed_by": "Context-1"},
            {"instance_id": "A-U7T-noema-R8", "lifecycle": "SUBMITTED", "claimed_by": "Execute-1", "side_review": _sr},
            {"instance_id": "A-U8-noema-PROD", "lifecycle": "SUBMITTED", "run_kind": "production", "claimed_by": "Execute-1"}]
    assert review_instead(_fms, "Context", "ravi") == ["A-U7T-noema-R8"]; ok += 1        # 116 A-89 own-side never listed, other-side test only
    # A-1564/A-1566 plants (REG62/REG63 21:26-21:37): one eligibility rule
    _sr62 = {"by": "Context-agent", "verdict": "yes", "evidence": "sampled 5, 0/5 wrong"}
    _deps62 = {"PDF-SEGMENT-U12-ravi-PROD": {"claimed_by": "TestB-0431"},
               "PDF-SEG-CONTEXT-U12S3-ravi-REG62": {"claimed_by": "Production-2042"},
               "PDF-SEG-CONTEXT-U12S3-noema-REG62": {"claimed_by": "Context-2036"}}
    _noema62 = C("PDF-SEG-CONTEXT-U12S3-noema-REG62", lifecycle="IN_REVIEW", run_kind="test",
                 claimed_by="Context-2036", side_review=_sr62, reassigned_to="check-review",
                 depends_on_instances=["PDF-SEGMENT-U12-ravi-PROD"])
    ch, sk = pick([_noema62], side="ravi", gate=lambda fm: None, grads=G, holds={}, lane="TestB",
                  review_reader=_deps62.get)
    assert ch is None and "produced this run's inputs" in sk[0][1]; ok += 1  # A-1564 input-producer refused even check-review-reassigned
    ch, sk = pick([_noema62], side="ravi", gate=lambda fm: None, grads=G, holds={}, lane="Production",
                  review_reader=_deps62.get)
    assert ch is None and "ran the partner copy" in sk[0][1]; ok += 1  # Production ran the ravi partner: its 21:37 stamp was partner-maker too
    ch, sk = pick([_noema62], side="ravi", gate=lambda fm: None, grads=G, holds={}, lane="Reviews",
                  review_reader=_deps62.get)
    assert ch and ch[2].endswith("noema-REG62"); ok += 1  # eligible lane still offered check-review-reassigned copy (deterministic route unbroken)
    _ravi62 = C("PDF-SEG-CONTEXT-U12S3-ravi-REG62", lifecycle="IN_REVIEW", run_kind="test",
                claimed_by="Production-2042", side_review=dict(_sr62, by="Production-agent"),
                reassigned_to="check-review", depends_on_instances=[])
    ch, sk = pick([_ravi62], side="ravi", gate=lambda fm: None, grads=G, holds={}, lane="Context",
                  review_reader=_deps62.get)
    assert ch is None and "ran the partner copy" in sk[0][1]; ok += 1  # A-1566 partner-copy maker refused (no paired_makers on this copy)
    ch, sk = pick([_ravi62], side="ravi", gate=lambda fm: None, grads=G, holds={}, lane="TestB",
                  review_reader=_deps62.get)
    assert ch and ch[2].endswith("ravi-REG62"); ok += 1  # lane that ran neither copy still offered it
    _claimed62 = C("PDF-SEG-CONTEXT-U12S3-noema-REG62", lifecycle="IN_REVIEW", run_kind="test",
                   claimed_by="Context-2036", side_review=_sr62, depends_on_instances=[],
                   review_claim={"by": "Production-agent", "at": "2026-12-19T21:31:00+00:00",
                                 "expires": "2999-01-01T00:00:00+00:00"})
    ch, sk = pick([_claimed62], side="ravi", gate=lambda fm: None, grads=G, holds={}, lane="TestB",
                  review_reader=_deps62.get)
    assert ch is None and "review already claimed by Production-agent" in sk[0][1]; ok += 1  # live review_claim withdraws second offer (no double-assign)
    assert review_instead([_claimed62[4]], "TestB", "ravi", reader=_deps62.get) == []; ok += 1  # review-instead never lists a live-claimed review
    assert review_instead([_noema62[4], {"instance_id": "PDF-SEGMENT-U12-ravi-PROD", "claimed_by": "TestB-0431"}],
                          "TestB", "ravi") == []; ok += 1  # review-instead excludes the input-producer lane
    _exp62 = C("PDF-SEG-CONTEXT-U12S3-noema-REG62", lifecycle="IN_REVIEW", run_kind="test",
               claimed_by="Context-2036", side_review=_sr62, depends_on_instances=[],
               review_claim={"by": "Production-agent", "at": "2020-01-01T00:00:00+00:00",
                             "expires": "2020-01-01T00:30:00+00:00"})
    ch, sk = pick([_exp62], side="ravi", gate=lambda fm: None, grads=G, holds={}, lane="TestB",
                  review_reader=_deps62.get)
    assert ch and ch[2].endswith("noema-REG62"); ok += 1  # expired review claim frees the review (takeover, never a silent lock)
    assert "review-claim PDF-SEG-CONTEXT-U12S3-noema-REG62 --by TestB-agent" in \
        review_banner(_noema62[4], _noema62[2], "ravi", "TestB")[1]; ok += 1  # banner takes the atomic claim before reviewing

    _names = ["20261216-2100.md", "20261216-2110.md", "20261216-2120.md", "20261216-2120-resp.md"]
    _esc = resp_debt_escalation("Context", _names)
    assert _esc and "debt=2" in _esc and "NOT blocked" in _esc; ok += 1                  # 117 debt=2 escalates
    ch, sk = pick([C("B-ravi-R1", run_kind="test", type_id="T", type_version=10)], side="ravi",
                  gate=lambda fm: None, grads=G, holds={})
    assert ch and ch[2] == "B-ravi-R1"; ok += 1                                          # 118 builder still picks with debt=2 after escalation stamp
    # MAIN-1945p release commit plants: released ids are committed as instance files; none = no call
    _rc = []
    def _fake_rel(cmd, **k): _rc.append(cmd); return R(0, "QUEUED")
    assert release_commit([], "Context", "ravi", runner=_fake_rel) == (True, "nothing released") and not _rc; ok += 1
    assert release_commit(["FR-U13-pool-PROD"], "Context", "ravi", runner=_fake_rel)[0] and _rc[0][2].startswith("RELEASE-Context-") \
        and "plans/job_instances/FR-U13-pool-PROD.md" in _rc[0] and _rc[0][-2:] == ["--author", "ravi"]; ok += 1
    assert release_commit(["X"], "Context", "ravi", runner=lambda *a, **k: R(3, "lost"))[0] is False; ok += 1
    # A-96/C188 atomic picker edits: compile-gated promote, dest never truncated
    _pd = os.path.join(d, "picker.py"); open(_pd, "w").write("X = 1\n")
    _pc = os.path.join(d, "cand.py"); open(_pc, "w").write("X = 2\n")
    _okp, _det = atomic_promote(_pc, _pd)
    assert _okp and open(_pd).read() == "X = 2\n", _det; ok += 1                       # A-96 good candidate promotes whole
    open(_pc, "w").write("def f():\nreturn 1\n")  # planted IndentationError, the Production 2205 shape
    _okp, _det = atomic_promote(_pc, _pd)
    assert not _okp and "untouched" in _det and open(_pd).read() == "X = 2\n", _det; ok += 1  # A-96 broken candidate refused, dest byte-identical
    _okp, _det = atomic_promote(_pd, _pd)
    assert not _okp and open(_pd).read() == "X = 2\n" and not [f for f in os.listdir(d) if f.startswith(".lane_wake.promote-")], _det; ok += 1  # A-96 in-place refused, no temp left
    # CRITIQUE JOB plants (Hadi 2026-12-17 01:30/01:31)
    def _cr(iid, lc="PENDING", rk="test", writer="Ravi", crit=None, prio=50):
        return ("p/" + iid, {"instance_id": iid, "lifecycle": lc, "run_kind": rk, "writer": writer,
                             "critique": crit or [], "priority": prio}, "")
    _p1 = [{"pass": 1, "by": "Execute-0150", "verdict": "clean", "note": "checked"}]
    _p12 = _p1 + [{"pass": 2, "by": "Forward-0151", "verdict": "clean", "note": "checked"}]
    _cins = [_cr("K0-ravi-R1", prio=30), _cr("K1-ravi-R1", crit=_p1, prio=10), _cr("K2-noema-R1", writer="Noema", crit=_p1, prio=5),
             _cr("KD-ravi-R1", crit=_p12), _cr("KP-ravi-PROD", rk="production"), _cr("KPC-ravi-PROD", lc="CLAIMABLE", rk="production"),
             _cr("KPH-ravi-PROD", lc="HELD", rk="production"), _cr("KX-ravi-R1", lc="DONE"),
             _cr("KH-ravi-R1", lc="HELD", prio=1), _cr("KF-ravi-R1", crit=_p12[:1] + [{"pass": 2, "by": "Forward-0151", "verdict": "flagged", "note": "flag"}])]
    _cq = [c[1] for c in critique_cands(_cins, "Context", "ravi")]
    assert "K1-ravi-R1" in _cq and "KF-ravi-R1" in _cq, _cq; ok += 1                  # SINGLE-LEAD: distinct-stream Ravi lane offered pass 2+/3, side label never refuses
    assert "K2-noema-R1" in _cq and "K0-ravi-R1" in _cq and "KH-ravi-R1" in _cq; ok += 1  # pass 1 any side; pass 2 on other side's mint
    assert "KD-ravi-R1" not in _cq and "KX-ravi-R1" not in _cq; ok += 1  # done critique / closed never offered
    assert "KP-ravi-PROD" in _cq and "KPH-ravi-PROD" in _cq and "KPC-ravi-PROD" not in _cq; ok += 1  # production PENDING/HELD offered critique; CLAIMABLE grandfathered, never offered
    assert _cq.index("K0-ravi-R1") < _cq.index("KH-ravi-R1"); ok += 1                  # inputs-ready PENDING before HELD
    _cqn = [c[1] for c in critique_cands(_cins, "Forward", "noema")]
    assert "K1-ravi-R1" in _cqn and "KF-ravi-R1" not in _cqn and "K2-noema-R1" in _cqn; ok += 1  # distinct stream gets pass 2 either side label; earlier critic lane refused
    assert dict((c[1], c[0]) for c in critique_cands(_cins, "TestB", "noema"))["KF-ravi-R1"] == 3; ok += 1  # flagged pass 2 -> pass 3 owed
    assert "jobs.py critique K1-ravi-R1 --pass 2 --by Forward --side noema" in critique_job_text(2, "K1-ravi-R1", "Forward", "noema"); ok += 1
    _src_lw = open(os.path.abspath(__file__)).read()
    assert _src_lw.index("empty_pick_choice(" + "jobs.all_inst()") < _src_lw.index("# IDLE FALLBACK (Hadi 00:13): " + "own role"); ok += 1  # A-509: D64/critique choice ranked ahead of idle FALLBACK in main
    # r-1571 critique-preempts plants: other side at 0 claimable -> pass 2 preempts; fed -> never
    _starved = _cins + [_cr("M-noema-R1", lc="CLAIMABLE", writer="Noema", crit=_p12)]
    assert critique_preempts(_starved, "Reviews", "noema")[1] == "K2-noema-R1"; ok += 1  # ravi 0 claimable, highest-priority pass 2 owed preempts (single-lead: either mint side)
    _fed = _starved + [_cr("N-ravi-R1", lc="CLAIMABLE", crit=_p12)]
    assert critique_preempts(_fed, "Reviews", "noema") is None; ok += 1              # other side fed: build order stands
    assert critique_preempts([_cr("K0-ravi-R1")], "Reviews", "noema") is None; ok += 1  # pass 1 never preempts
    assert "critique_preempts(jobs.all_inst()" in _src_lw; ok += 1                    # wired into the pick path, not dead code
    # A-1523 approve-pace plants: fed side + deep/aged pass-2 debt still preempts
    _fed2 = [_cr("M-noema-R1", lc="CLAIMABLE", writer="Noema", crit=_p12),
             _cr("N-ravi-R1", lc="CLAIMABLE", crit=_p12)]
    _deep = _fed2 + [_cr(f"DP{i}-ravi-R1", crit=_p1, prio=20 + i) for i in range(4)]
    assert critique_preempts(_deep, "Reviews", "noema") is not None; ok += 1          # >=4 PENDING pass-2 owed preempts even when fed
    assert critique_preempts(_deep[:5], "Reviews", "noema") is None; ok += 1          # 3 PENDING owed, fed, fresh: build stands
    import datetime as _dtp
    _nowp = _dtp.datetime(2026, 12, 19, 19, 0, tzinfo=_dtp.timezone.utc)
    _aged = _fed2 + [_cr("AG-ravi-R1", crit=[dict(_p1[0], at="2026-12-19T18:40:00+00:00")], prio=3)]
    assert critique_preempts(_aged, "Reviews", "noema", now=_nowp)[1] == "AG-ravi-R1"; ok += 1  # debt aged 20m preempts, oldest first
    _fresh = _fed2 + [_cr("FR-ravi-R1", crit=[dict(_p1[0], at="2026-12-19T18:58:00+00:00")], prio=3)]
    assert critique_preempts(_fresh, "Reviews", "noema", now=_nowp) is None; ok += 1  # fresh single debt, fed: build order stands
    assert _src_lw.index("CRITIQUE BEFORE MINT") < _src_lw.index("_minted, _mlogs, _qchanged = mint_on_empty("); ok += 1  # A-1523: critique debt drains before mint-on-empty adds more
    # IDLE FALLBACK plants (Hadi 2026-12-17 00:13): a lane never idles beside its side's claimable work
    def _fi(iid, lane, side="ravi", lc="CLAIMABLE", prio=50, deps=None, claimed=""):
        return ("p/" + iid, {"instance_id": iid, "lifecycle": lc, "default_lane": lane, "side": side,
                             "priority": prio, "depends_on": deps or [], "claimed_by": claimed}, "")
    _ins = [_fi("A-ravi-R1", "builder", prio=20), _fi("B-ravi-R1", "reviewer", prio=10),
            _fi("C-noema-R1", "builder", side="noema", prio=1), _fi("D-ravi-R1", "lead", prio=1),
            _fi("E-ravi-R1", "builder", lc="PENDING", prio=1), _fi("U-ravi-R1", "builder", lc="DONE", claimed="Learning-0001"),
            _fi("F-ravi-R1", "reviewer", prio=5, deps=["U-ravi-R1"])]
    _fb, _fr = idle_fallback_cands(_ins, "Learning", {"Learning", "condenser"}, "ravi")
    _ids = [c[2] for c in _fb]
    assert _ids == ["B-ravi-R1", "A-ravi-R1"], _ids; ok += 1                       # 149 condenser lane takes side's builder/reviewer work, priority order
    assert "C-noema-R1" not in _ids and "D-ravi-R1" not in _ids and "E-ravi-R1" not in _ids; ok += 1  # 150 never other side, never lead, never non-CLAIMABLE
    assert "F-ravi-R1" not in _ids and _fr["B-ravi-R1"] == "reviewer"; ok += 1     # 151 never judges output this lane made; role recorded for FALLBACK manifest
    _fb2, _ = idle_fallback_cands(_ins, "Context", {"Context", "builder"}, "ravi")
    assert [c[2] for c in _fb2] == ["F-ravi-R1", "B-ravi-R1"]; ok += 1             # 152 own-role instances excluded (normal path owns them)
    _o, _ = pick_all(_fb, "ravi", gate=lambda fm: None, grads={}, holds={}, lane="Learning")
    assert _o and _o[0][2] == "B-ravi-R1"; ok += 1                                 # 153 fallback still passes pick_all (gates bind)
    # ENGFIX-1507a plants: cross-role test rounds must not be buried by production,
    # chain_makers lanes never get the check, --top judges like claim
    _prod = C("P-ravi-PROD", run_kind="production", type_id="T", type_version=10, lifecycle="CLAIMABLE")
    _fbc = C("FC-ravi-R13", run_kind="test", lifecycle="CLAIMABLE")
    _merged, _taken = role_fallback_tests([_prod], [_fbc], lane="Context")
    assert [c[2] for c in _merged] == ["FC-ravi-R13", "P-ravi-PROD"] and _taken; ok += 1  # 194 production never buries a gate-passing cross-role test round (FRESH-CHECK beside Context)
    _own = C("OWN-ravi-R1", run_kind="test", lifecycle="CLAIMABLE")
    _merged, _taken = role_fallback_tests([_own, _prod], [_fbc], lane="Context")
    assert [c[2] for c in _merged] == ["OWN-ravi-R1", "P-ravi-PROD"] and not _taken; ok += 1  # 195 own-role test round stands, fallback not consulted
    _fbr, _ = pick_all([C("FC-ravi-R13", run_kind="test", lifecycle="CLAIMABLE")], "ravi",
                       gate=lambda fm: None, grads={}, holds={}, lane="Context")
    _merged, _ = role_fallback_tests([], _fbr, lane="Context")
    assert [c[2] for c in _merged] == ["FC-ravi-R13"]; ok += 1                     # 196 empty ordered still falls back (old behaviour kept)
    _cm = _fi("FC-ravi-R18", "reviewer"); _cm[1]["chain_makers"] = ["Context-0158", "Execute-0346"]
    _fb3, _ = idle_fallback_cands([_cm], "Context", {"Context", "builder"}, "ravi")
    assert _fb3 == []; ok += 1                                                     # 197 chain_makers lane never handed the check of its own chain
    _cm2 = _fi("FC-ravi-R13", "reviewer"); _cm2[1]["chain_makers"] = ["TestB-1042", "Forward-1048"]
    _fb4, _ = idle_fallback_cands([_cm2], "Context", {"Context", "builder"}, "ravi")
    assert [c[2] for c in _fb4] == ["FC-ravi-R13"]; ok += 1                        # 198 non-maker lane still offered it
    # C208 picker legacy guard plants: reviewer-role CLAIMABLE naming
    # chain_makers in do_not_pick_when with the mark empty/absent is
    # never offered (fallback or pick_all, reason names the mark);
    # with makers it is offered to a non-maker; anchor calibration
    # (maker_run approved-anchor, declared fill) stays offered.
    _leg = _fi("FC-ravi-R20", "reviewer")
    _leg[1].update(do_not_pick_when="the worker is in chain_makers", chain_makers=[])
    _fb5, _ = idle_fallback_cands([_leg], "Context", {"Context", "builder"}, "ravi")
    assert _fb5 == [] and "chain_makers" in pickable_state(_leg[1]); ok += 1        # C208 legacy empty never offered, mark named
    _leg2 = _fi("FC-ravi-R21", "reviewer"); _leg2[1]["do_not_pick_when"] = "the worker is in chain_makers"
    _o_leg, _s_leg = pick_all([C("FC-ravi-R21", run_kind="test", lifecycle="CLAIMABLE", default_lane="reviewer",
                                  do_not_pick_when="the worker is in chain_makers")],
                              "ravi", gate=lambda fm: None, grads={}, holds={}, lane="Reviews")
    assert not _o_leg and "chain_makers" in _s_leg[0][1]; ok += 1                  # C208 legacy absent skipped in pick_all, mark named
    _leg3 = _fi("FC-ravi-R22", "reviewer")
    _leg3[1].update(do_not_pick_when="the worker is in chain_makers", chain_makers=["TestB-1042"])
    _fb6, _ = idle_fallback_cands([_leg3], "Context", {"Context", "builder"}, "ravi")
    assert [c[2] for c in _fb6] == ["FC-ravi-R22"]; ok += 1                         # C208 makers named: offered to non-maker
    _anch = _fi("LEG-ravi-CAL1", "reviewer")
    _anch[1].update(instance_fill=["objective", "maker_run", "chain_makers"],
                    maker_run="approved-anchor", chain_makers=[])
    assert pickable_state(_anch[1]) is None; ok += 1                               # C208 anchor calibration stays pickable
    # C208 maker half in pick_all (normal + D64 paths funnel here):
    # populated mark offered to a non-maker lane, refused to the maker
    # lane; declared-fill-only shape (LEGIBILITY) stays lane-offerable.
    _pop = lambda: C("FC-ravi-R23", run_kind="test", lifecycle="CLAIMABLE", default_lane="reviewer",
                     do_not_pick_when="the worker is in chain_makers", chain_makers=["Context-0158"])
    _o_nm, _ = pick_all([_pop()], "ravi", gate=lambda fm: None, grads={}, holds={}, lane="Reviews")
    assert [c[2] for c in _o_nm] == ["FC-ravi-R23"]; ok += 1                       # C208 populated: offered to non-maker in pick_all
    _o_mk, _s_mk = pick_all([_pop()], "ravi", gate=lambda fm: None, grads={}, holds={}, lane="Context")
    assert not _o_mk and "chain_makers" in _s_mk[0][1]; ok += 1                    # C208 populated: maker lane refused in pick_all
    _o_leg2, _ = pick_all([C("LEG-ravi-R24", run_kind="test", lifecycle="CLAIMABLE", default_lane="reviewer",
                             instance_fill=["objective", "maker_run", "chain_makers"],
                             maker_run="TestB-0001", chain_makers=["Context-0158"])],
                          "ravi", gate=lambda fm: None, grads={}, holds={}, lane="Context")
    assert [c[2] for c in _o_leg2] == ["LEG-ravi-R24"]; ok += 1                    # C208 scope: declared-fill-only stays run-level (R53), no lane bar
    _tl = top_listing([C("SP-ravi-R1", run_kind="test", lifecycle="CLAIMABLE", writer="Ravi", critique=[]),
                       C("CL-ravi-R1", run_kind="test", lifecycle="CLAIMABLE", claimed_by="Context-1500"),
                       C("OK-ravi-R1", run_kind="test", lifecycle="CLAIMABLE")], [], 3)
    assert _tl[0][1] and "critique gate" in _tl[0][1] and _tl[1][1] and "claimed" in _tl[1][1] \
        and _tl[2] == ("OK-ravi-R1", None), _tl; ok += 1                          # 199 --top: self-passed + claimed never CANDIDATE (same pickable_state as claim)
    _o2, _s2 = pick_all([C("CL-ravi-R1", run_kind="test", lifecycle="CLAIMABLE", claimed_by="Context-1500"),
                         C("OK-ravi-R1", run_kind="test", lifecycle="CLAIMABLE")],
                        "ravi", gate=lambda fm: None, grads={}, holds={}, lane="Context")
    assert [c[2] for c in _o2] == ["OK-ravi-R1"] and "claimed" in _s2[0][1]; ok += 1  # 200 pick_all skips claimed CLAIMABLE, next runs
    _src_lw2 = open(os.path.join(HERE, "lane_wake.py")).read()
    assert _src_lw2.index("role_fallback_tests(ordered") < _src_lw2.index("chosen = review_choice"); ok += 1  # 201 wired into the pick path, not dead code
    _o3, _ = pick_all(_fb, "ravi", gate=lambda fm: "standards missing", grads={}, holds={}, lane="Learning")
    assert not _o3; ok += 1                                                        # 154 a gated fallback is refused, never forced
    # CLAIM DEADLINE + pickable-only plants (Hadi 2026-12-17 00:13/00:40)
    import datetime as _dtc
    _now = _dtc.datetime(2026, 12, 17, 5, 40, tzinfo=_dtc.timezone.utc)
    def _ci(iid, side, mins, lane="builder", lc="CLAIMABLE", rk="test", held="", deps=None, claimed="", maker=""):
        t = (_now - _dtc.timedelta(minutes=mins)).isoformat()
        return ("p/" + iid, {"instance_id": iid, "lifecycle": lc, "default_lane": lane, "side": side, "run_kind": rk,
                             "priority": 20, "held_on": held, "depends_on_instances": deps or [], "claimed_by": claimed,
                             "maker_run": maker,
                             "history": [f"{t} PLANNED->PENDING minted", f"{t} PENDING->CLAIMABLE inputs ready"]}, "")
    _ci_set = [_ci("S-noema-R1", "noema", 45), _ci("Y-noema-R1", "noema", 10), _ci("L-noema-R1", "noema", 60, lane="lead"),
               _ci("H-noema-R1", "noema", 60, held="A-138"), _ci("P-noema-PROD", "noema", 60, rk="production"),
               _ci("O-ravi-R1", "ravi", 60), _ci("Q-ravi-R1", "ravi", 60, lc="DONE", claimed="Context-0001"),
               _ci("D-noema-R1", "noema", 60, deps=["Q-ravi-R1"]), _ci("K-noema-R1", "noema", 60, lc="BLOCKED")]
    _oc, _oa = other_side_cands(_ci_set, "Context", "ravi", now=_now)
    _oi = [c[2] for c in _oc]
    assert "S-noema-R1" in _oi and _oa["S-noema-R1"] == 45; ok += 1               # +1 >=30m unclaimed other-side test round offered
    assert "Y-noema-R1" in _oi and _oa["Y-noema-R1"] == 10; ok += 1                # +2 RAVI-ONLY: fresh noema copy offered at once, age recorded (was <30m refused pre-16:42)
    _partner = [_ci("Z-noema-REG48", "noema", 5), _ci("Z-ravi-REG48", "ravi", 5, lc="IN_REVIEW", claimed="Context-1655")]
    assert other_side_cands(_partner, "Context", "ravi", now=_now)[0] == []; ok += 1  # maker lane never offered the second copy
    assert [c[2] for c in other_side_cands(_partner, "TestB", "ravi", now=_now)[0]] == ["Z-noema-REG48"]; ok += 1  # other Ravi lane is
    assert not ({"L-noema-R1", "H-noema-R1", "P-noema-PROD", "K-noema-R1"} & set(_oi)); ok += 1  # +3 never lead, held, production, BLOCKED
    assert "O-ravi-R1" not in _oi and "D-noema-R1" not in _oi; ok += 1            # +4 never own side (normal path), never judges own output
    _mk = [_ci("M-noema-R1", "noema", 60, deps=["Q-ravi-R1"], maker="TestB-0001"),
           _ci("N-noema-R1", "noema", 60, maker="Context-0002"),
           _ci("Q-ravi-R1", "ravi", 60, lc="DONE", claimed="Context-0001")]
    _mi = [c[2] for c in other_side_cands(_mk, "Context", "ravi", now=_now)[0]]
    assert _mi == ["M-noema-R1"]; ok += 1  # PICKUP-0529: chain-input lane offered when maker is another lane (R53 deadlock); maker lane refused
    _o4, _ = pick_all(_oc, None, gate=lambda fm: "type@v13 is not the graduated version v12", grads={}, holds={}, lane="Context")
    assert not _o4; ok += 1                                                        # +5 version/standards-refused never taken
    _rv = ("", 10, "S-noema-R1", "p", {"instance_id": "S-noema-R1", "lifecycle": "SUBMITTED", "side": "noema", "run_kind": "test",
           "run_by_other_side": "ravi-Context after 45m claim deadline", "paired_makers": ["Context", "TestB"],
           "side_review": {"by": "Execute-agent", "verdict": "yes", "evidence": "ok"}}, "")
    _o5, _s5 = pick_all([_rv], "ravi", gate=lambda fm: None, grads={}, holds={}, lane="Context")
    _o6, _ = pick_all([_rv], "ravi", gate=lambda fm: None, grads={}, holds={}, lane="TestB")
    _o7, _ = pick_all([_rv], "ravi", gate=lambda fm: None, grads={}, holds={}, lane="Reviews")
    assert not _o5 and not _o6 and _o7 and "ran a copy" in _s5[0][1]; ok += 1     # +6 runner/paired-run lane refused as reviewer, lane that ran neither allowed
    assert partner_id("PDF-SEGMENT-U7-noema-REG1", "ravi") == "PDF-SEGMENT-U7-ravi-REG1"; ok += 1  # +7 partner id
    _bl = [_ci("B1-ravi-R1", "ravi", 60, lane="reviewer", lc="BLOCKED"), _ci("B2-ravi-R1", "ravi", 60, lane="reviewer", held="A-138"),
           _ci("B3-ravi-R1", "ravi", 60, lane="reviewer", claimed="TestB-0001"), _ci("B4-ravi-R1", "ravi", 60, lane="reviewer")]
    _fbb, _ = idle_fallback_cands(_bl, "Learning", {"Learning", "condenser"}, "ravi")
    assert [c[2] for c in _fbb] == ["B4-ravi-R1"]; ok += 1                          # +8 fallback never offers BLOCKED/HELD/claimed (Learning got ASSEMBLE-U6 REG1)
    assert pickable_state({"lifecycle": "CLAIMABLE", "run_kind": "production", "type_id": "T", "type_version": 13},
                          "production", {"T": 12}, {}) and not pickable_state(_bl[3][1]); ok += 1  # +9 audit counts only pickable: version-refused production not counted
    _o8, _ = pick_all(_oc, None, gate=lambda fm: None, grads={}, holds={}, run_kind="production", lane="Production")
    assert _o8 and _o8[0][2] == "S-noema-R1"; ok += 1                             # +10 idle production lane takes overdue other-side test round as spare
    # A-509 plants: ordered empty + critique owed + D64 other-side overdue eligible
    # => other-side pick offered, not CRITIQUE exit(5); no eligible other-side => critique stands
    _owed = _cr("K2-noema-R1", writer="Noema", crit=_p1, prio=5)                  # pass 2 owed, Context/ravi may record it
    _kind, _eo, _ea, _ecq, _esk = empty_pick_choice(
        [_owed, _ci("S-noema-R1", "noema", 45)], "Context", "ravi", now=_now,
        gate=lambda fm: None, grads={}, holds={})
    assert _kind == "other-side" and _eo[0][2] == "S-noema-R1" and _ea["S-noema-R1"] == 45 and not _ecq; ok += 1  # A-509 D64 beats critique debt
    _kind, _eo, _ea, _ecq, _esk = empty_pick_choice(
        [_owed, _ci("Y-noema-R1", "noema", 10)], "Context", "ravi", now=_now,
        gate=lambda fm: None, grads={}, holds={})
    assert _kind == "other-side" and _eo[0][2] == "Y-noema-R1"; ok += 1  # RAVI-ONLY: young noema copy is second-copy work, beats critique debt
    _kind, _eo, _ea, _ecq, _esk = empty_pick_choice(
        [_owed, _ci("S-noema-R1", "noema", 45)], "Context", "ravi", now=_now,
        gate=lambda fm: "standards missing", grads={}, holds={})
    assert _kind == "critique" and _ecq[0][1] == "K2-noema-R1" and _esk; ok += 1  # A-509 gate-refused other-side: critique still offered
    assert "empty_pick_choice(" + "jobs.all_inst()" in open(os.path.abspath(__file__)).read(); ok += 1  # A-509 wired into main pick path, not dead code
    # REVFALLBACK-0034 (Hadi 00:33): any-non-maker review fallback after the deadline
    _an = dict(_re, reassigned_to="any-non-maker", claimed_by="TestB-2346", depends_on_instances=["UP-ravi-R1"])
    _ca = (0, 5, "J-ravi-R1", "x", _an, "")
    _ipl0 = jobs.input_producer_lanes
    jobs.input_producer_lanes = lambda fm, reader=None: {"execute"} if fm.get("depends_on_instances") else set()
    try:
        assert pick([_ca], side="ravi", gate=lambda fm: None, grads={}, holds={}, lane="Context")[0] is _ca; ok += 1   # 155 own-side non-maker lane offered after deadline+reassignment
        assert pick([_ca], side="ravi", gate=lambda fm: None, grads={}, holds={}, lane="TestB")[0] is None; ok += 1    # 156 maker lane refused
        _o, _sk = pick_all([_ca], "ravi", gate=lambda fm: None, grads={}, holds={}, lane="Execute")
        assert not _o and "produced this run's inputs" in _sk[0][1], _sk; ok += 1                                       # 157 input-producer lane refused
        _pre = {k: v for k, v in _an.items() if not k.startswith("reassigned")}
        assert pick([(0, 5, "J-ravi-R1", "x", _pre, "")], side="ravi", gate=lambda fm: None, grads={}, holds={}, lane="Context")[0] is not None; ok += 1  # 158 RAVI-ONLY: no deadline/reassignment wait for the other Ravi lane (was refused pre-16:42)
        _bld = (0, 5, "K-ravi-R1", "x", {"instance_id": "K-ravi-R1", "type_id": "PDF-SEGMENT", "lifecycle": "CLAIMABLE", "side": "ravi", "run_kind": "test"}, "")
        _o4, _ = pick_all([_ca, _bld], "ravi", gate=lambda fm: None, grads={}, holds={}, lane="Context")
        assert not _o4 or _o4[0][2] == "K-ravi-R1" or _o4[0][2] == "J-ravi-R1"; ok += 1                                # 159 pick_all keeps its build-before-review order (no regression)
    finally:
        jobs.input_producer_lanes = _ipl0
    # A-175 claim receipt plants: file holds the full injection, stdout stays a compact receipt
    _rd = tempfile.mkdtemp()
    _full = "INJECTED: OTHER-SIDE:noema 50m · instance(X-noema-R1) · type(T@v1)\n(copy)\n\nCLAIMED X-noema-R1 · kill at k (20 min)\nOBJECTIVE: o\n" + "TYPE INSTRUCTIONS:\n" + "step line\n" * 3000
    _rc = claim_receipt("X-noema-R1", "Production-0050", _full, out_dir=_rd)
    _rp = os.path.join(_rd, "Production-0050-X-noema-R1.md")
    assert open(_rp).read() == _full; ok += 1                                                      # 170 file holds the whole injection byte-for-byte
    import hashlib as _hl
    assert _hl.sha256(_full.encode()).hexdigest() in _rc and _rp in _rc; ok += 1                    # 171 receipt names path + sha256 of exactly that file
    assert len(_rc) < 1000 and "TYPE INSTRUCTIONS:" not in _rc and "step line" not in _rc; ok += 1  # 172 receipt is compact: no instruction body on stdout
    assert _rc.splitlines()[0].startswith("CLAIMED X-noema-R1") and "INJECTED: OTHER-SIDE:noema 50m" in _rc; ok += 1  # 173 CLAIMED + manifest (OTHER-SIDE tag) kept for the TLDR injected: line
    assert not os.path.exists(_rp + ".tmp"); ok += 1                                                # 174 atomic write leaves no tmp
    # OVERDUE-FIRST plants (Noema flag U4S1-noema-CAL claimable 05:08Z starved by priority sort)
    import datetime as _odt
    _now = _odt.datetime(2026, 12, 17, 7, 30, tzinfo=_odt.timezone.utc)
    def _oc_(iid, prio, mins, lc="CLAIMABLE"):
        t = (_now - _odt.timedelta(minutes=mins)).isoformat()
        return (prio, 10, iid, "x", {"instance_id": iid, "lifecycle": lc, "priority": prio, "history": [f"{t} PENDING->CLAIMABLE ready"]}, "")
    _fresh, _old = _oc_("F-noema-R1", 17, 5), _oc_("U4S1-noema-CAL", 30, 142)
    assert [c[2] for c in overdue_first([_fresh, _old], now=_now)] == ["U4S1-noema-CAL", "F-noema-R1"]; ok += 1   # 183 overdue priority-30 beats fresh priority-17
    _f2 = _oc_("G-noema-R1", 20, 10)
    assert [c[2] for c in overdue_first([_fresh, _f2], now=_now)] == ["F-noema-R1", "G-noema-R1"]; ok += 1      # 184 none overdue: priority order kept
    _o2 = _oc_("H-noema-R1", 5, 40)
    assert [c[2] for c in overdue_first([_o2, _fresh, _old], now=_now)] == ["U4S1-noema-CAL", "H-noema-R1", "F-noema-R1"]; ok += 1  # 185 overdue among themselves oldest first
    _sub = _oc_("S-ravi-R1", 1, 300, lc="SUBMITTED")
    assert [c[2] for c in overdue_first([_fresh, _sub], now=_now)] == ["F-noema-R1", "S-ravi-R1"]; ok += 1      # 186 only CLAIMABLE is reordered (review work untouched)
    assert [c[2] for c in overdue_first([_oc_("E-noema-R1", 1, 29), _oc_("D-noema-R1", 2, 30)], now=_now)] == ["D-noema-R1", "E-noema-R1"]; ok += 1  # 187 bound is exactly CLAIM_DEADLINE_MIN (30 in, 29 out)
    # watchdog0500 named-lane plants (Forward 0454 F1)
    _nlc = C("OPS-LANE-WAKEUP-noema-R3", lane="Execute", report_file="plans/hq/lane_wakeup/Execute/TEST-OPS-LANE-WAKEUP-noema-R3.md")
    ch, sk = pick([_nlc], side="noema", gate=lambda fm: None, grads={}, holds={}, lane="Forward")
    assert ch is None and "named lane Execute" in sk[0][1]; ok += 1   # 188 named-lane instance never handed cross-lane
    ch, sk = pick([_nlc], side="noema", gate=lambda fm: None, grads={}, holds={}, lane="Execute")
    assert ch and ch[2] == "OPS-LANE-WAKEUP-noema-R3"; ok += 1        # 189 its own lane still picks it
    ch, sk = pick([C("G-noema-R1", lane="Execute")], side="noema", gate=lambda fm: None, grads={}, holds={}, lane="Forward")
    assert ch and ch[2] == "G-noema-R1"; ok += 1                     # 190 lane without lane-folder report stays fallback-eligible
    # sprint0517 A-297 plants: RESPOND binds via response_file/tldr_file, no report_file
    _nr = C("OPS-LANE-RESPOND-noema-R5", lane="Execute",
            response_file="plans/hq/lane_wakeup/Execute/TEST-OPS-LANE-RESPOND-noema-R5-resp.md",
            tldr_file="plans/hq/lane_wakeup/Execute/TEST-OPS-LANE-WAKEUP-noema-R1.md")
    ch, sk = pick([_nr], side="noema", gate=lambda fm: None, grads={}, holds={}, lane="Forward")
    assert ch is None and "named lane Execute" in sk[0][1] and "response_file" in sk[0][1]; ok += 1   # 191 RESPOND never handed cross-lane
    ch, sk = pick([_nr], side="noema", gate=lambda fm: None, grads={}, holds={}, lane="Execute")
    assert ch and ch[2] == "OPS-LANE-RESPOND-noema-R5"; ok += 1      # 192 its own lane still picks it
    _nt = C("OPS-LANE-RESPOND-noema-R6", lane="Execute",
            tldr_file="plans/hq/lane_wakeup/Execute/TEST-OPS-LANE-WAKEUP-noema-R2.md")
    ch, sk = pick([_nt], side="noema", gate=lambda fm: None, grads={}, holds={}, lane="Forward")
    assert ch is None and "tldr_file" in sk[0][1]; ok += 1           # 193 tldr_file alone also binds
    # W4 plants: cross-lead named lane (RESPOND to other lead's report) never binds
    _xr = C("OPS-LANE-RESPOND-ravi-R8", lane="Forward",
            response_file="plans/hq/lane_wakeup/Forward/TEST-OPS-LANE-RESPOND-ravi-R8-resp.md")
    ch, sk = pick([_xr], side="ravi", gate=lambda fm: None, grads={}, holds={}, lane="Reviews")
    assert ch and ch[2] == "OPS-LANE-RESPOND-ravi-R8"; ok += 1   # 194 ravi copy bound to Noema lane Forward is pickable by a Ravi lane
    _xn = C("OPS-LANE-RESPOND-noema-R7", lane="Context",
            response_file="plans/hq/lane_wakeup/Context/TEST-OPS-LANE-RESPOND-noema-R7-resp.md")
    ch, sk = pick([_xn], side="noema", gate=lambda fm: None, grads={}, holds={}, lane="Reviews")
    assert ch and ch[2] == "OPS-LANE-RESPOND-noema-R7"; ok += 1   # 195 noema copy bound to Ravi lane Context is pickable by a Noema lane
    _nh = _ci("N-noema-R1", "noema", 60)
    _nh[1]["history"] = ["2026-12-17T04:00:00+00:00 PLANNED->PENDING minted"]
    _nh[1]["minted_by"] = "noema"
    _nh[1]["critique"] = [{"pass": 1, "by": "noema-mint", "side": "noema", "verdict": "clean",
                           "note": "n", "at": "2026-12-17T04:10:00+00:00"},
                          {"pass": 2, "by": "ravi-x", "side": "ravi", "verdict": "clean",
                           "note": "n", "at": "2026-12-17T04:55:00+00:00"}]
    _oc2, _oa2 = other_side_cands([_nh], "Context", "ravi",
                                  now=_dtc.datetime(2026, 12, 17, 5, 40, tzinfo=_dtc.timezone.utc))
    assert [c[2] for c in _oc2] == ["N-noema-R1"] and _oa2["N-noema-R1"] == 45; ok += 1   # 197 no CLAIMABLE history line: D64 ages from approval pass
    _ow = C("OPS-LANE-WAKEUP-ravi-R6", lane="Context",
            report_file="plans/hq/lane_wakeup/Context/TEST-OPS-LANE-WAKEUP-ravi-R6.md")
    ch, sk = pick([_ow], side="ravi", gate=lambda fm: None, grads={}, holds={}, lane="TestB")
    assert ch is None and "named lane Context" in sk[0][1]; ok += 1   # 196 own-lead named lane still binds
    # A-445 plants: one earlier-session live job no longer blocks the lane
    assert live_pick_block([], "TestB-1605") is None; ok += 1                     # 202 no live job picks
    assert live_pick_block([("PDF-FRESH-CHECK-U12-ravi-R101", "TestB-1555")], "TestB-1605") is None; ok += 1  # 203 A-445 replay: second parallel claim allowed
    assert "this worker" in live_pick_block([("X-ravi-R1", "TestB-1605")], "TestB-1605"); ok += 1            # 204 same-worker re-pick still finishes own first
    assert "cap 2" in live_pick_block([("X-ravi-R1", "TestB-1555"), ("Y-ravi-R1", "TestB-1540")], "TestB-1605"); ok += 1  # 205 cap reached blocks, no accumulation
    assert live_pick_block([("X-ravi-R1", "TestB-1555")], "TestB-1605", cap=1) is not None; ok += 1          # 206 cap is the binding number
    # W10 plants: same-named lane on the other side never fills this lane's cap
    _w10 = [("", {"instance_id": "PDF-FRESH-CHECK-U10-noema-R14", "side": "noema", "lifecycle": "CLAIMED", "claimed_by": "Reviews-1452"}, ""),
            ("", {"instance_id": "PDF-LEGIBILITY-U14-noema-R13", "side": "noema", "lifecycle": "CLAIMED", "claimed_by": "Reviews-1558"}, ""),
            ("", {"instance_id": "PDF-LEGIBILITY-U9-noema-R14", "side": "noema", "lifecycle": "CLAIMED", "claimed_by": "Reviews-1631",
                  "run_by_other_side": "ravi-Reviews after 40m claim deadline"}, ""),
            ("", {"instance_id": "X-pool-PROD", "side": "pool", "lifecycle": "CLAIMED", "claimed_by": "Reviews-1632"}, "")]
    assert [e[0] for e in own_live_entries(_w10, "Reviews", "ravi")] == ["PDF-LEGIBILITY-U9-noema-R14", "X-pool-PROD"]; ok += 1   # 207 W10 replay: Noema Reviews' 2 claims do not block Ravi Reviews; D64 run + pool still count
    assert len(own_live_entries(_w10, "Reviews", "noema")) == 4; ok += 1   # 208 Noema Reviews still sees its own claims (D64/pool fail closed)
    assert live_pick_block([(e[0], e[2]) for e in own_live_entries(_w10[:2], "Reviews", "ravi")], "Reviews-1633") is None; ok += 1   # 209 idle Ravi Reviews picks instead of exit 5
    _rr = [("", {"instance_id": "PDF-FRESH-CHECK-U11-ravi-R18", "lifecycle": "IN_REVIEW",
                 "reassigned_to": "fallback-lane", "filter_tags": ["pdf", "review", "fresh", "atomic"],
                 "side_review": {"by": "TestB-agent", "verdict": "yes", "evidence": "ok"}}, "")]
    assert reassigned_review_cands(_rr, set(), "forward") == []; ok += 1   # 210 W10 replay: --tags forward excludes the reassigned review, builder claims a build
    assert [c[2] for c in reassigned_review_cands(_rr, set())] == ["PDF-FRESH-CHECK-U11-ravi-R18"]; ok += 1   # 211 no tags: reassigned review still offered to any lane
    assert reassigned_review_cands(_rr, {"PDF-FRESH-CHECK-U11-ravi-R18"}) == []; ok += 1   # 212 already-fed instance never duplicated
    # SINGLE-LEAD (16:42, supersedes UNBLOCK-2210 deadline): distinct-stream Ravi lane offered pass 2 at once
    import datetime as _dtu
    _t45 = (_dtu.datetime.now(_dtu.timezone.utc) - _dtu.timedelta(minutes=45)).isoformat(timespec="seconds")
    _t5 = (_dtu.datetime.now(_dtu.timezone.utc) - _dtu.timedelta(minutes=5)).isoformat(timespec="seconds")
    _afm = {"instance_id": "APD-ravi-R1", "type_id": "PDF-SEGMENT", "run_kind": "test", "minted_by": "ravi", "lifecycle": "PENDING",
            "critique": [{"pass": 1, "by": "ravi-mint", "side": "ravi", "at": _t45, "verdict": "clean", "note": "p1"}]}
    assert [c[1] for c in critique_cands([("p", _afm, "")], "Reviews", "ravi")] == ["APD-ravi-R1"]; ok += 1
    _bfm = dict(_afm, critique=[dict(_afm["critique"][0], at=_t5)])
    assert [c[1] for c in critique_cands([("p", _bfm, "")], "Reviews", "ravi")] == ["APD-ravi-R1"]; ok += 1  # fresh pass 1: no 30m wait under single-lead
    assert "--fallback" in critique_job_text(2, "APD-ravi-R1", "Reviews", "ravi", fm=_afm); ok += 1
    _stale = critique_job_text(1, "APD-ravi-R1", "Context", "ravi", fm=_afm)  # A-740 plant: pass1 already on file
    assert "already recorded" in _stale and "--pass 1" not in _stale and "pass 2 owed" in _stale, _stale; ok += 1
    _dead = critique_job_text(2, "APD-ravi-R1", "Reviews", "ravi", fm=dict(_afm, lifecycle="CANCELLED"))
    assert "CANCELLED" in _dead and "do not record" in _dead and "--pass 2" not in _dead, _dead; ok += 1  # cancelled-pair race recheck
    assert critique_cands([("p", dict(_afm, lifecycle="CANCELLED"), "")], "Reviews", "ravi") == []; ok += 1
    # A-1049 plant: UNIT-PDF v11 named lane lead/[lead] (main never consumes lane work), so
    # Context/builder lanes starved beside unpickable parents (Context 2110 picked none).
    # Read the REAL type files: a CLAIMABLE UNIT-PDF instance carrying the type's lanes must
    # be offered by jobs.next_for to Context, while the Hadi-gate children stay lead-only.
    import re as _re1049
    def _type_lanes1049(tid):
        _tp = os.path.join(HERE, "..", "..", "job_types", "pdf", tid + ".md")
        _tx = open(_tp).read()
        _dl = _re1049.search(r"^default_lane:\s*(\S+)", _tx, _re1049.M).group(1)
        _sc = _re1049.search(r"^side_chats:\s*\[(.*?)\]", _tx, _re1049.M).group(1)
        return _dl, [x.strip().strip("\"'") for x in _sc.split(",") if x.strip()]
    _up_dl, _up_sc = _type_lanes1049("UNIT-PDF")
    assert (_up_dl, _up_sc) == ("builder", ["builder"]), (_up_dl, _up_sc); ok += 1   # A-1049 UNIT-PDF is builder-lane, never lead
    _old_types1049, _old_all1049 = jobs.TYPES, jobs.all_inst
    jobs.TYPES = os.path.abspath(os.path.join(HERE, "..", "..", "job_types"))
    _plant1049 = [("p", {"instance_id": "UNIT-PDF-U6-ravi-R99", "type_id": "UNIT-PDF", "lifecycle": "CLAIMABLE",
                         "side": "ravi", "run_kind": "test", "priority": 1, "default_lane": _up_dl, "side_chats": _up_sc,
                         "filter_tags": ["pdf"], "scope": {"unit": "unit-06"}, "target_files": []}, "BODY"),
                  ("p", {"instance_id": "PDF-STAMP80-U6-ravi-R99", "type_id": "PDF-STAMP80", "lifecycle": "CLAIMABLE",
                         "side": "ravi", "run_kind": "test", "priority": 1,
                         "default_lane": _type_lanes1049("PDF-STAMP80")[0], "side_chats": _type_lanes1049("PDF-STAMP80")[1],
                         "filter_tags": ["pdf"], "scope": {"unit": "unit-06"}, "target_files": []}, "BODY")]
    jobs.all_inst = lambda: iter(_plant1049)
    try:
        _offered1049 = [c[2] for c in jobs.next_for("Context", top=10)]
    finally:
        jobs.TYPES, jobs.all_inst = _old_types1049, _old_all1049
    assert _offered1049 == ["UNIT-PDF-U6-ravi-R99"], _offered1049; ok += 1   # A-1049 Context/builder offered UNIT-PDF; lead STAMP80 never offered
    print(f"lane_wake selftest PASS {ok}/{ok}")   # ENGFIX-1507a: denominator was a stale literal 196 (ok was already 211)

# Claim-commit gate (r-1034/n-2141, duplicate claim Execute 0810+0834): a claim that only
# exists in one side's local tree is invisible to the other side until seal, so both can
# claim the same CLAIMABLE instance inside one sync window and one run is discarded.
# Two halves: (1) before claiming, re-read the instance on fresh git (FETCH_HEAD in the
# repo mirror the cron fetched) and refuse if it is already live there under another
# worker; (2) after claiming, queue the claim commit (claimed_by/at) through jobcommit
# BEFORE printing the injection, so no work starts on an uncommitted claim. A failed
# claim commit refuses the wake (exit 6): the agent routes it, the worker never starts.
REPO = os.path.expanduser("~/workspace/section-zero/repo")
# n-2143(c), agreed r-1038: exit 6 route is re-queue the same CLAIM commit,
# never reactivate (reactivate clears the claim being landed); pusher dead = HELD named.
EXIT6_ROUTE = ("agent route: re-queue the same CLAIM commit through jobcommit; "
               "never reactivate (that clears the claim being landed); "
               "if the pusher is dead, name the instance HELD until it lands")

def fresh_claim_state(iid, worker, runner=subprocess.run):
    """(refusal, note): refusal None = safe to claim. Tree path carries the
    section-zero/jobs/ prefix (n-2143: bare plans/ path never resolves in the
    mirror, half 1 was dead live while mock plants passed). Missing mirror/blob
    = no evidence (new mint not landed yet), never a refusal on absence alone,
    but named in note so a silently-off gate is visible in the wake output."""
    try:
        r = runner(["git", "-C", REPO, "show",
                    f"FETCH_HEAD:section-zero/jobs/plans/job_instances/{iid}.md"],
                   capture_output=True, text=True, timeout=30)
    except Exception as e:
        return None, f"fresh-git claim check unreadable ({e}); half 1 off this wake"
    if r.returncode != 0:
        return None, "fresh-git claim check: instance not on FETCH_HEAD (unlanded mint or no mirror); half 1 no evidence"
    life = by = ""
    for line in r.stdout.splitlines():
        if line.startswith("lifecycle:"): life = line.split(":", 1)[1].strip()
        if line.startswith("claimed_by:"): by = line.split(":", 1)[1].strip().strip("'\"")
        if life and by: break
    if life in ("CLAIMED", "RUNNING", "SUBMITTED", "DONE") and by and by != worker:
        return f"already {life} on fresh git by {by}", None
    return None, None

# Local claim ledger (Context-1441/TestB-1443 collision, 2026-12-16): mint+claim not yet
# landed, sync overwrote the local CLAIMED file back to CLAIMABLE, second lane on the
# same machine claimed the same instance. The ledger lives OUTSIDE the synced tree
# (~/.sz_claim_ledger.jsonl, env SZ_CLAIM_LEDGER) so sync cannot erase it; a claim by
# another worker inside the window refuses the pick even if the instance file reads
# CLAIMABLE again. Same-worker re-claim (reactivate path) is allowed.
import time as _time
CLAIM_LEDGER = os.environ.get("SZ_CLAIM_LEDGER") or os.path.expanduser("~/.sz_claim_ledger.jsonl")
CLAIM_WINDOW_S = 3600  # kill rule: instances run <=60m; older claim = dead, re-claimable

def reactivated_at(fm):
    """Epoch of the latest ->CLAIMABLE history transition, or None.

    watchdog2053: BLOCKED->CLAIMABLE reactivation (often by the other
    lead, on another VM) writes no local ledger release, so the dead
    claim kept refusing the picker for the full window beside a
    CLAIMABLE instance. The instance history is the landed truth the
    picker can read: a ledger row older than the latest reactivation
    is superseded by it."""
    import datetime as _dt, re as _re
    best = None
    for h in (fm or {}).get("history") or []:
        m = _re.match(r"\s*(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:[+-]\d{2}:\d{2}|Z)?)\s+\S+->CLAIMABLE\b", str(h))
        if not m: continue
        try: ts = _dt.datetime.fromisoformat(m.group(1).replace("Z", "+00:00")).timestamp()
        except ValueError: continue
        best = ts if best is None else max(best, ts)
    return best

def claim_window_s(fm):
    """pickstall-2320: the ledger window is the instance's own kill rule, never a flat hour.
    Reviews-2248 claimed ASSET-ADOPT-U9T-noema-R9 (kill_at_minutes 10), abandoned it before
    the claim commit landed, and the flat 3600 s window refused Forward/Execute/Reviews for
    ~60 min (eight wakes 22:54-23:05+) beside a CLAIMABLE instance. A claim older than the
    instance's kill_at_minutes is dead by the engine's kill rule (template kill_at = 2x size
    bucket). Missing/invalid kill_at_minutes falls back to CLAIM_WINDOW_S (60 m kill rule)."""
    try:
        k = float((fm or {}).get("kill_at_minutes") or 0)
    except (TypeError, ValueError):
        k = 0
    return min(CLAIM_WINDOW_S, k * 60) if k > 0 else CLAIM_WINDOW_S

def claim_ledger_refusal(iid, worker, path=None, now=None, reactivated_at=None, window_s=None):
    path = path or CLAIM_LEDGER; now = now or _time.time()
    window_s = CLAIM_WINDOW_S if window_s is None else window_s
    try: lines = open(path).read().splitlines()
    except OSError: return None
    for line in reversed(lines):
        try: r = _j.loads(line)
        except Exception: continue
        if r.get("iid") != iid: continue
        if r.get("released"): return None  # kill+reactivate release: dead claim no longer blocks
        if reactivated_at and float(r.get("ts", 0)) < reactivated_at: return None  # superseded by landed reactivation (watchdog2053)
        if now - float(r.get("ts", 0)) > window_s: return None  # per-instance kill window (pickstall-2320)
        if r.get("worker") and r["worker"] != worker:
            return f"claimed by {r['worker']} {int((now-float(r['ts']))/60)}m ago (local claim ledger; instance file may have been sync-overwritten)"
        return None
    return None

def record_release(iid, by, path=None, now=None):
    """Kill+reactivate must release the local claim ledger in the same act, else the
    reactivated instance stays refused until the window expires (R14, 1553/1556)."""
    with open(path or CLAIM_LEDGER, "a") as f:
        f.write(_j.dumps({"iid": iid, "released": True, "by": by, "ts": now or _time.time()}) + "\n")

def record_claim(iid, worker, path=None, now=None):
    path = path or CLAIM_LEDGER
    with open(path, "a") as f:
        f.write(_j.dumps({"iid": iid, "worker": worker, "ts": now or _time.time()}) + "\n")


def jobcommit_stale(path=None):
    """watchdog1643 exit6 root, proven from lane trees: plans_root() fix
    landed in git (jobcommit.py:51) but lane sync wanted()/extra sets
    exclude context/jobcommit.py+gitq.py, so Execute-1643/Forward-1642
    trees still carry L=~/workspace/section-zero/polish/plans/ hardcoded
    and every claim-commit refuses exit 33 -> exit 6, burning one fresh
    instance per wake via the failed-claim ledger (R13 1639, R14 1642).
    Detect that exact stale shape BEFORE claiming: no instance burns.
    Route: lane sync extra set must add context/jobcommit.py + gitq.py."""
    jc = path or os.path.join(HERE, "..", "..", "context", "jobcommit.py")
    try: src = open(jc).read()
    except OSError as e: return f"jobcommit.py unreadable at {jc}: {e}"
    if "def plans_root" not in src and "polish/plans" in src:
        return ("stale context/jobcommit.py (hardcoded polish/plans L, no plans_root): "
                "lane sync extra set must include context/jobcommit.py + context/gitq.py; "
                "claiming now would burn this instance on exit 6")
    return None

HEAL_RAW = ("https://raw.githubusercontent.com/hadi-nayebi/hadosh-production-contexts/"
            "muse/sz-jobs/section-zero/jobs/plans/context/")

def heal_stale_jobcommit(ctx=None, fetch=None):
    """Hadi 2026-12-16 17:14: exit6 sat 3 h because the cure lived only in
    each lane's own sync set (off-git, one side). lane_wake is fetched every
    wake, so the cure lives here: when context/jobcommit.py is stale, refresh
    context/jobcommit.py + context/gitq.py from the vendored copies beside
    this file (core/jobs/_ctx_vendor/) or, failing that, the public branch
    raw files; write atomically, keep a .stale backup, re-check. Returns
    (healed: bool, detail)."""
    ctx = ctx or os.path.join(HERE, "..", "..", "context")
    vend = os.path.join(HERE, "_ctx_vendor")
    got = {}
    for name in ("jobcommit.py", "gitq.py"):
        src = None
        vp = os.path.join(vend, name)
        if os.path.exists(vp):
            src = open(vp).read()
        elif fetch is not None:
            src = fetch(name)
        else:
            try:
                import urllib.request
                with urllib.request.urlopen(HEAL_RAW + name, timeout=20) as r:
                    src = r.read().decode()
            except Exception as e:
                return False, f"heal source unreachable for {name}: {e}"
        try: compile(src, name, "exec")
        except Exception as e: return False, f"heal source for {name} does not compile: {e}"
        got[name] = src
    if "def plans_root" not in got["jobcommit.py"]:
        return False, "heal source jobcommit.py has no plans_root (also stale); not written"
    os.makedirs(ctx, exist_ok=True)
    for name, src in got.items():
        dst = os.path.join(ctx, name)
        if os.path.exists(dst):
            try: os.replace(dst, dst + ".stale")
            except OSError: pass
        tmp = dst + ".heal"
        open(tmp, "w").write(src); os.replace(tmp, dst)
    left = jobcommit_stale(os.path.join(ctx, "jobcommit.py"))
    return (left is None), (left or "healed context/jobcommit.py + gitq.py")

def _jc_env():
    env = dict(os.environ)
    env["SZ_PLANS_ROOT"] = os.path.abspath(os.path.join(HERE, "..", ".."))
    return env

def release_commit(ids, lane, side, runner=subprocess.run):
    """MAIN-1945p: readiness released pre-minted production (type graduated) on this tree;
    commit those instance files so every lane on both sides sees them CLAIMABLE. No ids = no call."""
    if not ids: return True, "nothing released"
    jc = os.path.join(HERE, "..", "..", "context", "jobcommit.py")
    stamp = __import__("datetime").datetime.now().strftime("%H%M%S")
    cmd = [sys.executable, jc, f"RELEASE-{lane}-{stamp}", f"release graduated production: {', '.join(ids)}",
           "--files"] + [f"plans/job_instances/{i}.md" for i in ids] + ["--author", side or "ravi"]
    try:
        r = runner(cmd, capture_output=True, text=True, timeout=120, env=_jc_env())
    except Exception as e:
        return False, f"jobcommit raised {e}"
    return r.returncode == 0, (r.stdout + r.stderr).strip()[-300:]

def claim_commit(iid, worker, side, runner=subprocess.run):
    """Queue the claim commit; returns (ok, detail). Injection prints only on ok."""
    jc = os.path.join(HERE, "..", "..", "context", "jobcommit.py")
    cmd = [sys.executable, jc, f"CLAIM-{worker}", f"claim {iid} by {worker} before work",
           "--files", f"plans/job_instances/{iid}.md", "--author", side or "ravi"]
    try:
        r = runner(cmd, capture_output=True, text=True, timeout=120, env=_jc_env())
    except Exception as e:
        return False, f"jobcommit raised {e}"
    return r.returncode == 0, (r.stdout + r.stderr).strip()[-300:]


def kill_side(side):
    """Scanner side for jobs.kill_scan (n-2307): only a known lead side may kill
    its own sided instances; anything else scans side-less (undecided, safe)."""
    return side if side in ("ravi", "noema") else None

def main():
    os.chdir(os.path.abspath(os.path.join(HERE, "..", "..", "..")))   # engine paths are relative to the polish root (cwd trap, n-1987)
    ap = argparse.ArgumentParser(); ap.add_argument("--lane", required=True); ap.add_argument("--worker", required=True)
    ap.add_argument("--tags"); ap.add_argument("--claim", action="store_true")
    ap.add_argument("--inline", action="store_true", help="A-175: print the full injection to stdout instead of the receipt + file")
    ap.add_argument("--side", help="only pick instances minted for this side (ravi|noema); unknown side never passes")
    ap.add_argument("--run-kind", choices=["test", "production"], default=None,
                    help="D21: production = pick only run_kind production instances of graduated types; default/test = never pick production")
    ap.add_argument("--top", type=int, default=0, help="list the next N candidates with history flag and skip reasons"); a = ap.parse_args()
    rk, why = lane_run_kind(a.lane, a.run_kind)
    if why: print("USAGE:", why); sys.exit(2)
    a.run_kind = rk
    jobs.ensure_root()  # queueR139 cwd trap (merged from git 04e76e30): never seal picked-none from plans/
    killed = jobs.kill_scan(side=kill_side(a.side)); unlocked = jobs.readiness()
    if a.claim and a.run_kind != "production":
        # REVFALLBACK-0034: the review-deadline sweep was only printed as a MAIN ACTION and never
        # applied (00:31: 8 Ravi runs 31-65m overdue, unreassigned), so no lane could take them.
        # Apply the 3 oldest due reassignments each claiming wake, one commit with exactly those files.
        try:
            import review_deadline as _rd
            _rres, _rdet = _rd.apply_due(limit=3, tag=f"RD-{a.lane}")
            for _r in _rres: print(f"REVIEW-DEADLINE {_r.get('iid')}: {_r.get('action')} -> {_r.get('to', '-')}")
            if _rres: print(f"REVIEW-DEADLINE commit: {_rdet}")
        except BaseException as e:
            print(f"REVIEW-DEADLINE apply failed ({e}); reviews stay with the other side")  # n-2307 owner-side kill gate: a lane sweep kills only its own side's past-kill_at instances
    if getattr(jobs, "LAST_RELEASED", None):   # MAIN-1945p graduated production released -> commit so both sides see it
        _rok, _rdet = release_commit(jobs.LAST_RELEASED, a.lane, a.side or "ravi")
        print(f"[lane {a.lane}] released at graduation: {jobs.LAST_RELEASED} · commit {'queued' if _rok else 'FAILED: ' + _rdet}")
    own = own_live_entries(jobs.all_inst(), a.lane, a.side)   # W10: Reviews/Learning exist on both sides; prefix alone blocked the wrong lead's lane
    live_entries = [(i, by) for i, l, by in own if l in OPEN]
    live = [i for i, _ in live_entries]; blocked = [i for i, l, _ in own if l == "BLOCKED"]
    print(f"[lane {a.lane}] killed now: {killed or 'none'} · unlocked: {len(unlocked)} {unlocked or '[]'} · "
          f"running own: {live or 'none'} · blocked own (agent's to route): {blocked or 'none'}")
    _block = live_pick_block(live_entries, a.worker)   # A-445 parallel claim under LIVE_CAP
    if _block: print("FINISH OWN FIRST:", ", ".join(live), f"({_block})"); sys.exit(5)
    if live_entries:
        print(f"PARALLEL CLAIM (A-445): lane holds {len(live_entries)} live job(s) "
              + ", ".join(f"{i} by {by}" for i, by in live_entries)
              + f" (cap {LIVE_CAP}); picking a second claimable job instead of idling - "
                "finish the live job first if it is yours to finish, it deadline-reclaims at kill_at")
    # MAIN-1250p: the side filter lives in pick() only. next_for(side=a.side) dropped every other-side
    # instance before pick saw it, so the watchdog1243 pool rule was dead live (Production 1250 picked none).
    def _cands():
        c = jobs.next_for(a.lane, a.tags.split(",") if a.tags else None, top=200, side=None) or []
        if a.run_kind != "production":
            # A-29: next_for offers CLAIMABLE only, so SUBMITTED review work never reached pick_all
            # and a builder lane idled beside its own side's submitted panels. Feed this lane's
            # SUBMITTED instances (same lane/tag fit as next_for) after the build candidates;
            # pick_all offers them as fallback, or ahead of builds when IN_REVIEW is
            # past the review deadline and this lane may stamp it (A-239).
            _names = jobs.lane_names(a.lane)
            _subs = [(fm.get("deadline") or "9999", fm.get("estimated_minutes", 10), fm["instance_id"], p, fm, body)
                     for p, fm, body in jobs.all_inst() if fm.get("lifecycle") in ("SUBMITTED", "IN_REVIEW")
                     and (set(fm.get("side_chats") or []) | {fm.get("default_lane")}) & _names
                     and (not a.tags or set(a.tags.split(",")) <= set(fm.get("filter_tags") or []))]
            # REVFALLBACK-0034 (Hadi 00:33): a deadline-reassigned test run is reviewable by ANY
            # non-maker lane, whatever its role fit; pick_all refuses maker/input-producer
            # lanes, and A-239 ranks an overdue IN_REVIEW ahead of new builds so the
            # 30m deadline drains even while build work exists.
            _have = {x[2] for x in _subs}
            _subs += reassigned_review_cands(jobs.all_inst(), _have, a.tags)   # W10: --tags binds reassigned reviews too
            _subs.sort(key=lambda c: (int(c[4].get("priority", 50)), str(c[4].get("done_at") or "9999"), c[2]))  # oldest wait first
            c = c + _subs
        return c
    # RAVI-ONLY (Hadi 2026-12-19 16:42): noema CLAIMABLE test copies are
    # this lane's second-copy work from the first pick (no 30m wait, never
    # a partner this lane made); os_ages doubles as the claim-record set.
    _second_ids, _second_ages = set(), {}
    if a.side == "ravi" and a.run_kind != "production":
        try:
            _sc_cands, _second_ages = other_side_cands(jobs.all_inst(), a.lane, a.side)
            _second_ids = {c[2] for c in _sc_cands}
            if _second_ids:
                print(f"RAVI-ONLY second copies claimable by lane {a.lane}: {sorted(_second_ids)}")
        except Exception as e:
            print(f"RAVI-ONLY second-copy scan failed ({e}); own-side pick stands")
    cands = overdue_first(_cands())   # OVERDUE-FIRST: unclaimed >= CLAIM_DEADLINE_MIN first, oldest first
    _esc = resp_debt_escalation(a.lane, [f for _ld in ("lane_tldr", "lane_wakeup")  # WAKEUP rename: both dirs (Hadi 22:19-22:22)
                                         for _p in [os.path.join(HERE, "..", "..", "hq", _ld, a.lane)] if os.path.isdir(_p)
                                         for f in os.listdir(_p)])
    if _esc: print(_esc)   # TLDR-2210a/n-2348: escalation stamp, pick proceeds regardless of debt
    ordered, skipped = pick_all(cands, a.side, run_kind=a.run_kind, lane=a.lane, second_copy_ids=_second_ids)
    if ordered and a.side in ("ravi", "noema") and a.run_kind != "production":
        # r-1571 + A-1523: critique pass-2 debt (other side starved, >=4 PENDING
        # owed, or oldest debt >=10m) outranks own build work -- approve pace
        try: _pre = critique_preempts(jobs.all_inst(), a.lane, a.side)
        except Exception as e: _pre = None; print(f"CRITIQUE preempt scan failed ({e}); build pick stands")
        if _pre:
            print(f"CRITIQUE PREEMPTS (A-1523 approve pace): owed pass {_pre[0]} on {_pre[1]} ranks ahead of own build work {ordered[0][2]}")
            print(critique_job_text(_pre[0], _pre[1], a.lane, a.side)); sys.exit(5)
    if a.claim and a.run_kind != "production" and not any(
            c[4].get("lifecycle") not in ("SUBMITTED", "IN_REVIEW") for c in ordered):
        # A-1523: critique debt before new minting. Mint-on-empty used to run
        # ahead of the empty-pick critique offer, so an idle lane minted a
        # fresh pair (new pass-2 debt) while PENDING copies still owed their
        # pass -- minting structurally outran approve. Drain owed pass 2+
        # first; mint only when no critique debt this lane may record stands.
        _cq_debt = []
        if a.side in ("ravi", "noema"):
            try: _cq_debt = [c for c in critique_cands(jobs.all_inst(), a.lane, a.side) if c[0] >= 2]
            except Exception as e: print(f"CRITIQUE debt scan failed ({e}); mint-on-empty stands")
        if _cq_debt:
            print(f"CRITIQUE BEFORE MINT (A-1523): {len(_cq_debt)} pass-2+ critique(s) owed; "
                  f"no new mint until approve drains")
            print(critique_job_text(_cq_debt[0][0], _cq_debt[0][1], a.lane, a.side)); sys.exit(5)
        # A-109 mint-on-empty: no build work pickable (only review fallback or
        # nothing) — drain one usable queued fill for this side before falling
        # to review/picked-none, else mint_queue deadlocks behind mint-on-claim.
        try:
            _minted, _mlogs, _qchanged = mint_on_empty(
                a.side, [f for _, f, _ in jobs.all_inst()], lane_names=jobs.lane_names(a.lane))
            for _line in _mlogs: print(f"MINT-ON-EMPTY {_line}")
            if _minted:
                jobs.readiness()   # flip the fresh mint CLAIMABLE/HELD-chain before re-pick + commit
                _mok, _mdetail = mint_commit(_minted, a.worker, a.side, _qchanged)
                print(f"mint-on-empty commit {'queued' if _mok else 'FAILED'} MINTONCLAIM-{a.worker}: {_mdetail}"
                      + ("" if _mok else " — minted files local only, sprint commits them"))
                cands = overdue_first(_cands())   # OVERDUE-FIRST: unclaimed >= CLAIM_DEADLINE_MIN first, oldest first
                ordered, skipped = pick_all(cands, a.side, run_kind=a.run_kind, lane=a.lane, second_copy_ids=_second_ids)
        except BaseException as e:
            print(f"MINT-ON-EMPTY failed ({e}); review fallback / picked-none stands")
    fb_roles = {}
    if a.side in ("ravi", "noema") and a.run_kind != "production":
        # ENGFIX-1507a: own-role test rounds empty is the trigger, not ordered empty --
        # a production instance in `ordered` must not bury the side's gate-passing
        # cross-role test rounds (PDF-FRESH-CHECK reviewer rounds beside Context).
        try:
            _fb, fb_roles = idle_fallback_cands(jobs.all_inst(), a.lane, jobs.lane_names(a.lane), a.side)
            if _fb:
                _fo, _fsk = pick_all(_fb, a.side, run_kind=a.run_kind, lane=a.lane, second_copy_ids=_second_ids)
                ordered, _taken = role_fallback_tests(ordered, _fo, lane=a.lane)
                if _taken:
                    skipped = skipped + _fsk
                    print(f"FALLBACK: no own-role test round claimable for {sorted(jobs.lane_names(a.lane))}; "
                          f"offering {len(_taken)} cross-role test round(s) ahead of production, "
                          f"top {_taken[0][2]} ({fb_roles.get(_taken[0][2])})")
        except Exception as e:
            print(f"FALLBACK scan failed ({e}); own-role pick stands")
    os_ages = dict(_second_ages)   # RAVI-ONLY: claim recording keys off this even on the normal pick path
    if not ordered and a.side in ("ravi", "noema"):
        # A-509: D64 other-side overdue eligible work before CRITIQUE JOB exit(5)
        # (critique debt must not starve the claim deadline when own side is empty);
        # critique (Hadi 01:30/01:31) still ranks ahead of the idle FALLBACK when
        # no other-side round is eligible.
        try:
            _kind, _eo, os_ages, _cq, _esk = empty_pick_choice(jobs.all_inst(), a.lane, a.side, run_kind=a.run_kind)
        except Exception as e:
            _kind, _eo, _cq, _esk = "none", [], [], []
            print(f"CRITIQUE/OTHER-SIDE scan failed ({e}); FALLBACK proceeds")
        if _kind == "other-side":
            ordered, skipped = _eo, skipped + _esk
            print(f"OTHER-SIDE: nothing pickable on side {a.side}; {len(ordered)} other-side test round(s) "
                  f"unclaimed >= {CLAIM_DEADLINE_MIN}m, top {ordered[0][2]} ({os_ages.get(ordered[0][2])}m) "
                  f"— D64 ranks ahead of critique debt (A-509)")
        elif _kind == "critique":
            print(f"CRITIQUE: own role(s) had nothing pickable; {len(_cq)} test round(s) owe a critique pass this lane may record")
            print(critique_job_text(_cq[0][0], _cq[0][1], a.lane, a.side))
            sys.exit(5)
    if not ordered:
        # IDLE FALLBACK (Hadi 00:13): own role had nothing pickable; take the side's claimable work
        # from another lane role before waking idle (all pick_all rules still bind).
        _fb, fb_roles = idle_fallback_cands(jobs.all_inst(), a.lane, jobs.lane_names(a.lane), a.side)
        if _fb:
            ordered, _fsk = pick_all(_fb, a.side, run_kind=a.run_kind, lane=a.lane, second_copy_ids=_second_ids)
            skipped = skipped + _fsk
            if ordered: print(f"FALLBACK: own role(s) {sorted(jobs.lane_names(a.lane))} had nothing pickable; "
                              f"offering {len(ordered)} claimable from other roles, top {ordered[0][2]} ({fb_roles.get(ordered[0][2])})")
    if not ordered and not os_ages and a.side in ("ravi", "noema"):   # A-509: already scanned above unless that scan failed; production lanes too (Hadi 19:00)
        # CLAIM DEADLINE (Hadi 00:13/00:40): other side's test round unclaimed >= CLAIM_DEADLINE_MIN
        _os, os_ages = other_side_cands(jobs.all_inst(), a.lane, a.side)
        if _os:
            ordered, _osk = pick_all(_os, None, run_kind=a.run_kind, lane=a.lane)
            skipped = skipped + _osk
            if ordered: print(f"OTHER-SIDE: nothing pickable on side {a.side}; {len(ordered)} other-side test round(s) "
                              f"unclaimed >= {CLAIM_DEADLINE_MIN}m, top {ordered[0][2]} ({os_ages.get(ordered[0][2])}m)")
    chosen = review_choice(ordered, a.lane) if ordered else None
    for iid, why in skipped: print(f"SKIPPED {iid}: {why}")
    if a.top:
        for _iid, _why in top_listing(cands, skipped, a.top):   # ENGFIX-1507a: same pickable_state as claim
            _c = next(c for c in cands if c[2] == _iid)
            own_h, typ_h = history.history_flags(_c[4])   # merged from git f0db7419/ba130c6c (r-913): own/redo vs type peers
            print((f"CANDIDATE {_iid} ({_c[4].get('type_id')}, prio {_c[4].get('priority', 50)})" if not _why
                   else f"SKIPPED-TOP {_iid}: {_why}")
                  + (" · OWN HISTORY" if own_h else "") + (" · TYPE HISTORY" if typ_h else ""))
    if not chosen:
        subs = review_instead([fm for _, fm, _ in jobs.all_inst()], a.lane, a.side)   # A-89/C188: other-side only
        print("NONE claimable." + (" Every candidate was skipped (see SKIPPED)." if skipped else "") +
              (f" Review instead (non-maker): {subs[:5]}" if subs else "")); sys.exit(4 if skipped else 3)
    _, _, iid, p, fm, body = chosen
    if fm.get("lifecycle") in ("SUBMITTED", "IN_REVIEW"):
        # A-29 review fallback pick: not a build claim (jobs.claim refuses non-CLAIMABLE and
        # claiming would corrupt the submitted state). Hand the lane agent the review/stamp
        # act directly; the maker (claimed_by) never reviews their own submit.
        _delivs = [d.get("path") for d in fm.get("deliverables") or [] if isinstance(d, dict) and d.get("path")]
        print(f"INJECTED: review({iid}) · type({fm.get('type_id')}@v{fm.get('type_version')})")
        _partner = _re_moc.sub(r"-(ravi|noema)-R", lambda m: "-" + a.side + "-R", iid, count=1) if a.side else ""
        _banner = review_banner(fm, iid, a.side, a.lane)
        print(_banner[0])
        print(f"objective: {fm.get('objective', '')}")
        print(f"deliverables: {_delivs or 'see instance file'}")
        print(f"review_method: {fm.get('review_method', 'rerun every deliverable check')}")
        if _partner and _partner != iid:
            print(f"same-round partner (read side by side; every difference on the same input is a finding): {_partner}")
        _sr = fm.get("side_review") or {}
        print(f"own side chat review: {(_sr.get('by') + ' ' + _sr.get('verdict', '')) if _sr else 'none yet'} (C110 lifecycle {fm.get('lifecycle')})")
        # MAIN-1950r (C194 layer contract, C276/C278): the TLDR worker never stamps a review; it reruns the
        # checks and writes findings into its TLDR. The side-chat agent answering this TLDR (OPS-LANE-RESPOND
        # v13 step 4) closes the cross-review; the engine refuses a worker claim id as reviewer.
        print(f"WORKER: do NOT stamp. Read the deliverables against the type's steps and the pinned input, rerun its "
              f"deliverable checks, and write findings (each with its command) into your TLDR under `picked: {iid} review`. "
              + _banner[1])
        sys.exit(0)
    if not a.claim: print(f"NEXT {iid} ({fm.get('type_id')}, {fm.get('estimated_minutes')}m)"); sys.exit(0)
    def _refuse(c):
        try: skill_for(c[4]); style_for(c[4])
        except Exception as e: return f"SKILL/STYLE: {e} — do not run without the declared craft/examples"
        r = claim_ledger_refusal(c[2], a.worker, reactivated_at=reactivated_at(c[4]), window_s=claim_window_s(c[4]))
        if r: return r
        r, note = fresh_claim_state(c[2], a.worker)
        if note: print(f"WARN {c[2]}: {note}")
        if r: return f"{r} (stale local sync)"
        # ENGFIX2-1528: re-read the local file at claim time -- the same pickable_state rule
        # as listing/pick (critique gate, lifecycle, held_on, claimed_by), never a crash.
        try: _lf, _ = jobs.read(jobs.inst_path(c[2]))
        except (Exception, SystemExit) as e: return f"unreadable at claim: {e}"
        if a.side and side_of(_lf) not in (a.side, "pool", None):
            try:
                _pf, _ = jobs.read(jobs.inst_path(partner_id(c[2], a.side)))
                if str(_pf.get("claimed_by") or "").split("-")[0] == a.lane:
                    return f"maker lane {a.lane} already ran the partner copy {partner_id(c[2], a.side)}: one lane never runs both copies (Ravi-only A/B)"
            except BaseException:
                pass
        return pickable_state(_lf)
    stale = jobcommit_stale()
    if stale:
        healed, hd = heal_stale_jobcommit()
        print(f"HEAL jobcommit: {'OK' if healed else 'FAILED'} - {hd}")
        stale = None if healed else f"{stale}; heal failed: {hd}"
    if stale:
        print(f"CLAIM-COMMIT STALE {iid} by {a.worker}: {stale} — picked none, instance NOT claimed/burned; {EXIT6_ROUTE}"); sys.exit(6)
    def _do_claim(c):
        sk = skill_for(c[4]); st = style_for(c[4])
        return jobs.claim(c[2], a.worker, skill=(sk[0], sk[2]) if sk else None,
                          style=st[2] if st else False)   # D18 skill_sha + D32 style_sha pinned at claim
    chosen, fm, refused = claim_first(ordered, _refuse, _do_claim)
    for _iid, _why in refused: print(f"CLAIM REFUSED {_iid}: {_why} (skipped, trying next candidate)")
    if not chosen: print("NONE claimable: every eligible candidate refused (see CLAIM REFUSED)."); sys.exit(4)
    _, _, iid, p, _fm0, body = chosen
    if iid in os_ages:   # CLAIM DEADLINE: record who ran it and who may never review it
        _pp = jobs.inst_path(iid); _f2, _b2 = jobs.read(_pp)
        _pm = [a.lane]
        try:
            _pf, _ = jobs.read(jobs.inst_path(partner_id(iid, a.side)))
            _pl = str(_pf.get("claimed_by") or "").split("-")[0]
            if _pl and _pl not in _pm: _pm.append(_pl)
        except BaseException: pass
        _f2["run_by_other_side"] = f"{a.side}-{a.lane} Ravi-only second copy (Hadi 2026-12-19 16:42), claimable {os_ages[iid]}m"
        _f2["paired_makers"] = _pm
        jobs.write(_pp, _f2, _b2); fm = _f2
    ok, detail = claim_commit(iid, a.worker, a.side or side_of(fm))   # claimer's side authors the claim (pool: may be the other side's mint)
    if not ok:
        # watchdog1628: record the failed claim in the local ledger BEFORE
        # exit 6. The ledger only ever recorded successes, so on a VM where
        # no claim commit had landed it stayed absent and every builder
        # wake re-picked the same unclaimable instance (ASSET-PLAN-U3-
        # noema-R13, twelve wakes, Execute 1628) while 19 claimable copies
        # waited behind it. Recording makes claim_ledger_refusal skip it
        # for CLAIM_WINDOW_S and first_unrefused fall through to real work;
        # the claim itself is still unlanded and EXIT6_ROUTE still owns it
        # (re-queue the same CLAIM commit, never reactivate). A ledger
        # write failure must not mask the exit-6 refusal.
        try: record_claim(iid, a.worker)
        except Exception as e: print(f"WARN claim ledger record failed for {iid}: {e}")
        print(f"CLAIM-COMMIT FAILED {iid} by {a.worker}: {detail} — do not work this job; {EXIT6_ROUTE}"); sys.exit(6)
    record_claim(iid, a.worker)
    print(f"claim-commit queued CLAIM-{a.worker} for {iid}")
    # mint-on-claim: claim stands first; top-up failure never breaks it (logs only)
    try:
        minted, mlogs, qchanged = mint_on_claim(fm, [f for _, f, _ in jobs.all_inst()])
        for line in mlogs: print(f"MINT-ON-CLAIM {line}")
        if minted:
            jobs.readiness()   # flip fresh mints CLAIMABLE/HELD-chain before committing them
            mok, mdetail = mint_commit(minted, a.worker, a.side or side_of(fm), qchanged)
            print(f"mint-on-claim commit {'queued' if mok else 'FAILED'} MINTONCLAIM-{a.worker}: {mdetail}"
                  + ("" if mok else " — minted files local only, sprint commits them; claim stands"))
    except BaseException as e:
        print(f"MINT-ON-CLAIM failed ({e}); claim stands")
    _inj = inject(fm, body, a.lane)
    if iid in os_ages:
        _inj = _inj.replace("INJECTED: ", f"INJECTED: OTHER-SIDE:{side_of(fm)} {os_ages[iid]}m · ", 1)
    if iid in fb_roles:   # Hadi 00:13 idle fallback: manifest names it so the agent/review can see why
        _inj = _inj.replace("INJECTED: ", f"INJECTED: FALLBACK:{fb_roles[iid]} · ", 1)
    print(_inj if a.inline else claim_receipt(iid, a.worker, _inj))


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]: selftest()
    elif sys.argv[1:] == ["--idle-audit"]:
        os.chdir(os.path.abspath(os.path.join(HERE, "..", "..", "..")))
        _cf = _load_role_map()
        for _ln in idle_audit(list(jobs.all_inst()), _cf): print(_ln)
    elif sys.argv[1:2] == ["--promote"] and len(sys.argv) == 3:
        _ok, _det = atomic_promote(sys.argv[2]); print(_det); sys.exit(0 if _ok else 1)
    else: main()
