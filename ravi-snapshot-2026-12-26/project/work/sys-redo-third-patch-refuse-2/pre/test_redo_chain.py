"""SYS-REDO-CHAIN-CAP/-2/-3 + SYS-REDO-CHAIN-REVIEW-TYPE +
SYS-REDO-THIRD-PATCH-REFUSE proof:
redo-chain cap guard (redo_chain.py), shared by
drift_check.r_redo_chain and jobsdb.update registration + launch
refusal.

Mechanical enumeration over the stated boundary: chain lengths 0-6 x
verdict spellings (shortcut / shortcut (superseded) / wrong / mixed /
right way / none) x decision shapes, registration boundary at 1
rejected round (allowed) and 2 (third patch refused unless the entry
itself carries rescope/redesign decision; a decision on an older round
does not lift it) for every id
spelling the grouping recognises (bare, -1, -2..-6; -04/-100 are names),
review-of-another classification (type build/review/research/ops/
None/composite x id REV-prefix/bare/-N x reviews absent/other-base/
own-base x shortcut count 1/2/3/4 x decision-on-old-round
absent/present, asserting
registration cap refusal == launch cap refusal == drift capped in
every cell, with build+review cells the cap lets through refused
by the closed type vocabulary instead, SYS-REDO-CHAIN-CLAIM-ENUM;
SYS-REDO-CHAIN-REVIEW-TYPE-2: reviews entry shapes x target
existence x type spellings, exemption implies jobsdb verdict copy,
launch-edit relabel known-bads), status transitions (all 7 jobsdb
STATUSES before x
running/code-done after) at counts 1/2/3 with/without entry decision,
round {1,2,3,4} x decision {present,absent,empty} x transition
{register,launch} at two rejected rounds, right-way
closure, and the live register shape.
Run: python3 test_redo_chain.py"""
import copy, itertools, json, os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import redo_chain as R
import jobsdb
import drift_check as D

ok = True
def chk(c, msg):
    global ok
    print(('PASS ' if c else 'FAIL ') + msg)
    ok &= bool(c)

NOTE = "Ravi 05:50: claim re-scoped to the enumerated class; round 4 approved"


def chain(base="X", verdicts=(), **kw):
    out = []
    for i, v in enumerate(verdicts, 1):
        j = {"id": base if i == 1 else f"{base}-{i}", "type": "build",
             "status": "superseded"}
        if v is not None:
            j["method_verdict"] = v
        j.update(kw.get(f"j{i}", {}))
        out.append(j)
    return out


# --- enumeration: lengths 0-6 x verdict spellings ---
SPELLINGS = {"shortcut": True, "shortcut (superseded)": True, "wrong": True,
             "mixed: 1 right way, 1 shortcut": False, "right way": False,
             "right": False, None: False}
bad = []
for n, (spelling, counts) in itertools.product(range(7), SPELLINGS.items()):
    jobs = chain(verdicts=[spelling] * n)
    capped = bool(R.capped_chains(jobs))
    # all-right-way chain is also closed; either way it must not cap
    want = counts and n >= 2
    if capped != want:
        bad.append((n, spelling, capped, want))
chk(not bad, f"enumeration: lengths 0-6 x {len(SPELLINGS)} spellings cap iff >=2 shortcut {bad}")

# mixed spellings in one chain: only shortcut-bucket verdicts count
chk(not R.capped_chains(chain(verdicts=["shortcut", "mixed: 2 shortcut"])),
    "1 shortcut + 1 mixed summary does not cap")
chk(R.capped_chains(chain(verdicts=["shortcut", "mixed: 2 shortcut", "shortcut"])),
    "2 shortcut + 1 mixed summary caps (mixed itself not counted)")
chk(R.capped_chains(chain(verdicts=["shortcut", "shortcut (superseded)", "wrong"])),
    "shortcut + shortcut (superseded) + wrong caps")

# --- boundary: 1 rejected round never fires, 2 fires exactly once ---
def drift(jobs):
    return D.r_redo_chain({"reg": {"jobs": jobs}})

chk(drift(chain(verdicts=["shortcut"] * 1)) == [], "boundary: 1 shortcut, no finding")
f = drift(chain(verdicts=["shortcut"] * 2))
chk(len(f) == 1 and f[0]["rule"] == "REDOCHAIN" and f[0].get("subject") == "X"
    and "DO NOW:" in f[0]["order"] and "Done when" in f[0]["order"]
    and "rescope_decision" in f[0]["order"],
    "boundary: 2 shortcuts, exactly one REDOCHAIN finding, subject=base, binding order")
chk(D.finding_key(f[0]) == "REDOCHAIN:X", "finding key stable: REDOCHAIN:X")

# --- re-scope note shapes ---
for label, note, want_capped in [
        ("valid string on latest round", NOTE, False),
        ("valid dict decision", {"decision": NOTE}, False),
        ("valid dict text", {"text": NOTE}, False),
        ("dict short decision, valid text", {"decision": "ok", "text": NOTE}, False),
        ("dict valid decision, short text", {"decision": NOTE, "text": "ok"}, False),
        ("dict both short", {"decision": "ok", "text": "go"}, True),
        ("short string", "ok go", True),
        ("empty dict", {}, True),
        ("non-string", 42, True)]:
    jobs = chain(verdicts=["shortcut"] * 3, j3={"rescope_decision": note})
    chk(bool(R.capped_chains(jobs)) == want_capped, f"note shape: {label} capped={want_capped}")
chk(R.capped_chains(chain(verdicts=["shortcut"] * 3, j1={"rescope_decision": NOTE})),
    "decision only on round 1 of 3: stale, still capped")
chk(not R.capped_chains(chain(verdicts=["shortcut"] * 2,
                              j2={"redesign_decision": {"removed_cause": NOTE}})),
    "redesign_decision dict removed_cause on latest: not capped")
