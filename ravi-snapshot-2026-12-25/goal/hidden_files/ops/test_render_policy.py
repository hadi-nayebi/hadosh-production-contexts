"""Tests for render_policy.py (SYS-DRAFT-POLICY, Hadi Dec 25 2026 15:29, H143).

Mechanical enumeration table: render_kind x status x unit locked x
final_queue marker x pass_a exception x pass A state x blender live, every
cell asserted against an independent expectation written from the policy
text (not by re-calling the predicates). Plus drift_check integration
(FINALPOLICY, ADMIT, CONSTRAINT, ESTIMATE), wrangler integration (pass-B
stop wake, no DEAD restart, estimate skip) and known-bad catalogue
assert_all_fail on the queue/exception predicates.
Run: python3 test_render_policy.py
"""
import copy, itertools, json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "roles"))
import render_policy as rp  # noqa: E402
import drift_check as dc  # noqa: E402
import known_bad_shapes as kbs  # noqa: E402
import jobsdb  # noqa: E402

FAILS = []
N = [0]


def ok(cond, label):
    N[0] += 1
    if not cond:
        FAILS.append(label)


def reg_with(jobs, locked=(1,), released=None, focus_unit="U2"):
    d = {"locked_units": [{"unit": u, "name": f"Unit {u} GEN"} for u in locked]}
    if released is not None:
        d["final_queue_released"] = released
    return {"requests": [], "jobs": jobs, "deliverables": d,
            "focus": {"unit": focus_unit, "allowed_units": [focus_unit]}}


def rjob(jid="RENDER-U2", unit="U2", status="running", kind="final", **kw):
    j = {"id": jid, "type": "ops", "unit": unit, "status": status, "admission_role": "render",
         "est_min": 60, "worker": "ravi-slot", "depends_on": ["GATE-U2-PRERENDER"]}
    if kind is not None:
        j["render_kind"] = kind
    j.update(kw)
    return j


EXC = {"by": "Hadi", "at": "2026-12-25T15:29:00-05:00", "allow": "pass_a"}


def render(job="RENDER-U2", total=2748, odd=1374, even=0):
    return {"job": job, "total": total, "odd_done": odd, "even_done": even, "done": odd + even,
            "s_per_frame": 7.0, "last_frame_t": time.time()}


def codes(f):
    return sorted(c for c, *_ in f)


# ---------- enumeration table ----------
KINDS = ["draft", "final", None, "Final", " final ", "preview", True, 3]
STATUSES = ["scheduled", "waiting_blender_admission", "running", "code-done", "done", "superseded", "held"]
QUEUE = ["absent", True, False, "true"]
EXCS = ["none", "pass_a", "other", "malformed"]
PASSA = ["complete", "incomplete", "unknown"]


def norm_kind(k):
    return k.strip().lower() if isinstance(k, str) and k.strip().lower() in ("draft", "final") else None


cells = 0
for kind, status, locked, fq, exc, pa, live in itertools.product(
        KINDS, STATUSES, (False, True), QUEUE, EXCS, PASSA, (False, True)):
    unit = "U1" if locked else "U2"
    jid = "RENDER-U1" if locked else "RENDER-U2"
    j = rjob(jid, unit, status, kind)
    if status == "held":
        j["hold"] = "final queue: runs when all video work is done"
    if fq != "absent":
        j["final_queue"] = fq
    if exc == "pass_a":
        j["policy_exception"] = dict(EXC)
    elif exc == "other":
        j["policy_exception"] = dict(EXC, allow="pass_b")
    elif exc == "malformed":
        j["policy_exception"] = "Hadi said pass A"
    r = None if pa == "unknown" else render(jid, odd=1374 if pa == "complete" else 900)
    got = codes(rp.findings(reg_with([j]), r, live))
    # independent expectation from the policy text
    k = norm_kind(kind)
    exp = []
    open_ = status in rp.OPEN
    if fq not in ("absent", False):
        valid = fq is True and k == "final" and locked and status == "held"
        if not valid:
            exp = ["MARKER"]
    elif open_:
        if k is None:
            exp = ["KIND"]
        elif k == "final" and not locked:
            if exc == "pass_a":
                if pa == "complete" and status == "running":
                    exp = ["PASSB"]
            else:
                exp = ["UNLOCKED"]
        elif k == "final" and locked:
            exp = ["QUEUE"]   # 1 of 14 locked: queue not released
    ok(got == exp, f"enum kind={kind!r} st={status} locked={locked} fq={fq!r} exc={exc} pa={pa} live={live}: {got} != {exp}")
    cells += 1

