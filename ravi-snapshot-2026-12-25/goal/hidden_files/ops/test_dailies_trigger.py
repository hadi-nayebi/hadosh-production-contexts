"""SYS-DAILIES-TRIGGER proof: machine trigger on held preview jobs.

Enumeration (claim_proof): trigger state (absent / prose-only / malformed /
structured-unmet / structured-met) x dailies age (<60 / >=60 min), plus
condition x target-status, pass parity boundaries, ready/launch-order
paths, and the known-bad catalogue on the trigger validator.
Round 2 (REV-SYS-DAILIES-TRIGGER): frame identity set (distinct in-range
vs duplicate/out-of-range/missing) x render job (match/None/other) x
numeric field (total/odd/even/done/rate) x {inf,-inf,nan,bool,fraction,
negative,over-range} x preview candidates (marked vs preview-mentioning),
known-bad catalogue incl. numeric shapes on the render dict.
Round 3 (REV-SYS-DAILIES-TRIGGER-2): huge-int frame/total (10**400)
beside inf/nan/bool in parity_counts + render-dict numerics; render
total bound to target job's declared render_total; preview marker
status ranking (running beats held).
Plain Python, seconds. Run: python3 test_dailies_trigger.py
"""
import copy, itertools, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import constraint_panel as cp
import drift_check as D
import focus
import jobsdb
import known_bad_shapes as kb

ok = []
def check(name, cond, extra=""):
    ok.append(bool(cond))
    print(("PASS " if cond else "FAIL ") + name + ("" if cond else f" {extra}"))

NOW = D.parse_t("2026-12-25T13:45")
CP = {"scope": "single", "boundary": "one preview delivery; out of scope: final render",
      "reference": "pass A odd frames complete", "known_bad": "pass A incomplete stays held",
      "live_shape": "held job, trigger on running render"}
RENDER_UNMET = {"job": "RENDER-U2", "total": 2748, "done": 200, "odd_done": 200,
                "even_done": 0, "s_per_frame": 6.5, "last_frame_t": NOW}
RENDER_MET = dict(RENDER_UNMET, done=1374, odd_done=1374)


def reg(preview=None, render_status="running", extra=(), render_total=2748):
    rj = {"id": "RENDER-U2", "type": "build", "unit": "U2", "status": render_status}
    if render_total != "MISSING":
        rj["render_total"] = render_total
    jobs = [rj,
            {"id": "U2-WORK", "type": "build", "unit": "U2", "status": "running"}]
    if preview is not None:
        jobs.append(preview)
    return {"focus": {"unit": "U2", "allowed_units": ["U2", "U3"]}, "jobs": jobs + list(extra)}


def preview(**kw):
    j = {"id": "OPS-DAILIES-0910", "type": "ops", "kind": "system", "unit": "U2",
         "status": "held", "hold": "Trigger: RENDER-U2 pass A completes",
         "depends_on": ["RENDER-U2"], "preview_delivery": True,
         "task": "Send Unit 2 preview + joined Units 1-2",
         "claim_proof": dict(CP)}
    j.update(kw)
    return j


STRUCT = {"job": "RENDER-U2", "condition": "pass_a_complete"}

# ---- enumeration: trigger state x dailies age, through drift r_dailies ----
def dailies(r, render, age_min):
    ctx = {"reg": r, "dailies": {"items": [{"t": NOW - age_min * 60}]},
           "now": NOW, "render": render}
    return D.r_dailies(ctx)