for label, extra in [("redesign_of pointer only", {"redesign_of": "X-2"}),
                     ("rescope_note only", {"rescope_note": NOTE}),
                     ("proposed_rescope only", {"proposed_rescope": NOTE}),
                     ("rescope_needed only", {"rescope_needed": True}),
                     ("empty redesign_decision", {"redesign_decision": ""})]:
    chk(R.capped_chains(chain(verdicts=["shortcut"] * 2, j2=extra)),
        f"{label}: not a decision, capped")

# --- right-way closure: history never fires ---
closed = chain(verdicts=["shortcut"] * 5 + ["right way"])
closed[-1]["status"] = "done"
chk(drift(closed) == [], "chain closed right-way at round 6 (WIP-STAGES-LIVE shape): no finding")
chk(drift(chain(verdicts=["shortcut"] * 2 + [None])) != [],
    "2 shortcuts + unreviewed round 3 already registered: still fires")

# --- a review OF another job never counts (copied verdicts would
# double-count); a review-typed job redoing itself counts in full ---
reviews = [{"id": f"REV-X{'' if i == 1 else f'-{i}'}", "type": "review",
            "status": "done", "method_verdict": "shortcut",
            "reviews": [f"X{'' if i == 1 else f'-{i}'}"],
            "verdict_copy": {"by": f"REV-X{'' if i == 1 else f'-{i}'}",
                             "value": "shortcut"}} for i in (1, 2, 3)]
chk(not R.capped_chains(chain(verdicts=["shortcut", None, None]) + reviews),
    "REV-X/-2/-3 copied shortcut verdicts do not count toward X chain")
chk([f["subject"] for f in drift(chain(verdicts=["shortcut"] * 2) + reviews)] == ["X"],
    "2 shortcuts on X + REV-X copies: exactly one finding, subject X (no double count)")
# Known-bad (SYS-REDO-CHAIN-REVIEW-TYPE): INV-U2-RECHECK live shape --
# type review, no reviews field, shortcut rounds 1-4. Old code:
# capped_chains {} and chains {} (is_review excluded every review).
inv = [{"id": "INV-U2-RECHECK" if i == 1 else f"INV-U2-RECHECK-{i}",
        "type": "review", "status": "superseded",
        "method_verdict": "shortcut"} for i in (1, 2, 3, 4)]
chk(R.capped_chains(inv)["INV-U2-RECHECK"]["n_shortcut"] == 4
    and [f["subject"] for f in drift(inv)] == ["INV-U2-RECHECK"],
    "known-bad INV-U2-RECHECK shape (type review, no reviews): capped, drift fires")

# --- suffix shapes: names, not rounds ---
for jid, want in [("X", ("X", 1)), ("X-2", ("X", 2)), ("X-99", ("X", 99)),
                  ("OPS-RULES-0155", ("OPS-RULES-0155", 1)),
                  ("U1-ARC-123", ("U1-ARC-123", 1)), ("X-0", ("X-0", 1))]:
    chk(R.split_id(jid) == want, f"split_id {jid} -> {want}")

# --- registration guard through jobsdb.update on a temp register ---
# Entry gate (SYS-REGISTER-CLAIMPROOF-AT-ENTRY): jobsdb.update now refuses
# a job entering a not-finished status without a complete claim_proof or
# entering running without a worker. These fixtures test the redo-chain
# cap only, so every unfinished fixture job is given a complete single
# claim_proof and a worker after the mutation; the cap runs first and its
# refusals are unchanged. The entry gate has its own probes.
# Same fixture duty for the gates that landed after this test
# (SYS-REDO-CHAIN-CLAIM-ENUM, Dec 26 2026): the long-job split-reason
# gate refuses registering/launching with no est_min, and the
# code-done review-entry gate (which runs BEFORE the cap) refuses a
# build/research job entering code-done with no scheduled/running
# review naming it. Fixtures therefore carry est_min and, on entering
# code-done, a scheduled fixture review naming the job, so the cap is
# the gate that refuses capped cells and allowed cells really pass.
# Those gates have their own probes; nothing here weakens them.
_FIXTURE_CP = {"scope": "single", "boundary": "redo-chain fixture only; out of scope: everything else",
               "reference": "redo-chain fixture reference", "known_bad": "redo-chain fixture known bad",
               "live_shape": "redo-chain fixture live shape"}
def _entry_ready(mutate):
    def fn(d):
        before = {j.get("id"): j.get("status")
                  for j in d.get("jobs", []) if isinstance(j, dict)}
        out = mutate(d)
        d = out if out is not None else d
        for j in d.get("jobs", []):
            if j.get("status") in jobsdb.ENTRY_STATUSES:
                j.setdefault("claim_proof", dict(_FIXTURE_CP))
                if j.get("status") == "running":
                    j.setdefault("worker", "fixture")
            if j.get("status") not in ("done", "superseded"):
                # long-job split-reason gate: no est_min refuses
                # registering/launching before validate() is reached
                j.setdefault("est_min", 5)
            if j.get("status") in ("code-done", "done"):
                # code-done evidence gate (SYS-ARCHIVE-SKILL-GAP-SOURCE)
                j.setdefault("code_done", {"derived": [],
                             "derived_none": "fixture, no numbers",
                             "hostile": [], "hostile_na": "fixture, no check"})
                # prose/census evidence gates (SYS-PROSE-COUNT-DRIFT,
                # SYS-CENSUS-NEARMISS-UNNAMED): fixture carries none
                j.setdefault("prose_count_evidence",
                             {"claim": "none", "reason": "fixture, no prose"})
                j.setdefault("census_evidence",
                             {"claim": "none", "reason": "fixture, no census"})
            if j.get("status") in jobsdb.STARTED_KIND_STATUSES \
                    and before.get(j.get("id")) != j.get("status"):
                # started/kind gate (SYS-STARTED-KIND-AT-LAUNCH): stamp
                # only the job this edit moves into a gated status;
                # stamping every live legacy row would reclassify it
                j.setdefault("started_at", "2026-12-25T01:00:00-05:00")
                j.setdefault("kind", "video")
        # code-done review-entry gate runs before the cap: a build/
        # research job entering code-done needs a scheduled/running
        # review naming it (or a recorded verdict). Register that
        # fixture review in the same edit, as a real builder must.
        jobs = d.get("jobs", [])
        for j in list(jobs):
            if j.get("status") != "code-done" \
                    or before.get(j.get("id")) == "code-done":
                continue
            toks = str(j.get("type") or "").split("+")
            if not any(t in jobsdb.CODE_DONE_REVIEW_TYPES for t in toks):
                continue
            if j.get("method_verdict"):
                continue
            if any(x.get("type") == "review"
                   and x.get("status") in ("scheduled", "running")
                   and isinstance(x.get("reviews"), list)
                   and j.get("id") in x["reviews"] for x in jobs):
                continue
            rid = f"REV-FIXTURE-{j.get('id')}"
            if rid not in {x.get("id") for x in jobs}:
                jobs.append({"id": rid, "type": "review",
                             "status": "scheduled",
                             "reviews": [j.get("id")],
                             "claim_proof": dict(_FIXTURE_CP),
                             "est_min": 5})
        return d
    return fn