# ---------- queue / release ----------
q = rjob("RENDER-U1", "U1", "held", "final", final_queue=True, hold="final queue")
ok(rp.is_final_queued(q, reg_with([q])), "valid queued final")
ok(codes(rp.findings(reg_with([q]), None, False)) == [], "queued final, not released: silent")
ok(codes(rp.findings(reg_with([q], released=True), None, False)) == ["RELEASE"], "released + idle: RELEASE")
ok(codes(rp.findings(reg_with([q], released=True), None, True)) == [], "released + live: silent")
ok(codes(rp.findings(reg_with([q], locked=range(1, 15)), None, False)) == ["RELEASE"], "14 locked: RELEASE")
ok(codes(rp.findings(reg_with([q], released="yes"), None, False)) == [], "released must be bool True")
ok(not rp.is_final_queued(dict(q, hold=None), reg_with([q])) and
   codes(rp.findings(reg_with([dict(q, hold="")]), None, False)) == ["MARKER"], "queued without hold reason")
ok(rp.admissible(rjob(kind="draft"), reg_with([])), "draft admissible")
ok(not rp.admissible(rjob(kind="final"), reg_with([])), "final unlocked not admissible")
ok(not rp.admissible(rjob("RENDER-U1", "U1", kind="final"), reg_with([])), "final locked, queue closed: not admissible")
ok(rp.admissible(rjob("RENDER-U1", "U1", kind="final"), reg_with([], released=True)), "final locked + released admissible")
ok(not rp.admissible(rjob(kind=None), reg_with([])), "undeclared not admissible")
ok(rp.job_unit(rjob(unit=["U2", "U3"])) is None, "multi-unit render has no single unit")
# render bound to another job: pass A unknown, never PASSB
j = rjob(policy_exception=dict(EXC))
ok(codes(rp.findings(reg_with([j]), render(job="RENDER-U3"), True)) == [], "pass A evidence of another job proves nothing")
for bad in (float("inf"), float("nan"), True, -1, 1374.5, 10 ** 30, "1374"):
    ok(rp.pass_a_complete(j, dict(render(), odd_done=bad)) is None, f"odd_done {bad!r} unproven")
    ok(rp.pass_a_complete(j, dict(render(), total=bad)) in (None, False) or bad == 1374.5, f"total {bad!r}")
# malformed register never raises
for badreg in (None, [], {"jobs": "x"}, {"jobs": [None, 3, {"id": 5}]}, {"jobs": [], "deliverables": 7}):
    try:
        rp.findings(badreg, None, False)
        rp.queue_summary(badreg)
        ok(True, "")
    except Exception as e:
        ok(False, f"malformed reg {badreg!r} raised {e!r}")

# ---------- ESTOPEN / estimate_frozen ----------
stopped = rjob(status="done", policy_exception=dict(EXC))
prom = {"items": [{"id": "P-FULL", "kind": "estimate", "status": "open", "tracks": "render", "job": "RENDER-U2",
                   "told_finish": "2026-12-25T19:45:00-05:00", "what": "full"},
                  {"id": "P-PREV", "kind": "estimate", "status": "open", "tracks": "render-pass-a", "job": "RENDER-U2",
                   "told_finish": "2026-12-25T16:30:00-05:00", "what": "preview"}]}
ok(rp.estimate_frozen("RENDER-U2", reg_with([stopped])), "stopped final frozen")
ok(not rp.estimate_frozen("RENDER-U2", reg_with([rjob()])), "running final not frozen")
ok(not rp.estimate_frozen("RENDER-U2", reg_with([rjob(kind="draft", status="done")])), "done draft not frozen")
ok(codes(rp.findings(reg_with([stopped]), None, False, prom)) == ["ESTOPEN"], "open full estimate on stopped final named once")
ok(codes(rp.findings(reg_with([rjob()]), None, False, prom)) == ["UNLOCKED"], "running final: no ESTOPEN")

# ---------- drift_check integration ----------
now = time.time()