STATES = {
    "absent": (reg(), RENDER_UNMET),
    "prose": (reg(preview()), RENDER_UNMET),
    "malformed": (reg(preview(trigger={"job": "RENDER-U2", "condition": "soon"})), RENDER_UNMET),
    "unmet": (reg(preview(trigger=dict(STRUCT))), RENDER_UNMET),
    "met": (reg(preview(trigger=dict(STRUCT))), RENDER_MET),
}
for (name, (r, render)), age in itertools.product(STATES.items(), (30, 90)):
    f = dailies(r, render, age)
    if age < 60:
        check(f"dailies {name} age<60 silent", f == [], str(f))
    elif name == "unmet":
        check("dailies unmet age>=60: note names job+trigger+ETA, no launch order",
              len(f) == 1 and f[0]["severity"] == "note"
              and "OPS-DAILIES-0910" in f[0]["evidence"]
              and "pass_a_complete" in f[0]["evidence"] and "ETA ~" in f[0]["evidence"]
              and "DO NOW" not in f[0]["order"], str(f))
    elif name == "met":
        check("dailies met age>=60: binding send order, trigger named",
              len(f) == 1 and f[0]["severity"] != "note"
              and "trigger pass_a_complete on RENDER-U2 met" in f[0]["evidence"]
              and f[0]["order"].startswith("DO NOW: Ravi send Hadi a preview"), str(f))
    elif name in ("prose", "malformed"):
        check(f"dailies {name} age>=60: unmachine-readable flagged by name",
              len(f) == 1 and "unmachine-readable" in f[0]["evidence"]
              and "structured trigger" in f[0]["order"], str(f))
    else:
        check("dailies absent age>=60: no preview job named, generic order",
              len(f) == 1 and "no live preview/daily job" in f[0]["evidence"]
              and f[0]["order"].startswith("DO NOW: Ravi send Hadi a preview"), str(f))

# ---- ready buffer / launch order ----
r_met = reg(preview(trigger=dict(STRUCT)))
check("met trigger reads ready though RENDER-U2 still runs (pass B)",
      [j["id"] for j in focus.ready_jobs(r_met, RENDER_MET)] == ["OPS-DAILIES-0910"])
check("met trigger passes gated_ready (claim_proof complete)",
      [j["id"] for j in focus.gated_ready(focus.ready_jobs(r_met, RENDER_MET), 0, r_met)]
      == ["OPS-DAILIES-0910"])
check("unmet trigger not ready",
      focus.ready_jobs(reg(preview(trigger=dict(STRUCT))), RENDER_UNMET) == [])
check("prose-only hold not ready", focus.ready_jobs(reg(preview()), RENDER_MET) == [])
check("scheduled + unmet trigger not ready",
      focus.ready_jobs(reg(preview(status="scheduled", trigger=dict(STRUCT))), RENDER_UNMET) == [])
check("scheduled + met trigger ready",
      [j["id"] for j in focus.ready_jobs(
          reg(preview(status="scheduled", trigger=dict(STRUCT))), RENDER_MET)]
      == ["OPS-DAILIES-0910"])
check("met trigger out of focus not ready",
      focus.ready_jobs(reg(preview(unit="U5", trigger=dict(STRUCT))), RENDER_MET) == [])
check("met trigger, other dependency unfinished, not ready",
      focus.ready_jobs(reg(preview(trigger=dict(STRUCT), depends_on=["RENDER-U2", "U2-WORK"])),
                       RENDER_MET) == [])
check("no render evidence: pass trigger unmet, never guessed",
      focus.ready_jobs(r_met, None) == []
      and focus.trigger_state(preview(trigger=dict(STRUCT)), r_met, None)["state"] == "unmet")

import dashboard, renderstat
_saved = renderstat.progress
try:
    renderstat.progress = lambda *a, **k: dict(RENDER_MET)
    dashboard.slot_queued_job_ids = lambda path=None: set()
    diag = dashboard.jobs_diag(r_met, [], NOW)
    check("dashboard launch order fires the cycle the trigger is met",
          any("launch a ops worker for OPS-DAILIES-0910" in d["change"] for d in diag), str(diag))
    renderstat.progress = lambda *a, **k: dict(RENDER_UNMET)
    diag = dashboard.jobs_diag(r_met, [], NOW)
    check("dashboard: no launch order while trigger unmet",
          not any("OPS-DAILIES-0910" in d["change"] for d in diag), str(diag))