def attempt(jobs, mutate):
    mutate = _entry_ready(mutate)
    fd, path = tempfile.mkstemp(suffix=".json")
    with os.fdopen(fd, "w") as fh:
        json.dump({"requests": [], "jobs": copy.deepcopy(jobs)}, fh)
    before = open(path).read()
    try:
        jobsdb.update(mutate, path=path)
        return True, open(path).read() != before
    except ValueError as e:
        return False, ("redo chain cap" in str(e) and open(path).read() == before)
    finally:
        os.unlink(path)
        if os.path.exists(path + ".lock"):
            os.unlink(path + ".lock")

def attempt2(jobs, mutate):
    """(allowed, cap_refused, refusal_message): cap_refused is True
    only when the redo-chain cap itself refused and the file is
    unchanged. Other gates (type vocabulary, est_min, ...) refusing
    is a different fact from the cap refusing, and the claim
    enumeration below must not conflate them
    (SYS-REDO-CHAIN-CLAIM-ENUM)."""
    mutate = _entry_ready(mutate)
    fd, path = tempfile.mkstemp(suffix=".json")
    with os.fdopen(fd, "w") as fh:
        json.dump({"requests": [], "jobs": copy.deepcopy(jobs)}, fh)
    before = open(path).read()
    try:
        jobsdb.update(mutate, path=path)
        return True, False, ""
    except ValueError as e:
        return False, ("redo chain cap" in str(e)
                       and open(path).read() == before), str(e)
    finally:
        os.unlink(path)
        if os.path.exists(path + ".lock"):
            os.unlink(path + ".lock")

def add(jid, **kw):
    def fn(d):
        j = {"id": jid, "type": "build", "status": "scheduled"}
        j.update(kw)
        d["jobs"].append(j)
    return fn

one = chain(verdicts=["shortcut"] * 1)
chk(attempt(one, add("X-2")) == (True, True), "register -2 after 1 shortcut: allowed")
chk(attempt(chain(verdicts=["shortcut", "right way"]), add("X-3"))[0],
    "register -3 after 1 shortcut + 1 right way: allowed (not two rejections)")
chk(attempt(chain(verdicts=["right way", "right way"]), add("X-3"))[0],
    "register -3 after 2 right ways: allowed")
two = chain(verdicts=["shortcut"] * 2)
chk(attempt(two, add("X-3")) == (False, True),
    "known-bad: register -3 third patch after 2 shortcuts, no decision: refused, file unchanged")
chk(attempt(two, add("X-3", rescope_decision=NOTE))[0],
    "register -3 with rescope_decision on the entry: allowed")
chk(attempt(two, add("X-3", redesign_decision=NOTE))[0],
    "register -3 with redesign_decision on the entry: allowed")
chk(attempt(two, add("X-3", redesign_decision={"removed_cause": NOTE}))[0],
    "register -3 with redesign removed_cause dict on the entry: allowed")
for label, kw in [("empty decision", {"rescope_decision": ""}),
                  ("short decision", {"redesign_decision": "ok"}),
                  ("non-string decision", {"rescope_decision": 42}),
                  ("redesign_of pointer only", {"redesign_of": "X-2"}),
                  ("rescope_note only", {"rescope_note": NOTE})]:
    chk(attempt(two, add("X-3", **kw)) == (False, True),
        f"register -3 with {label}: refused, file unchanged")
three = chain(verdicts=["shortcut"] * 3)
chk(attempt(three, add("X-4")) == (False, True),
    "register -4 after 3 shortcuts, no note: refused, file unchanged")
chk(attempt(three, add("X-4", rescope_decision=NOTE))[0],
    "register -4 with rescope_decision on the new job: allowed")
def add_with_note_on_old(d):
    d["jobs"][2]["rescope_decision"] = NOTE
    d["jobs"].append({"id": "X-4", "type": "build", "status": "scheduled"})
chk(attempt(three, add_with_note_on_old) == (False, True),
    "register -4 with note only on round 3: refused (decision must ride the entry)")
chk(attempt(three, add("X-4", rescope_decision="ok")) == (False, True),
    "register -4 with a token note: refused")
def verdict_and_redo(d):
    d["jobs"][1]["method_verdict"] = "shortcut"
    d["jobs"].append({"id": "X-3", "type": "build", "status": "scheduled"})
chk(attempt(chain(verdicts=["shortcut", None]), verdict_and_redo) == (False, True),
    "2nd verdict + third patch in one edit: refused (no slip-past)")
def touch_existing(d):
    d["jobs"][2]["status"] = "done"
_touch = attempt2(three, touch_existing)
chk(_touch[0], f"updating an existing capped-chain job: allowed (history) {_touch[2]}")
chk(attempt(three, add("REV-X-4", type="review"))[0],
    "registering the review of a capped chain: allowed")