def ctx(reg, live=False, r=None, promises=None):
    return {"reg": reg, "now": now, "blender_live": live, "render": r or {}, "promises": promises or {"items": []},
            "state": {}, "admit": None}


f = dc.r_final_policy(ctx(reg_with([rjob(kind=None)])))
ok([x["rule"] for x in f] == ["FINALPOLICY"] and f[0]["order"].startswith("DO NOW: Ravi"), "drift FINALPOLICY wraps KIND")
ok(dc.r_final_policy(ctx(reg_with([rjob(policy_exception=dict(EXC))]), True, render(odd=900))) == [], "live U2 shape mid pass A silent")
f = dc.r_final_policy(ctx(reg_with([rjob(policy_exception=dict(EXC))]), True, render()))
ok(len(f) == 1 and "PASSB" in f[0]["evidence"] and "stop RENDER-U2 pass B" in f[0]["order"], "drift PASSB order")
ok(dc.r_final_policy("x") == [], "malformed ctx silent")
# CONSTRAINT never counts a non-admissible final render as waiting
for st in ("scheduled", "waiting_blender_admission"):
    g = rjob(status=st, kind="final")
    gate = {"id": "GATE-U2-PRERENDER", "type": "ops", "unit": "U2", "status": "done"}
    ok(dc.r_constraint(ctx(reg_with([g, gate]))) == [], f"CONSTRAINT ignores unlocked final {st}")
    d_ = rjob(status=st, kind="draft")
    ok(len(dc.r_constraint(ctx(reg_with([d_, gate])))) == 1, f"CONSTRAINT still fires for waiting draft {st}")
# ESTIMATE: frozen final never judged late
pr = {"items": [dict(prom["items"][0], told_finish="2026-12-25T10:00:00-05:00")]}
r_ = dict(render(odd=900), unit="U2")
ok(dc.r_estimate(dict(ctx(reg_with([stopped]), r=r_, promises=pr), state={"estimate_off": {}})) == [],
   "ESTIMATE silent on stopped final")
# ADMIT: never orders a final for an unlocked unit
blend_sha = "a" * 64
admit = {"unit": "U2", "gate": {"result": "PASS", "unit": "U2", "blend_sha256": blend_sha},
         "blend_sha256": blend_sha, "proven_at": now - 3600}


def admit_ctx(job):
    c = ctx(reg_with([job]))
    c["admit"] = admit
    return c


orig = dc._admit_proven
dc._admit_proven = lambda a, u: blend_sha if a is admit else None
try:
    ok(dc.r_admit(admit_ctx(rjob(status="scheduled", kind="final"))) == [], "ADMIT silent on unlocked final")
    ok(len(dc.r_admit(admit_ctx(rjob(status="scheduled", kind="draft")))) == 1, "ADMIT fires on proven draft")
    ok(len(dc.r_admit(admit_ctx(rjob(status="scheduled", kind=None)))) == 1,
       "ADMIT still fires on undeclared kind (fail toward flagging; KIND names it too)")
    ok(not rp.held_by_policy(rjob(kind=None), reg_with([])) and rp.held_by_policy(rjob(kind="final"), reg_with([]))
       and not rp.held_by_policy(rjob(kind="draft"), reg_with([])), "held_by_policy: only declared non-admissible finals")
finally:
    dc._admit_proven = orig

# ---------- wrangler integration ----------
import render_wrangler as rw  # noqa: E402
base_rp = dict(render(odd=1374), unit="U2", blend="unit2-build/Picture-02-GEN.blend", folder="f", restart_cmd="restart")
reg_u2 = reg_with([rjob(policy_exception=dict(EXC))])
act, _ = rw.evaluate(now, False, base_rp, reg_u2, {"items": []}, {}, {"cmdlines": []})
ok(not any(k.startswith("dead:") for k in act) and "policy:passb:U2" in act and "Do not restart" in act["policy:passb:U2"],
   "wrangler: pass A complete + no process = policy stop, never DEAD")
act, _ = rw.evaluate(now, True, base_rp, reg_u2, {"items": []}, {},
                     {"cmdlines": ["/x/blender -b /p/unit2-build/Picture-02-GEN.blend -a"]})