finally:
    renderstat.progress = _saved

# ---- condition x target status; parity boundaries ----
def state(cond, status, render=None):
    r = reg(preview(trigger={"job": "RENDER-U2", "condition": cond}), render_status=status)
    return focus.trigger_state(r["jobs"][-1], r, render, NOW)["state"]

for cond, want in (("job_running", {"running", "code-done", "done"}),
                   ("job_code_done", {"code-done", "done"}),
                   ("job_done", {"done"})):
    for st in ("scheduled", "held", "running", "code-done", "done", "superseded",
               "waiting_blender_admission"):
        check(f"{cond} x {st}", (state(cond, st) == "met") == (st in want))
check("pass A boundary 1373/1374 unmet",
      state("pass_a_complete", "running", dict(RENDER_MET, odd_done=1373, done=1373)) == "unmet")
check("even frames never complete pass A",
      state("pass_a_complete", "running",
            dict(RENDER_UNMET, done=1474, odd_done=100, even_done=1374)) == "unmet")
check("pass B complete on even parity",
      state("pass_b_complete", "running", dict(RENDER_MET, even_done=1374)) == "met")
check("render_complete needs every frame (both parities, identity not done count)",
      state("render_complete", "running", dict(RENDER_MET, done=2748, even_done=1373)) == "unmet"
      and state("render_complete", "running", dict(RENDER_MET, done=2748, even_done=1374)) == "met"
      and state("render_complete", "running", dict(RENDER_MET, done=2748)) == "unmet")
check("render dict naming another job proves nothing",
      state("pass_a_complete", "running", dict(RENDER_MET, job="RENDER-U3")) == "unmet")
check("target done completes pass A without parity evidence",
      state("pass_a_complete", "done", None) == "met")
eta = focus.trigger_state(preview(trigger=dict(STRUCT)),
                          reg(preview(trigger=dict(STRUCT))), RENDER_UNMET, NOW)["eta"]
check("ETA = last frame + rate x odd frames left",
      abs(eta - (NOW + 6.5 * (1374 - 200))) < 1e-6, str(eta))

# ---- round 2: frame identity, render-job match, finite numerics, marker ----
# renderstat.parity_counts: distinct in-range numbers only
for nums, total, want, name in (
        ([1, 3, 5], 2748, (3, 0), "distinct odd"),
        ([1, 1, 3, 9999], 2748, (2, 0), "duplicate + out-of-range odd count once/never"),
        ([2, 2, 4, 0, -2, 2750], 2748, (0, 2), "duplicate/zero/negative/over even"),
        (list(range(1, 2749)), 2748, (1374, 1374), "full set"),
        (list(range(1, 2748, 2)) + [1, 9999, 2747], 2748, (1374, 0),
         "pass A complete despite duplicate/stale extras"),
        ([True, 1.5, math.inf, math.nan, "3", None, 3], 2748, (1, 0),
         "bool/fraction/nonfinite/str/None frame numbers count nothing"),
        ([1, 3], math.inf, (0, 0), "inf total counts nothing"),
        ([1, 3], math.nan, (0, 0), "nan total counts nothing"),
        ([1, 3], True, (0, 0), "bool total counts nothing"),
        ([1, 3], 0, (0, 0), "zero total counts nothing"),
        (None, 2748, (0, 0), "no frame numbers"),
        ([1, 2, 3], 3, (2, 1), "odd total pass sizes"),
        ([10**400, 1, 2], 2748, (1, 1), "huge-int frame number counts nothing, no crash"),
        ([-10**400, 1], 2748, (1, 0), "huge negative frame number counts nothing"),
        ([1e308, 1], 2748, (1, 0), "huge float frame number counts nothing"),
        ([1, 3], 10**400, (0, 0), "huge-int total counts nothing, no crash"),
        ([1, 3], -10**400, (0, 0), "huge negative total counts nothing"),
        ([1, 3], 1e308, (0, 0), "huge float total counts nothing"),
        ([1, 3], 10**9 + 1, (0, 0), "total past MAX_TOTAL counts nothing")):
    check(f"parity_counts {name}", renderstat.parity_counts(nums, total) == want,
          str(renderstat.parity_counts(nums, total)))