chk(attempt(closed, add("X-7")) == (False, True),
    "registering a new round after right-way closure of a 5-shortcut chain: refused without note")
chk(attempt(two, add("Y-2"))[0], "registering an unrelated redo: allowed")

# --- defect 1: refusal by chain grouping at ANY round (-1, bare base) ---
# Suffix-only chain X-2/-3/-4 (no bare X, no X-1 yet): every spelling the
# grouping recognises joins chain X and must refuse at 3 shortcuts.
def suffix_chain(n_shortcut, note=False):
    out = []
    for i in range(2, 2 + n_shortcut):
        j = {"id": f"X-{i}", "type": "build", "status": "superseded",
             "method_verdict": "shortcut"}
        out.append(j)
    if note:
        out[0]["rescope_decision"] = NOTE
    return out

for jid in ("X", "X-1", "X-5", "X-6"):
    chk(attempt(suffix_chain(2), add(jid)) == (False, True),
        f"defect 1: register {jid} into 2-shortcut suffix-only chain: refused, file unchanged")
    chk(attempt(suffix_chain(1), add(jid))[0],
        f"defect 1 boundary: register {jid} into 1-shortcut suffix-only chain: allowed")
    chk(attempt(suffix_chain(2, note=True), add(jid)) == (False, True),
        f"defect 1: register {jid} into 2-shortcut chain, note only on old round: refused")
    chk(attempt(suffix_chain(2), add(jid, rescope_decision=NOTE))[0],
        f"defect 1: register {jid} into 2-shortcut chain with entry decision: allowed")
for jid in ("X-04", "X-100"):
    chk(attempt(suffix_chain(2), add(jid))[0],
        f"name suffix {jid} is its own chain (stated boundary): allowed")

# --- one review-of-another classification everywhere ---
# (label, chain base, type, reviews, exempt) — drift and guard agree.
# Type "review" alone does NOT exempt (SYS-REDO-CHAIN-REVIEW-TYPE);
# REV-<base> does; exact review naming another base does; naming its
# own base never does; a composite type does its own work.
for label, base, typ, rev, exempt in [
        ("build, no prefix, no reviews", "X", "build", None, False),
        ("type review only, no reviews (INV shape)", "Q", "review", None, False),
        ("prefix only (mis-typed build)", "REV-X", "build", None, True),
        ("both prefix and type", "REV-Y", "review", None, True),
        ("review naming other base", "Q", "review", ["OTHER"], True),
        ("review naming own base", "Q", "review", ["Q"], False),
        ("review naming own sibling round", "Q", "review", ["Q-2"], False),
        ("review naming other + own", "Q", "review", ["OTHER", "Q-3"], False),
        ("build naming other base (evasion spelling)", "Q", "build", ["OTHER"], False),
        ("composite build+review naming other", "Q", "build+review", ["OTHER"], False),
        ("composite review+build naming other", "Q", "review+build", ["OTHER"], False),
        ("REV- naming its target base", "REV-X", "review", ["X"], True),
        ("REV- naming its own REV base", "REV-X", "review", ["REV-X"], False),
        ("REV- naming other + own REV base", "REV-X", "review", ["X", "REV-X-2"], False)]:
    # OTHER exists in the register: -2 requires every named target
    # to exist, so an other-base reviews field names a real job.
    jobs = [{"id": "OTHER", "type": "build", "status": "done"}]
    if base.startswith("REV-"):
        jobs.append({"id": base[4:], "type": "build", "status": "done"})
    for i in (1, 2, 3):
        j = {"id": base if i == 1 else f"{base}-{i}", "type": typ,
             "status": "superseded", "method_verdict": "shortcut"}
        if rev is not None:
            j["reviews"] = rev
        jobs.append(j)
    chk(bool(R.capped_chains(jobs)) == (not exempt) and bool(drift(jobs)) == (not exempt),
        f"review-of-another drift: {label} caps={not exempt}")
    kw = {"type": typ}
    if rev is not None:
        kw["reviews"] = rev
    chk(attempt(jobs, add(f"{base}-4", **kw))[0] == exempt,
        f"review-of-another guard: register {base}-4 ({label}) allowed={exempt}")
chk(attempt(three, add("REV-X-4", type="build"))[0],
    "registering mis-typed REV-X-4 review of a capped chain: allowed")
chk(attempt(three, add("Q-4", type="review", reviews=["X"]))[0],
    "registering a review of another job (Q-4 reviews X): allowed")
chk(attempt(inv[:3], add("INV-U2-RECHECK-4", type="review")) == (False, True),
    "known-bad: registering INV-U2-RECHECK-4 after 3 review-typed shortcuts: refused")
chk(attempt(inv[:3], add("INV-U2-RECHECK-4", type="review",
                         rescope_decision=NOTE))[0],
    "INV shape with rescope_decision: registration allowed (note lifts)")