ok("policy:passb:U2" in act and "pass B is running" in act["policy:passb:U2"], "wrangler: pass B running -> stop order")
act, _ = rw.evaluate(now, False, dict(base_rp, odd_done=900, done=900), reg_u2, {"items": []}, {}, {"cmdlines": []})
ok(any(k.startswith("dead:") for k in act) and "policy:passb:U2" not in act, "wrangler: pass A incomplete + dead = DEAD (restart pass A)")
reg_nox = reg_with([rjob()])
act, _ = rw.evaluate(now, False, base_rp, reg_nox, {"items": []}, {}, {"cmdlines": []})
ok(any(k.startswith("dead:") for k in act), "wrangler: no exception -> DEAD unchanged")
st = {"drift_streak": {}}
for _ in range(3):
    act, upd = rw.evaluate(now, False, base_rp, reg_u2, pr, st, {"cmdlines": []})
    st.update(upd)
ok(not any(k.startswith("drift:") for k in act), "wrangler: full estimate not judged after policy stop")

# ---------- SYS-DRAFT-POLICY-2: ESTOPEN open test + render_kind identity ----------
# Mechanical enumeration derived from the consumer inputs.
# (a) promise status: every spelling in promises.json history (done, open,
# superseded) + the register STATUSES vocabulary + closed/cancelled and case/
# padding variants, x tracks {render, render-pass-a, Render, None} x the bound
# final's status. Expectation: ESTOPEN fires iff drift_check's ESTIMATE rule
# would call the estimate open (status exactly 'open' after strip+lower),
# tracks is the full render, and the final is frozen.
import drift_check as dc
P_STATUSES = sorted(set(["done", "open", "superseded", "closed", "cancelled", "Open", " open ", "OPEN",
                         "Superseded ", "", None, 3] + STATUSES), key=repr)
P_TRACKS = ["render", "render-pass-a", "Render", " render ", None]
for pst, ptr, jst in itertools.product(P_STATUSES, P_TRACKS, ["done", "superseded", "held", "running"]):
    jj = rjob(status=jst, policy_exception=dict(EXC))
    if jst == "held":
        jj["hold"] = "stopped by policy"
    pr = {"items": [{"id": "P-X", "kind": "estimate", "status": pst, "tracks": ptr, "job": "RENDER-U2"}]}
    got = [c for c in codes(rp.findings(reg_with([jj]), None, False, pr)) if c == "ESTOPEN"]
    est_open = dc._estimate_candidate(pr["items"][0]) and dc._estimate_tracks(pr["items"][0]) == "render"
    exp = ["ESTOPEN"] if (isinstance(pst, str) and pst.strip().lower() == "open"
                          and isinstance(ptr, str) and ptr.strip().lower() == "render"
                          and jst in ("done", "superseded", "held")) else []
    ok(got == exp, f"estopen status={pst!r} tracks={ptr!r} job={jst}: {got} != {exp}")
    ok(bool(got) == (bool(est_open) and jst in ("done", "superseded", "held")),
       f"estopen agrees with ESTIMATE open test status={pst!r} tracks={ptr!r} job={jst}")
    cells += 1
# live: P-1328-U2-FULL superseded must be silent
_lp = json.load(open(os.path.join(HERE, "promises.json")))
ok("ESTOPEN" not in codes(rp.findings(jobsdb.read(), None, False, _lp)), "live promises: no ESTOPEN")

# (b) job id {grammar, marker, chunk-id, plain} x render_kind {draft, final,
# invalid, absent} x lock x status. A render_kind key (any value) makes the job
# a render job; absent key on a chunk/plain id stays a non-render (silent).
IDS = {"grammar": "RENDER-U{u}", "marker": "M-U{u}", "chunk-id": "RENDER-U{u}-C1",
       "chunk-draft": "DRAFT-U{u}-C1", "chunk-unit-first": "U{u}-DRAFT-C2", "final-suffix": "RENDER-U{u}-FINAL",
       "plain": "U{u}-SPEC-X"}