# render job must match the trigger job for parity AND eta
for jobval, name in ((None, "None"), ("RENDER-U3", "other"), ("", "empty"),
                     (True, "bool"), (2748, "number")):
    r = dict(RENDER_MET, job=jobval)
    stt = focus.trigger_state(preview(trigger=dict(STRUCT)),
                              reg(preview(trigger=dict(STRUCT))), r, NOW)
    check(f"render job {name}: parity unproven, unmet, no ETA, named",
          stt["state"] == "unmet" and stt["eta"] is None
          and "parity unproven" in stt["detail"], str(stt))
r = {k: v for k, v in RENDER_MET.items() if k != "job"}
check("render job missing: parity unproven",
      state("pass_a_complete", "running", r) == "unmet")

# numeric field x bad value: never met, never crash, ETA None or finite
BADNUM = (math.inf, -math.inf, math.nan, True, False, 1.5, -1, "2748", None, 10**400, -10**400)
for field in ("total", "odd_done", "even_done", "done", "s_per_frame", "last_frame_t"):
    for bad in BADNUM:
        for cond, base in (("pass_a_complete", RENDER_MET),
                           ("pass_b_complete", dict(RENDER_MET, even_done=1374)),
                           ("render_complete", dict(RENDER_MET, even_done=1374, done=2748))):
            rr = dict(base, **{field: bad})
            try:
                stt = focus.trigger_state(preview(trigger={"job": "RENDER-U2", "condition": cond}),
                                          reg(preview(trigger={"job": "RENDER-U2", "condition": cond})),
                                          rr, NOW)
                pv = focus.preview_state(reg(preview(trigger={"job": "RENDER-U2", "condition": cond})),
                                         rr, NOW)
                okk = (stt["eta"] is None or math.isfinite(stt["eta"])) and pv["job"] == "OPS-DAILIES-0910"
                # the field that proves this condition, corrupted, must not read met
                proves = {"pass_a_complete": "odd_done", "pass_b_complete": "even_done",
                          "render_complete": None}[cond]
                if field == "total" or field == proves or (cond == "render_complete" and field in ("odd_done", "even_done")):
                    okk = okk and stt["state"] == "unmet"
            except Exception as e:  # unnamed crash is the defect
                okk, stt = False, f"CRASH {type(e).__name__} {e}"
            lab = "huge-int" if isinstance(bad, int) and abs(bad) > 10**6 else repr(bad)
            check(f"numeric {field}={lab} x {cond}: fail closed, no crash", okk, str(stt)[:200])
# over-range counts (stale extras in the dict) fail closed, not met
for field, val, cond in (("odd_done", 1375, "pass_a_complete"),
                         ("odd_done", 2000, "pass_a_complete"),
                         ("even_done", 1375, "render_complete"),
                         ("done", 2749, "render_complete")):
    rr = dict(RENDER_MET, even_done=1374, done=2748); rr[field] = val
    check(f"over-range {field}={val} unmet ({cond})",
          state(cond, "running", rr) == "unmet")
check("rate inf/nan unmet preview_state: ETA unknown, no crash",
      "ETA unknown" in focus.preview_state(
          reg(preview(trigger=dict(STRUCT))),
          dict(RENDER_UNMET, s_per_frame=math.inf), NOW)["evidence"]
      and "ETA unknown" in focus.preview_state(
          reg(preview(trigger=dict(STRUCT))),
          dict(RENDER_UNMET, s_per_frame=math.nan), NOW)["evidence"])