# --- claim enumeration: type x id x reviews x count x note ---
# Registration cap refusal == launch cap refusal == drift capped,
# every cell. Expected exemption restated from the spec, not read
# from redo_chain: exempt iff reviews does not name the own base AND
# (REV- prefix OR exact type review naming another base).
# SYS-REDO-CHAIN-CLAIM-ENUM (Dec 26 2026): the build+review REV-
# cells disagreed under the old wording (registration/launch
# refused, drift not capped, want allowed). Decision, at the
# source: build+review must NOT register/launch -- exactly one type
# per job (worker_ops), jobsdb.TYPES is a closed vocabulary with
# only the live research+build composite grandfathered, and
# verdict copying copies nothing for build+review, so it can never
# be a review of another job by mechanism. Drift must NOT cap it
# either: a REV- id is exempt whatever its type field says, or
# copied verdicts double-count. So the cap predicate agrees at
# every enforcement point (cap does not refuse, drift does not
# cap); the registration/launch refusal in those cells is the type
# vocabulary in validate(), a different gate, named as such below.
# The enumeration therefore asserts CAP refusal, not any refusal,
# and separately asserts the vocabulary refusal for build+review
# cells the cap lets through.
def _cell_jobs(id_shape, typ, rev_shape, n, note, with_next):
    # chain ids by shape; base is what split_id groups under
    if id_shape == "REV-":
        ids = ["REV-X"] + [f"REV-X-{i}" for i in range(2, n + 2)]
        base = "REV-X"
    elif id_shape == "-N":
        ids = [f"X-{i}" for i in range(2, n + 3)]
        base = "X"
    else:  # bare
        ids = ["X"] + [f"X-{i}" for i in range(2, n + 2)]
        base = "X"
    jobs = [{"id": "OTHER", "type": "build", "status": "done"}]
    for k, jid in enumerate(ids[:n]):
        j = {"id": jid, "status": "superseded", "method_verdict": "shortcut"}
        if typ is not None:
            j["type"] = typ
        if rev_shape == "other":
            j["reviews"] = ["OTHER"]
        elif rev_shape == "own":
            j["reviews"] = [base]
        jobs.append(j)
    if note and len(jobs) > 1:
        jobs[1]["rescope_decision"] = NOTE
    nxt = {"id": ids[n], "status": "scheduled"}
    if typ is not None:
        nxt["type"] = typ
    if rev_shape == "other":
        nxt["reviews"] = ["OTHER"]
    elif rev_shape == "own":
        nxt["reviews"] = [base]
    if with_next:
        jobs.append(nxt)
    return jobs, nxt

bad = []
cells = 0
for typ, id_shape, rev_shape, n, note in itertools.product(
        ("build", "review", "research", "ops", None, "build+review"),
        ("REV-", "bare", "-N"), ("absent", "other", "own"),
        (1, 2, 3, 4), (False, True)):
    cells += 1
    exempt = rev_shape != "own" and (
        id_shape == "REV-" or (typ == "review" and rev_shape == "other"))
    # note sits on an OLD round in these cells: it never lifts the
    # entry gate (SYS-REDO-THIRD-PATCH-REFUSE), and drift caps on the
    # latest round carrying no decision.
    want = n >= 2 and not exempt
    jobs, nxt = _cell_jobs(id_shape, typ, rev_shape, n, note, with_next=False)
    def _add_next(d, nxt=nxt):
        d["jobs"].append(copy.deepcopy(nxt))
    reg_allowed, reg_cap, reg_msg = attempt2(jobs, _add_next)
    jobs2, nxt2 = _cell_jobs(id_shape, typ, rev_shape, n, note, with_next=True)
    def _launch(d, jid=nxt2["id"]):
        for j in d["jobs"]:
            if j["id"] == jid:
                j["status"] = "running"
    launch_allowed, launch_cap, launch_msg = attempt2(jobs2, _launch)
    drift_capped = bool(drift(jobs2))
    if not (reg_cap == launch_cap == drift_capped == want):
        bad.append((typ, id_shape, rev_shape, n, note,
                    reg_cap, launch_cap, drift_capped, want))
    # A cell the cap lets through really registers/launches, except
    # build+review: outside the closed type vocabulary, so validate()
    # refuses it by name at both points (never the cap, never drift).
    if not want:
        if typ == "build+review":
            if reg_allowed or launch_allowed \
                    or "not in" not in reg_msg or "not in" not in launch_msg:
                bad.append((typ, id_shape, rev_shape, n, note,
                            "vocab", reg_msg, launch_msg, want))
        elif not (reg_allowed and launch_allowed):
            bad.append((typ, id_shape, rev_shape, n, note,
                        "allowed", reg_msg, launch_msg, want))
chk(not bad, f"claim enumeration: {cells} cells type x id x reviews x "
             f"count 1/2/3/4 x old-round note, registration cap == launch cap == "
             f"drift capped, build+review refused by type vocabulary "
             f"only {bad[:6]}")

# Malformed / alternate reviews + type spellings (SYS-REDO-CHAIN-
# REVIEW-TYPE-2): exemption is tied to the verdict-copy mechanism.
# OTHER and OTHER-3 exist in the register context; NOPE does not.
# Exact type "review" only (jobsdb copies for no other spelling);
# list entries well-formed exactly as written, none dropped; every
# named target exists on a different base.
CTX = [{"id": "OTHER", "type": "build", "status": "done"},
       {"id": "OTHER-3", "type": "build", "status": "done"}]