RK = {"draft": "draft", "final": "final", "invalid": "finale", "invalid2": "Final draft", "absent": None}
for (ik, pat), (rk_name, rk), locked_, st in itertools.product(IDS.items(), RK.items(), (False, True),
                                                               ["running", "scheduled", "done", "held"]):
    u = 1 if locked_ else 3
    jj = {"id": pat.format(u=u), "type": "build", "unit": f"U{u}", "status": st, "est_min": 20}
    if ik == "marker":
        jj["admission_role"] = "render"
    if rk is not None:
        jj["render_kind"] = rk
    if st == "held":
        jj["hold"] = "waiting"
    got = codes(rp.findings(reg_with([jj]), None, False))
    grammar = bool(dc._RENDER_ID.fullmatch(jj["id"].upper())) or ik == "marker"
    is_r = grammar or rk is not None
    k = norm_kind(rk)
    exp = []
    if is_r and st in rp.OPEN:
        if k is None:
            exp = ["KIND"]
        elif k == "final":
            exp = ["QUEUE"] if locked_ else ["UNLOCKED"]
    ok(rp.is_render(jj) == is_r, f"identity {ik} kind={rk_name}: is_render {rp.is_render(jj)} != {is_r}")
    ok(got == exp, f"ident {ik} kind={rk_name} locked={locked_} st={st}: {got} != {exp}")
    cells += 1

# ---------- known-bad catalogue ----------
QBASE = {"job": rjob("RENDER-U1", "U1", "held", "final", final_queue=True,
                     hold="final queue: runs when all video work is done"),
         "locked": [{"unit": 1, "name": "Unit 1 GEN"}]}


def q_check(m):
    if not isinstance(m, dict):
        return False
    reg = {"jobs": [m.get("job")], "deliverables": {"locked_units": m.get("locked")}}
    return rp.is_final_queued(m.get("job"), reg)


EBASE = {"exc": dict(EXC)}


def e_check(m):
    return isinstance(m, dict) and rp.pass_a_exception({"policy_exception": m.get("exc")})


def run_cat(check, base, name):
    rep = kbs.probe(check, base)
    surv = {(sid, lab) for sid, r in rep.items() for lab in r["passed_wrong"]}
    crashed = [(sid, lab) for sid, r in rep.items() for lab in r["crashed"]]
    return rep, surv, crashed


# Equivalent survivors, each allowed by (shape, label) with its reason; an
# unlisted survivor or a stale allow fails (kbs.assert_all_fail semantics).
ALLOW_Q = {
    ("enum_and_spelling", "job.id non-ASCII digit suffix"): "admission_role render marker gives identity (SYS-RENDER-ADMISSION-DEPS: marker adds, never removes)",
    ("enum_and_spelling", "job.id string -> ' RENDER-U1 '"): "same: marker identity",
    ("enum_and_spelling", "job.id string -> 'FOO'"): "same: marker identity",
    ("enum_and_spelling", "job.id string -> 'RENDER-U1+x'"): "same: marker identity",
    ("enum_and_spelling", "job.render_kind string -> ' final '"): "render_kind is normalised strip+lower by design",
    ("enum_and_spelling", "job.render_kind string -> 'FINAL'"): "same: normalised spelling",
    ("enum_and_spelling", "job.unit string -> ' U1 '"): "focus.parse_units strips whitespace (one unit parser)",
    ("enum_and_spelling", "job.unit string -> 'U1+x'"): "focus.parse_units reads U1 (one unit parser, same as drift _render_job_unit)",
    ("enum_and_spelling", "job.unit string -> 'FOO'"): "no unit in field -> drift _render_job_unit falls back to the id's U1 (RENDER-U1)",
    ("enum_and_spelling", "job.status string -> ' held '"): "status normalised strip+lower like drift_check._status",
    ("enum_and_spelling", "job.status string -> 'HELD'"): "same: normalised status",
    ("duplicate_keep_last", "locked duplicate wrong-first entry 0"): "locked_units is a set union; the true U1 entry is still present",
    ("duplicate_keep_last", "locked duplicate wrong-last entry 0"): "same: union",
    ("malformed_mixed_entries", "locked malformed entries appended"): "malformed entries lock nothing; the valid U1 entry still locks U1",
    **{("missing_vs_empty", f"job.unit {m}"): "no unit field -> unit from the id RENDER-U1 (drift _render_job_unit fallback)"
       for m in ("deleted", "set ''", "set None", "set []", "set {}")},
    ("missing_vs_empty", "locked.0.unit deleted"): "unit missing -> name 'Unit 1 GEN' still names U1 (live shape)",
    ("missing_vs_empty", "locked.0.unit set None"): "same: name fallback",
    ("proof_not_content_bound", "job.id data mutated, proof untouched"): "marker identity (admission_role) as above",
    ("proof_not_content_bound", "job.unit data mutated, proof untouched"): "unit unreadable -> id RENDER-U1 fallback, as missing_vs_empty",
    ("set_equality_both_ways", "job.unit container/entry deleted"): "same: id fallback",
    ("set_equality_both_ways", "locked.0.unit container/entry deleted"): "name fallback (live shape)",
    ("set_equality_both_ways", "<root> extra entry invented"): "test wrapper dict; extra keys unread",
    ("set_equality_both_ways", "job extra entry invented"): "job records carry many free fields by design",
    ("set_equality_both_ways", "locked extra entry invented"): "locked_units is a union; an extra lock entry cannot unlock U1",
    ("set_equality_both_ways", "locked.0 extra entry invented"): "lock entries carry free fields (name, locked time)",
}
ALLOW_E = {
    ("set_equality_both_ways", "<root> extra entry invented"): "test wrapper dict; predicate reads only exc",
    ("set_equality_both_ways", "exc extra entry invented"): "extra exception keys (live 'why') are free text by design",
}
FREE_KEYS = ("hold", "type", "est_min", "worker", "depends_on", "admission_role", "name", ".by", ".at", "status -> 'held")
for check, base, name, allow in ((q_check, QBASE, "queue", ALLOW_Q), (e_check, EBASE, "exception", ALLOW_E)):
    rep, surv, crashed = run_cat(check, base, name)
    ok(check(base), f"catalogue {name}: base passes")
    ok(not crashed, f"catalogue {name}: crashes {crashed[:5]}")
    # free-text / unread fields (hold reason text, metadata the predicate never reads)
    free = {(s_, l) for s_, l in surv if any(f in l for f in FREE_KEYS) and (s_, l) not in allow}
    real = sorted(surv - set(allow) - free)
    ok(not real, f"catalogue {name}: unexplained survivors {real[:8]}")
    stale = sorted(set(allow) - surv)
    ok(not stale, f"catalogue {name}: stale allows {stale}")
    print(f"catalogue {name}: {sum(r['mutants'] for r in rep.values())} mutants, {len(allow)} named-allowed + "
          f"{len(free)} unread-field survivors, {len(crashed)} crashes")
    for s_, l in sorted(free):
        print(f"   unread-field survivor: {s_} / {l}")