# preview_job: explicit marker only, never shadowed by a mention
shadow = {"id": "SYS-PREVIEW-CHECK", "type": "build", "unit": "U2", "status": "held",
          "task": "check preview code", "hold": "x",
          "trigger": {"job": "RENDER-U2", "condition": "job_done"}}
r = reg(preview(trigger=dict(STRUCT)), extra=[shadow])
r["jobs"] = [r["jobs"][0], shadow] + r["jobs"][1:]
check("preview-mentioning held job with trigger does not shadow marked delivery job",
      focus.preview_job(r)["id"] == "OPS-DAILIES-0910")
check("unmarked preview-mentioning job alone: no preview job",
      focus.preview_job(reg(extra=[shadow])) is None)
for mark, name in ((1, "1"), ("true", "string"), (None, "None")):
    check(f"preview_delivery={name} is not the marker",
          focus.preview_job(reg(preview(trigger=dict(STRUCT), preview_delivery=mark))) is None)
check("marked job selected even when task never mentions preview",
      focus.preview_job(reg(preview(trigger=dict(STRUCT), task="send the daily")))["id"]
      == "OPS-DAILIES-0910")
check("marked done job not live; marked held wins over marked scheduled",
      focus.preview_job(reg(preview(trigger=dict(STRUCT), status="done"))) is None
      and focus.preview_job(reg(preview(trigger=dict(STRUCT)),
                                extra=[dict(preview(trigger=dict(STRUCT)),
                                            id="OPS-DAILIES-2", status="scheduled")]))["id"]
      == "OPS-DAILIES-0910")


# ---- round 3: huge ints, total binding, marker ranking ----
check("stats_from_mtimes huge/str total: no crash, no finish",
      renderstat.stats_from_mtimes([1, 2, 3, 4], 10**400)["finish"] is None
      and renderstat.stats_from_mtimes([1, 2, 3, 4], "2748")["finish"] is None)
for cond, base in (("pass_a_complete", RENDER_MET),
                   ("pass_b_complete", dict(RENDER_MET, even_done=1374)),
                   ("render_complete", dict(RENDER_MET, even_done=1374, done=2748))):
    wrong = dict(base, total=2, odd_done=1, even_done=1, done=2)
    stt = focus.trigger_state(preview(trigger={"job": "RENDER-U2", "condition": cond}),
                              reg(preview(trigger={"job": "RENDER-U2", "condition": cond})),
                              wrong, NOW)
    check(f"wrong-total evidence unmet by name, no ETA ({cond})",
          stt["state"] == "unmet" and stt["eta"] is None
          and "render_total" in stt["detail"], str(stt))
    for rt, name in (("MISSING", "missing"), (True, "bool"), (2748.5, "fraction"),
                     (10**400, "huge-int"), ("2748", "str"), (2747, "off-by-one"),
                     (0, "zero"), (-2748, "negative")):
        rr = reg(preview(trigger={"job": "RENDER-U2", "condition": cond}),
                 render_total=rt)
        stt = focus.trigger_state(rr["jobs"][-1], rr, base, NOW)
        check(f"render_total {name} unmet by name ({cond})",
              stt["state"] == "unmet" and "render_total" in stt["detail"],
              str(stt)[:200])
for a, b, want in (("running", "held", "running"), ("held", "running", "running"),
                   ("code-done", "held", "code-done"),
                   ("running", "code-done", "running"),
                   ("held", "scheduled", "held"),
                   ("scheduled", "waiting_blender_admission", "scheduled")):
    ja = dict(preview(trigger=dict(STRUCT)), id="OPS-A", status=a)
    jb = dict(preview(trigger=dict(STRUCT)), id="OPS-B", status=b)
    got = focus.preview_job(reg(extra=[ja, jb]))
    check(f"preview markers {a} vs {b}: {want} wins",
          got["status"] == want, str(got))