for label, j, exempt in [
        ("reviews comma string other", {"id": "Q", "type": "review", "reviews": "OTHER"}, True),
        ("reviews comma string padded (copy strips)", {"id": "Q", "type": "review", "reviews": " OTHER "}, True),
        ("reviews comma string other+own", {"id": "Q", "type": "review", "reviews": "OTHER,Q"}, False),
        ("reviews comma string nonexistent", {"id": "Q", "type": "review", "reviews": "NOPE"}, False),
        ("reviews empty list", {"id": "Q", "type": "review", "reviews": []}, False),
        ("reviews empty string", {"id": "Q", "type": "review", "reviews": ""}, False),
        ("reviews int", {"id": "Q", "type": "review", "reviews": 42}, False),
        ("reviews bool", {"id": "Q", "type": "review", "reviews": True}, False),
        ("reviews dict", {"id": "Q", "type": "review", "reviews": {"OTHER": 1}}, False),
        ("reviews non-string entries only", {"id": "Q", "type": "review", "reviews": [42, None]}, False),
        ("reviews mixed malformed [OTHER,42,None]", {"id": "Q", "type": "review", "reviews": ["OTHER", 42, None]}, False),
        ("reviews whitespace target", {"id": "Q", "type": "review", "reviews": [" OTHER "]}, False),
        ("reviews nonexistent target NOPE", {"id": "Q", "type": "review", "reviews": ["NOPE"]}, False),
        ("reviews existent + nonexistent", {"id": "Q", "type": "review", "reviews": ["OTHER", "NOPE"]}, False),
        ("reviews duplicate existent", {"id": "Q", "type": "review", "reviews": ["OTHER", "OTHER"]}, True),
        ("reviews tuple existent", {"id": "Q", "type": "review", "reviews": ("OTHER",)}, True),
        ("reviews other round of other base", {"id": "Q", "type": "review", "reviews": ["OTHER-3"]}, True),
        ("type list [review] naming other", {"id": "Q", "type": ["review"], "reviews": ["OTHER"]}, False),
        ("type Review capitalised naming other", {"id": "Q", "type": "Review", "reviews": ["OTHER"]}, False),
        ("type review+review naming other", {"id": "Q", "type": "review+review", "reviews": ["OTHER"]}, False),
        ("type padded review naming other", {"id": "Q", "type": " review", "reviews": ["OTHER"]}, False),
        ("type int naming other", {"id": "Q", "type": 42, "reviews": ["OTHER"]}, False),
        ("lowercase rev- prefix", {"id": "rev-x", "type": "review"}, False),
        ("REV- alone, no reviews field", {"id": "REV-", "type": "build"}, True),
        ("REV- reviews existent other", {"id": "REV-Q", "type": "review", "reviews": ["OTHER"]}, True),
        ("REV- reviews nonexistent NOPE", {"id": "REV-Q", "type": "review", "reviews": ["NOPE"]}, False),
        ("REV- reviews mixed malformed", {"id": "REV-Q", "type": "review", "reviews": ["OTHER", 42]}, False),
        ("REV- reviews whitespace target", {"id": "REV-Q", "type": "review", "reviews": [" OTHER "]}, False),
        ("REV- reviews empty list", {"id": "REV-Q", "type": "review", "reviews": []}, False)]:
    chk(R.is_review_of_other(j, CTX + [j]) == exempt, f"spelling: {label} exempt={exempt}")
chk(not R.is_review_of_other({"id": "Q", "type": "review", "reviews": ["OTHER"]}),
    "spelling: no register threaded in, existence unprovable, no exemption")

# Exemption implies verdict copy: enumerate type spellings x reviews
# shapes; whenever the predicate exempts a non-REV job, jobsdb
# _copy_review_verdicts must land its verdict on every named target.
bad = []
for typ, rev in itertools.product(
        ("review", ["review"], "Review", "review+review", "build+review",
         "build", None, 42),
        (["OTHER"], "OTHER", " OTHER ", [" OTHER "], ["OTHER", 42],
         ["NOPE"], ["OTHER", "NOPE"], [], "", ["OTHER", "OTHER"])):
    j = {"id": "Q", "reviews": rev, "method_verdict": "shortcut"}
    if typ is not None:
        j["type"] = typ
    exempt = R.is_review_of_other(j, CTX + [j])
    d = {"jobs": copy.deepcopy(CTX) + [copy.deepcopy(j)]}
    jobsdb._copy_review_verdicts(d)
    copied = d["jobs"][0].get("method_verdict") == "shortcut" \
        and d["jobs"][0].get("reviewed_by") == "Q"
    if exempt and not copied:
        bad.append((typ, rev))
chk(not bad, f"copy agreement: exemption implies verdict copy on every "
             f"type x reviews shape {bad}")

# Known-bads at the enforcement points (REV-SYS-REDO-CHAIN-REVIEW-
# TYPE probe): Q chain 3 shortcuts, Q-4 pre-registered; adding a
# no-copy reviews field / non-exact type in the launch edit must not
# let it launch. OTHER exists; NOPE does not.
def q_chain(next_kw):
    jobs = [{"id": "OTHER", "type": "build", "status": "done"}]
    for i in (1, 2, 3):
        jobs.append({"id": "Q" if i == 1 else f"Q-{i}", "type": "review",
                     "status": "superseded", "method_verdict": "shortcut"})
    nxt = {"id": "Q-4", "type": "review", "status": "scheduled"}
    nxt.update(next_kw)
    jobs.append(nxt)
    return jobs

def launch_q4(**edit):
    def fn(d):
        for j in d["jobs"]:
            if j["id"] == "Q-4":
                j.update(edit)
                j["status"] = "running"
    return fn

for label, edit in [
        ("reviews=[NOPE] in launch edit", {"reviews": ["NOPE"]}),
        ("reviews=[OTHER,42] in launch edit", {"reviews": ["OTHER", 42]}),
        ("reviews=[ OTHER ] in launch edit", {"reviews": [" OTHER "]}),
        ("type [review] + reviews=[OTHER] in launch edit",
         {"type": ["review"], "reviews": ["OTHER"]}),
        ("type Review + reviews=[OTHER] in launch edit",
         {"type": "Review", "reviews": ["OTHER"]}),
        ("type review+review + reviews=[OTHER] in launch edit",
         {"type": "review+review", "reviews": ["OTHER"]})]:
    chk(attempt(q_chain({}), launch_q4(**edit)) == (False, True),
        f"known-bad launch: {label} refused, file unchanged")
chk(attempt(q_chain({}), launch_q4(reviews=["OTHER"]))[0],
    "positive launch: Q-4 exact review of existent OTHER allowed")
chk(attempt(q_chain({})[:-1],
            add("Q-4", type="review", reviews=["NOPE"])) == (False, True),
    "known-bad registration: Q-4 reviews=[NOPE] refused, file unchanged")
def relabel_nope(d):
    for j in d["jobs"]:
        if j["id"].startswith("Q"):
            j["reviews"] = ["NOPE"]
    d["jobs"].append({"id": "Q-4", "type": "review", "status": "scheduled"})
chk(attempt(q_chain({})[:-1], relabel_nope) == (False, True),
    "known-bad registration: relabelling rounds 1-3 reviews=[NOPE] + Q-4 refused")
chk([f["subject"] for f in drift(q_chain({"reviews": ["NOPE"]}))] == ["Q"],
    "known-bad drift: Q chain with Q-4 reviews=[NOPE] still caps, subject Q")