# ESTOPEN catalogue: base = an open full-render estimate bound to a stopped
# final (fires). Every mutant is a known-bad unless its survival is named.
ESBASE = {"p": {"id": "P-FULL", "kind": "estimate", "status": "open", "tracks": "render", "job": "RENDER-U2",
                "told_finish": "2026-12-25T19:45:00-05:00", "what": "full"}}


def es_check(m):
    if not isinstance(m, dict):
        return False
    return "ESTOPEN" in codes(rp.findings(reg_with([rjob(status="done", policy_exception=dict(EXC))]),
                                          None, False, {"items": [m.get("p")]}))


ALLOW_ES_FREE = ("p.id", "p.told_finish", "p.what", "<root> extra", "p extra")
ALLOW_ES = {
    ("enum_and_spelling", "p.status string -> ' open '"): "status normalised strip+lower (drift_check._norm_word, the ESTIMATE open test)",
    ("enum_and_spelling", "p.status string -> 'OPEN'"): "same: normalised status",
    ("enum_and_spelling", "p.kind string -> ' estimate '"): "kind normalised like ESTIMATE",
    ("enum_and_spelling", "p.kind string -> 'ESTIMATE'"): "same",
    ("enum_and_spelling", "p.tracks string -> ' render '"): "tracks normalised by drift_check._tracks_norm",
    ("enum_and_spelling", "p.tracks string -> 'RENDER'"): "same",
}
rep, surv, crashed = run_cat(es_check, ESBASE, "estopen")
ok(es_check(ESBASE), "catalogue estopen: base fires")
ok(not crashed, f"catalogue estopen: crashes {crashed[:5]}")
free = {(s_, l) for s_, l in surv if any(f in l for f in ALLOW_ES_FREE) and (s_, l) not in ALLOW_ES}
real = sorted(surv - set(ALLOW_ES) - free)
ok(not real, f"catalogue estopen: unexplained survivors {real[:8]}")
stale = sorted(set(ALLOW_ES) - surv)
ok(not stale, f"catalogue estopen: stale allows {stale}")
print(f"catalogue estopen: {sum(r['mutants'] for r in rep.values())} mutants, {len(ALLOW_ES)} named-allowed + "
      f"{len(free)} unread-field survivors, {len(crashed)} crashes")