# ---- malformed triggers fail closed, by name, at state and write edge ----
BAD = ["pass_a_complete", {"job": "RENDER-U2"}, {"condition": "job_done"},
       {"job": "RENDER-U2", "condition": "PASS_A_COMPLETE"},
       {"job": "RENDER-U2", "condition": "job_done", "eta": "17:00"},
       {"job": "NOPE", "condition": "job_done"},
       {"job": "OPS-DAILIES-0910", "condition": "job_done"},
       {"job": " RENDER-U2 ", "condition": "job_done"},
       {"job": True, "condition": "job_done"},
       {"job": "RENDER-U2", "condition": None}, None.__class__]
for bad in BAD[:-1]:
    r = reg(preview(trigger=copy.deepcopy(bad)))
    check(f"malformed trigger {bad!r} unmet + named",
          focus.trigger_state(r["jobs"][-1], r, RENDER_MET, NOW)["state"] == "malformed"
          and focus.ready_jobs(r, RENDER_MET) == [])
    try:
        jobsdb.validate({"requests": [], "jobs": r["jobs"]})
        check(f"jobsdb refuses malformed trigger {bad!r}", False)
    except ValueError as e:
        check(f"jobsdb refuses malformed trigger {bad!r}", "trigger" in str(e), str(e))
jobsdb.validate({"requests": [], "jobs": reg(preview(trigger=dict(STRUCT)))["jobs"]})
check("jobsdb accepts structured trigger", True)

# ---- constraint panel agrees with drift (one preview_state) ----
m = cp.metrics(reg(preview(trigger=dict(STRUCT))), [], NOW, live=True,
               render=dict(RENDER_UNMET), daily={"t": NOW - 90 * 60, "what": "x"})
d = cp.diag(m, working=True)
check("constraint diag unmet: names job+ETA, no DO NOW",
      any("OPS-DAILIES-0910" in x["problem"] and "ETA ~" in x["problem"]
          and not x["change"].startswith("DO NOW") for x in d), str(d))
check("constraint Ready counts met trigger only",
      cp.ready(r_met, RENDER_MET) == 1 and cp.ready(r_met, RENDER_UNMET) == 0)

# ---- known-bad catalogue on the trigger validator (worker_build self-probe) ----
NA = ("declared_evidence_skipped", "duplicate_keep_last", "bool_fraction_as_int",
      "nonfinite_value", "boundary_and_span",
      "one_side_only", "identity_swap_count_preserving",
      "malformed_mixed_entries", "timestamp_value", "tolerance_perturbation",
      "matrix_improper", "wrong_container",
      "extent_vs_origin")   # trigger is two strings: no lists/matrices/extents;
      # numeric shapes (bool/nonfinite/boundary/timestamp) run on the render
      # dict below -- the predicate consumes those numbers too (round 2)
rep = kb.assert_all_fail(
    lambda t: not focus.trigger_problems(t, {"RENDER-U2"}, "OPS-DAILIES-0910"),
    dict(STRUCT), allow_not_applicable=NA)
check(f"known-bad catalogue: {sum(v['mutants'] for v in rep.values())} mutants killed, "
      f"{len(NA)} shapes not applicable named", True)

# known-bad catalogue on the render dict the predicate consumes: base is
# the unmet pass-A shape; check = unmet with the exact finite ETA naming
# the marked job. Mutating total/odd/rate/time/job must break it.
def _render_check(rr):
    pv = focus.preview_state(reg(preview(trigger=dict(STRUCT))), rr, NOW)
    return (pv["job"] == "OPS-DAILIES-0910" and pv["state"] == "unmet"
            and "invalid" not in pv["evidence"]
            and pv["eta"] is not None and math.isfinite(pv["eta"])
            and abs(pv["eta"] - (NOW - 3600 + 6.5 * (1374 - 200))) < 1e-6)
# numeric shapes (bool/nonfinite/boundary/tolerance) DO apply here and
# must kill; the rest have no site in a flat numeric dict (named, with
# the trigger-validator run above covering the string shapes).
NA2 = ("boundary_and_span", "declared_evidence_skipped", "duplicate_keep_last",
       "extent_vs_origin", "identity_swap_count_preserving",
       "malformed_mixed_entries", "matrix_improper", "one_side_only",
       "timestamp_value", "wrong_container")