# --- defect 3 (completed -3): launch from any prev status but
# running/code-done -> running/code-done; all 7 STATUSES enumerated ---
def launch_jobs(n_shortcut, before_status, note=False):
    # X-4 pre-registered; first n_shortcut of X/-2/-3 carry shortcut.
    jobs = chain(verdicts=["shortcut"] * n_shortcut + [None] * (3 - n_shortcut))
    j4 = {"id": "X-4", "type": "build", "status": before_status}
    if before_status == "held":
        # held gate: one reason naming the live blocker, >= 12 chars
        j4["hold"] = "test hold: waiting on the fixture blocker"
    if note:
        j4["rescope_decision"] = NOTE
    jobs.append(j4)
    return jobs

def set_status(jid, status):
    def fn(d):
        for j in d["jobs"]:
            if j["id"] == jid:
                j["status"] = status
    return fn

chk(len(jobsdb.STATUSES) == 7, f"jobsdb STATUSES has 7 statuses {jobsdb.STATUSES}")
bad = []
for before_status, after_status, n, note in itertools.product(
        jobsdb.STATUSES, ("running", "code-done"), (1, 2, 3), (False, True)):
    allowed, _cap, _msg = attempt2(launch_jobs(n, before_status, note),
                                 set_status("X-4", after_status))
    unchanged = True
    want = not (before_status not in ("running", "code-done")
                and n >= 2 and not note)
    if allowed != want or (not allowed and not unchanged):
        bad.append((before_status, after_status, n, note, allowed, want, _msg))
chk(not bad, f"defect 3 enumeration: all 7 prev statuses x running/code-done "
             f"x counts 1/2/3 x entry decision {bad}")
# The two-step evasion REV-SYS-REDO-CHAIN-CAP-2 probed: parking in
# waiting_blender_admission is not a launch, admission from it is.
chk(attempt(launch_jobs(2, "scheduled"),
            set_status("X-4", "waiting_blender_admission"))[0],
    "defect 3: scheduled -> waiting_blender_admission in capped chain: allowed (not a launch)")
chk(attempt(launch_jobs(2, "waiting_blender_admission"),
            set_status("X-4", "running")) == (False, True),
    "defect 3: waiting_blender_admission -> running in capped chain: refused, file unchanged")
chk(attempt(launch_jobs(2, "scheduled"), set_status("X-4", "done"))[0],
    "defect 3 boundary: scheduled -> done in capped chain: allowed (not a launch)")
def verdict_and_launch(d):
    d["jobs"][1]["method_verdict"] = "shortcut"
    d["jobs"][3]["status"] = "running"
chk(attempt(launch_jobs(1, "scheduled"), verdict_and_launch) == (False, True),
    "defect 3: 2nd verdict + launch in one edit: refused (no slip-past)")
def note_and_launch(d):
    d["jobs"][3]["rescope_decision"] = NOTE
    d["jobs"][3]["status"] = "running"
chk(attempt(launch_jobs(2, "scheduled"), note_and_launch)[0],
    "defect 3: entry decision + launch in one edit: allowed")
def old_note_and_launch(d):
    d["jobs"][0]["rescope_decision"] = NOTE
    d["jobs"][3]["status"] = "running"
chk(attempt(launch_jobs(2, "scheduled"), old_note_and_launch) == (False, True),
    "defect 3: decision only on old round + launch: refused, file unchanged")
# validate() stays history-safe: capped chain with X-4 already running.
jobsdb.validate({"requests": [], "jobs": launch_jobs(2, "running")})
chk(True, "defect 3: validate() accepts capped chain with redo already running (history)")
chk(attempt(launch_jobs(2, "running"), set_status("X-4", "code-done"))[0],
    "defect 3: already-running redo -> code-done in capped chain: allowed")


# --- SYS-REDO-THIRD-PATCH-REFUSE claim enumeration ---
# round {1,2,3,4} x decision {present,absent,empty} x transition
# {register,launch}, chain already carrying two rejected rounds.
# Round 1/2 spellings join a suffix-only chain (X-3/X-4 shortcuts);
# round 3/4 join X/X-2. Present = decision on the entry itself.
bad = []
for rnd, decision, transition in itertools.product(
        (1, 2, 3, 4), ("present", "absent", "empty"),
        ("register", "launch")):
    if rnd <= 2:
        base_jobs = [{"id": f"X-{i}", "type": "build", "status": "done",
                      "method_verdict": "shortcut"} for i in (3, 4)]
        entry_id = "X" if rnd == 1 else "X-2"
    else:
        base_jobs = chain(verdicts=["shortcut"] * 2)
        entry_id = f"X-{rnd}"
    kw = {}
    if decision == "present":
        kw["rescope_decision"] = NOTE
    elif decision == "empty":
        kw["rescope_decision"] = ""
    if transition == "register":
        allowed, cap_refused, _msg = attempt2(base_jobs, add(entry_id, **kw))
    else:
        jobs = base_jobs + [dict({"id": entry_id, "type": "build",
                                  "status": "scheduled"}, **kw)]
        allowed, cap_refused, _msg = attempt2(
            jobs, set_status(entry_id, "running"))
    want_allowed = decision == "present"
    if allowed != want_allowed or cap_refused == want_allowed:
        bad.append((rnd, decision, transition, allowed, cap_refused))
chk(not bad, f"third-patch enumeration: round 1/2/3/4 x decision "
             f"present/absent/empty x register/launch at two rejected "
             f"rounds, allowed iff decision on entry {bad}")
# Live shapes named in the job: third patch with no decision refused;
# the rescoped fourth round carrying its decision allowed.
chk(attempt(chain(base="SYS-RULE1-GAP-REFIRE",
                  verdicts=["shortcut", "shortcut"]),
            add("SYS-RULE1-GAP-REFIRE-3")) == (False, True),
    "live shape SYS-RULE1-GAP-REFIRE-3 (third patch, no decision): refused")