for s_, l in sorted(free):
    print(f"   unread-field survivor: {s_} / {l}")

# ---------- ONE render identity across every consumer (SYS-DRAFT-POLICY-3) ----------
# REV-SYS-DRAFT-POLICY-2 hole: render_policy.is_render accepted render_kind
# while drift_check._is_render_job (ADMIT, RENDERDEPS, _admission_role) did
# not. Table: id style x render_kind x admission_role; every consumer must
# agree with the one identity (grammar OR marker OR render_kind key).
# focus.blender_waiting and the wrangler keep their older RENDER* prefix too
# (adds only, never removes).
import focus as _fo  # noqa: E402
ID_STYLES = ["RENDER-U3", "RENDER-U3-C1", "DRAFT-U3-C1", "U3-DRAFT-C2", "RENDER-U3-FINAL", "U3-SPEC-SKELETON"]
KINDS = ["<absent>", "draft", "final", "finale", None]
ROLES = ["<absent>", "render"]
admit3 = dict(admit, unit="U3")
dc._admit_proven = lambda a, u: blend_sha if a is admit3 and u == "U3" else None
try:
    for jid in ID_STYLES:
        for k in KINDS:
            for role in ROLES:
                def mk(status, deps):
                    j = {"id": jid, "type": "ops", "unit": "U3", "status": status, "est_min": 30,
                         "worker": "ravi-slot", "depends_on": deps}
                    if k != "<absent>":
                        j["render_kind"] = k
                    if role != "<absent>":
                        j["admission_role"] = role
                    return j
                tag = f"identity {jid} kind={k!r} role={role}"
                grammar = bool(dc._RENDER_ID.fullmatch(jid))
                expect = grammar or role == "render" or k != "<absent>"
                prefix = jid.upper().startswith("RENDER")
                j = mk("scheduled", ["GATE-U3-PRERENDER"])
                ok(dc._is_render_job(j) == expect, f"{tag}: drift _is_render_job")
                ok(rp.is_render(j) == expect, f"{tag}: render_policy.is_render agrees")
                ok((dc._admission_role(j) == "render") == expect, f"{tag}: _admission_role")
                # RENDERDEPS: an open render depending on a review fires; non-renders silent
                rev = {"id": "REV-X", "type": "review", "unit": "U3", "status": "done"}
                gate = {"id": "GATE-U3-PRERENDER", "type": "ops", "unit": "U3", "status": "done"}
                c = ctx(reg_with([mk("scheduled", ["GATE-U3-PRERENDER", "REV-X"]), rev, gate], focus_unit="U3"))
                fired = any(x.get("rule") == "RENDERDEPS" for x in dc.r_render_deps(c))
                ok(fired == expect, f"{tag}: RENDERDEPS judged={fired}")
                # CONSTRAINT feed: ready in-focus job needing the slot
                bw = [x["id"] for x in _fo.blender_waiting(reg_with([j, gate], focus_unit="U3"))]
                ok((jid in bw) == (expect or prefix), f"{tag}: focus.blender_waiting")
                # wrangler: running render expected alive for U3
                rr = rw.running_render_job(reg_with([mk("running", ["GATE-U3-PRERENDER"])], focus_unit="U3"), "U3")
                ok((rr is not None) == (expect or prefix), f"{tag}: wrangler running_render_job")
                # ADMIT: proven film, render open, slot idle -> order unless policy-held final
                c = ctx(reg_with([j, gate], focus_unit="U3"))
                c["admit"] = admit3
                a = dc.r_admit(c)
                want_admit = expect and rp.render_kind(j) != "final"
                ok(bool(a) == want_admit, f"{tag}: ADMIT fired={bool(a)} want={want_admit}")
                cells += 1
finally:
    dc._admit_proven = orig
print(f"enumeration cells: {cells}")
if FAILS:
    print(f"FAIL {len(FAILS)}/{N[0]}")
    for x in FAILS[:40]:
        print(" -", x)
    sys.exit(1)
print(f"ALL PASS {N[0]} checks")