# done/even_done are not consumed by a pass-A trigger (pass B and
# render_complete consume them, enumerated above): deleting/renaming/
# validly mutating them is equivalent here; present-but-invalid values
# are killed by the invalid-evidence check. Extra keys in the internal
# render dict are ignored by design (it is not a declaration).
ALLOW2 = {(sh, lab): "done/even_done not consumed by pass-A trigger; "
                     "consumed by pass_b/render_complete enumeration above"
          for sh, labs in (("missing_vs_empty", ("done deleted", "even_done deleted")),
                           ("enum_and_spelling", ("done key renamed (typo)",
                                                  "even_done key renamed (typo)")),
                           ("set_equality_both_ways", ("done container/entry deleted",
                                                       "even_done container/entry deleted")),
                           )
          for lab in labs}
ALLOW2[("set_equality_both_ways", "<root> extra entry invented")] = \
    "internal render dict, extra keys ignored by design"
rep2 = kb.assert_all_fail(_render_check,
                          dict(RENDER_UNMET, last_frame_t=NOW - 3600),
                          allow_not_applicable=NA2, allow_surviving=ALLOW2)
check(f"known-bad catalogue render dict: "
      f"{sum(v['mutants'] for v in rep2.values())} mutants killed, "
      f"{len(NA2)} shapes not applicable named", True)

# ---- live register shape ----
live = jobsdb.read()
ops = [j for j in live["jobs"] if j["id"] == "OPS-DAILIES-0910"]
check("live OPS-DAILIES-0910 carries structured pass-A trigger + marker",
      ops and ops[0].get("trigger") == STRUCT
      and ops[0].get("preview_delivery") is True, str(ops))
# SYS-CI-GREEN-U3: OPS-DAILIES-0910 delivered the Unit 2 preview at 16:22 and is
# done, so it is (correctly) no longer the live preview job; the old assertion
# froze the 09:10-16:22 register shape. Expected is now derived independently
# from the live register: the marked job in a live status, ranked running >
# code-done > held > scheduled > waiting_blender_admission, register order on
# ties; None when no marked job is live.
_LIVE_RANK = {"running": 0, "code-done": 1, "held": 2, "scheduled": 3,
              "waiting_blender_admission": 4}
def _expect_preview(reg):
    best = None
    for i, j in enumerate(reg["jobs"]):
        if j.get("preview_delivery") is True and j.get("status") in _LIVE_RANK:
            k = (_LIVE_RANK[j["status"]], i)
            if best is None or k < best[0]:
                best = (k, j["id"])
    return best[1] if best else None
_got = focus.preview_state(live, RENDER_UNMET, NOW)["job"]
check(f"live preview_state names the live marked job ({_expect_preview(live)})",
      _got == _expect_preview(live), str(_got))
# Done delivery job is never named (the 16:22 shape), and the original
# held-awaiting-pass-A shape still names it (fixture copy of the live job).
import copy as _copy
for _st, _want in (("done", None), ("superseded", None), ("held", "OPS-DAILIES-0910"),
                   ("running", "OPS-DAILIES-0910"), ("scheduled", "OPS-DAILIES-0910")):
    _fx = {"jobs": [_copy.deepcopy(j) for j in live["jobs"] if j["id"] == "OPS-DAILIES-0910"]}
    for j in _fx["jobs"]:
        j["status"] = _st
    _g = focus.preview_state(_fx, RENDER_UNMET, NOW)["job"]
    check(f"OPS-DAILIES-0910 status {_st} -> preview job {_want}", _g == _want, str(_g))

print(f"{sum(ok)}/{len(ok)} " + ("ALL PASS" if all(ok) else "FAILED"))
sys.exit(0 if all(ok) else 1)