chk(attempt(chain(base="U4-STORY-ORDER-AUDIT",
                  verdicts=["shortcut", "shortcut"]),
            add("U4-STORY-ORDER-AUDIT-3")) == (False, True),
    "live shape U4-STORY-ORDER-AUDIT-3 (third patch, no decision): refused")
chk(attempt(chain(base="SYS-RULE1-GAP-REFIRE",
                  verdicts=["shortcut", "shortcut", "shortcut"]),
            add("SYS-RULE1-GAP-REFIRE-4", rescope_decision=NOTE))[0],
    "reference SYS-RULE1-GAP-REFIRE-4 carrying rescope_decision: allowed")


# Known-bad catalogue on the decision predicate (worker_build
# self-probe): base entry carries only the decision; every mutant
# deleting/emptying/retyping it must fail decision_ok.
import known_bad_shapes as _kbs
try:
    _kbs.assert_all_fail(
        R.decision_ok, {"rescope_decision": NOTE},
        allow_surviving={
            ("proof_not_content_bound",
             "rescope_decision data mutated, proof untouched"):
                "decision is free text naming the cause; any >=12-char "
                "text is a recorded decision, content judged at review",
            ("enum_and_spelling",
             "rescope_decision string -> 'RAVI 05:50: CLAIM RE-SCOPED TO "
             "THE ENUMERATED CLASS; ROUND 4 APPROVED'"):
                "free-text decision, case is not a vocabulary",
            ("enum_and_spelling",
             "rescope_decision string -> ' Ravi 05:50: claim re-scoped to "
             "the enumerated class; round 4 approved '"):
                "free-text decision, padding stripped before length check",
            ("enum_and_spelling",
             "rescope_decision string -> 'Ravi 05:50: claim re-scoped to "
             "the enumerated class; round 4 approved+x'"):
                "free-text decision, suffix is more decision text",
            ("set_equality_both_ways", "<root> extra entry invented"):
                "job records carry many free fields by design",
        },
        allow_not_applicable=[
            "declared_evidence_skipped", "duplicate_keep_last",
            "bool_fraction_as_int", "nonfinite_value", "one_side_only",
            "identity_swap_count_preserving", "boundary_and_span",
            "malformed_mixed_entries", "timestamp_value",
            "matrix_improper", "tolerance_perturbation",
            "wrong_container", "extent_vs_origin"])
    chk(True, "known-bad catalogue: decision_ok kills every mutant but "
              "named free-text equivalents")
except AssertionError as _e:
    chk(False, f"known-bad catalogue: decision_ok {_e}")

# --- live register shape ---
live = jobsdb.read()
# Live shape, pinned to measured state (a live assert must not break when
# a pending verdict lands and a chain legitimately caps): drift subjects
# are exactly the capped bases, whatever they are today.
live_capped = R.capped_chains(live["jobs"])
chk([f["subject"] for f in drift(live["jobs"])] == sorted(live_capped),
    f"live register ({len(live['jobs'])} jobs): drift REDOCHAIN subjects == capped bases "
    f"{sorted(live_capped)}")
for base, items in R.chains(live["jobs"]).items():
    st = R.chain_state(items)
    if st["n_shortcut"] >= 2:
        chk(st["capped"] or st["closed"] or bool(st.get("note")),
            f"live chain {base}: {st['n_shortcut']} shortcuts, capped or closed right-way or re-scoped by Ravi (history)")
# SYS-REDO-CHAIN-REVIEW-TYPE live shape: the review-typed self-redo
# chain is now grouped and counted; its REV- reviews are not a chain.
_inv = R.chain_state(R.chains(live["jobs"])["INV-U2-RECHECK"])
chk(_inv["n_shortcut"] >= 3 and _inv["note"] and _inv["closed"]
    and not _inv["capped"],
    f"live INV-U2-RECHECK: {_inv['n_shortcut']} shortcuts counted, "
    f"rescope_decision noted, closed right-way, not capped")
chk(not [b for b in R.chains(live["jobs"]) if b.startswith("REV-")],
    "live: no REV-<base> review chain is grouped/counted")
# -2 live shape: every REV- job still exempt under the tightened
# predicate, and every live reviews target exists, well-formed.
_live_ids = {j["id"] for j in live["jobs"]}
_rev_jobs = [j for j in live["jobs"] if j["id"].startswith("REV-")]
chk(all(R.is_review_of_other(j, live["jobs"]) for j in _rev_jobs),
    f"live: all {len(_rev_jobs)} REV- jobs exempt under -2 predicate")
_bad_targets = []
for j in live["jobs"]:
    r = j.get("reviews")
    if r is None:
        continue
    targets = [x.strip() for x in r.split(",") if x.strip()] \
        if isinstance(r, str) else r
    if not isinstance(targets, list) or not targets or any(
            not isinstance(t, str) or t not in _live_ids or t != t.strip()
            for t in targets):
        _bad_targets.append((j["id"], r))
chk(not _bad_targets,
    f"live: every reviews target exists and is well-formed {_bad_targets[:5]}")
jobsdb.validate(copy.deepcopy(live))
chk(True, "live register still validates")
chk(attempt(live["jobs"], add("WIP-STAGES-LIVE-7")) == (False, True),
    "live: registering WIP-STAGES-LIVE-7 (5 shortcuts, closed) refused without note")
_upm = R.chain_state(R.chains(live["jobs"])["U-PREVIEW-MODE"])
chk(attempt(live["jobs"], add("U-PREVIEW-MODE-4"))[0] == (_upm["n_shortcut"] < 2),
    f"live: registering U-PREVIEW-MODE-4 without entry decision allowed iff "
    f"chain under two rejections (measured {_upm['n_shortcut']} shortcuts)")
chk(attempt(live["jobs"], add("U-PREVIEW-MODE-4", rescope_decision=NOTE))[0],
    "live: registering U-PREVIEW-MODE-4 with entry decision: allowed")

print("ALL PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
