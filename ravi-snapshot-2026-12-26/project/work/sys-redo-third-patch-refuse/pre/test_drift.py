"""Known-good / known-bad proof for every drift rule (check-proof rule, SOUL.md Dec 25 01:15).
A rule may report on the dashboard only if it passes its good case and fails its bad case.
Run: python3 test_drift.py   (prints ALL PASS or the failing rule)"""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import drift_check as D

NOW = D.parse_t("2026-12-25T02:00")
SK = os.path.expanduser("~/workspace/custom-skills/worker_ops/SKILL.md")


def job(i, **kw):
    # claim_proof: a running register job must carry one
    # (SYS-REGISTER-CLAIMPROOF-AT-ENTRY); the fixture models a real entry.
    j = {"id": i, "type": "build", "status": "running", "worker": "abc", "est_min": 10,
         "skills": [SK], "started_at": "2026-12-25T01:55", "unit": "U1",
         "claim_proof": {"scope": "single", "boundary": "fixture job only; out of scope: everything else",
                         "reference": "fixture reference", "known_bad": "fixture known bad",
                         "live_shape": "fixture live shape"}}
    j.update(kw)
    return j


def ctx(jobs=(), chat=(), dailies=None, promises=None, state=None, live=True, render=None, texts=None, ledger=(), reg=None, admit=None, workers=None, voice_outages=None):
    return {"reg": reg if reg is not None else {"focus": {"unit": "U1"}, "jobs": list(jobs)}, "chat": list(chat),
            "voice_outages": voice_outages,
            "dailies": dailies if dailies is not None else {"items": [{"t": NOW - 600}]},
            "promises": promises or {}, "state": state or {}, "now": NOW, "blender_live": live,
            "render": render or {}, "texts": texts or {}, "ledger": list(ledger), "admit": admit, "workers": workers}


_ADMIT_H = "a" * 64


def _admit_proof(**kw):
    a = {"unit": "U1", "gate": {"result": "PASS", "blend_sha256": _ADMIT_H},
         "compare": {"verdict": "PASS", "n_fails": 0, "fails": [],
                     "gate_binding": {"blend_sha256": _ADMIT_H}},
         "blend_sha256": _ADMIT_H, "proven_at": NOW - 3600}
    a.update(kw)
    return a


CASES = {
    "r_voice": (ctx(chat=[{"role": "assistant", "kind": "message", "t": "2026-12-25T01:58:41", "text": "Your yes to both is in"},
                          {"role": "assistant", "kind": "voice", "t": "2026-12-25T01:58:42", "text": "Voice note: rule changes saved"},
                          {"role": "assistant", "t": "2026-12-25T01:59", "text": "Done. ![Voice](sandbox://x/v.mp3)"}]),
                ctx(chat=[{"role": "assistant", "kind": "message", "t": "2026-12-25T01:58", "text": "Done, no audio here."},
                        {"role": "assistant", "kind": "voice", "t": "2026-12-25T01:40", "text": "Voice note: an older one"}])),
    "r_focus": (ctx([job("U1-A"), job("DASH-X", type="ops", unit=None)]), ctx([job("FA-J3", unit="U5")])),
    "r_wip": (ctx([job("U1-A"), job("U1-B"), job("U1-C")]),
              ctx([job(f"U1-{c}", status="scheduled") for c in "ABCDEFG"] + [job("U1-Z")])),
    "r_hygiene": (ctx([job("U1-A")]), ctx([job("U1-A", skills=["custom-skills/nope/SKILL.md"], est_min=None)])),
    "r_verdict": (ctx([job("U1-X", status="done", method_verdict="right way"),
                       job("REV-X", type="review", status="done", method_verdict="right", review_of=["U1-X"])]),
                  ctx([job("U1-X", status="done"),
                       job("REV-X", type="review", status="done", method_verdict="right", task="Review U1-X")])),
    "r_unsure": (ctx([job("J10", status="held", method_verdict="unsure", held_reason="waits for the Unit 4 turn")], state={"unsure_baseline": ["J10"]}),
                 ctx([job("U1-NEW", status="done", method_verdict="unsure")], state={"unsure_baseline": ["J10"]})),
    # SYS-RENDER-ADMISSION-DEPS: render deps name only the film-proven gate;
    # the check-code review runs in parallel, never as a dep (good), and the
    # live 13:27 shape (running render naming running REV-U2-COMPARE-3, gate
    # done with that dep unmet) fires by name (bad).
    "r_render_deps": (ctx([job("RENDER-U2", depends_on=["GATE-U2-PRERENDER"]),
                           job("GATE-U2-PRERENDER", type="ops", status="done", depends_on=[]),
                           job("REV-U2-COMPARE-3", type="review", depends_on=["U2-COMPARE-3"]),
                           job("U2-COMPARE-3", status="code-done")]),
                      ctx([job("RENDER-U2", depends_on=["REV-U2-COMPARE-3", "GATE-U2-PRERENDER"]),
                           job("GATE-U2-PRERENDER", type="ops", status="done",
                               depends_on=["REV-U2-COMPARE-3"]),
                           job("REV-U2-COMPARE-3", type="review")])),
    "r_overrun": (ctx([job("U1-A", started_at="2026-12-25T01:45", est_min=10)]),
                  ctx([job("U1-A", started_at="2026-12-25T01:30", est_min=10)])),
    # REV-ROLES defect 9: only Blender work waiting counts (a running code job never does)
    "r_constraint": (ctx([job("U1-A"), job("U1-Q", status="waiting_blender_admission")], live=True),
                     ctx([job("U1-Q", status="waiting_blender_admission")], live=False)),
    "r_dailies": (ctx([job("U1-A")], dailies={"items": [{"t": NOW - 1800}]}),
                  ctx([job("U1-A")], dailies={"items": [{"t": NOW - 5400}]})),
    # SYS-ESTIMATE-DONE-PROMISE: judged only while open and bound to the
    # live render target's job; done/closed and other-job estimates are not.
    "r_estimate": (ctx(promises={"items": [{"id": "E-U1", "kind": "estimate", "tracks": "render", "status": "open",
                                            "job": "RENDER-U1", "what": "U1 render", "told_finish": "2026-12-25T05:00"}]},
                       render={"finish": D.parse_t("2026-12-25T05:10"), "job": "RENDER-U1"}),
                   ctx(promises={"items": [{"id": "E-U1", "kind": "estimate", "tracks": "render", "status": "open",
                                            "job": "RENDER-U1", "what": "U1 render", "told_finish": "2026-12-25T04:25"}]},
                       render={"finish": D.parse_t("2026-12-25T05:00"), "job": "RENDER-U1"},
                       state={"estimate_off": {"E-U1@2026-12-25T04:25": 1}})),   # 2nd consecutive run off (hysteresis)
    "r_promises": (ctx(promises={"items": [{"kind": "promise", "what": "preview", "t": "2026-12-25T01:58", "due": "2026-12-25T02:30"}]}),
                   ctx(promises={"items": [{"kind": "promise", "what": "preview", "t": "2026-12-25T01:00", "due": "2026-12-25T01:30"}]})),
    "r_ledger": (ctx([job("U1-A", request="H130"), job("FA-J3", status="held", held_reason="waits for the Unit 5 turn", request="H105")],
                     ledger=D.parse_ledger("| 143 | Dec 25 01:56 | drift check | running | H130; building |\n"
                                           "| 107 | Dec 24 20:24 | grids | running | H105 audit |\n"
                                           "| 50 | Dec 23 | locks | waiting-on-Hadi | none |\n")),
                 ctx([job("U1-A", status="done", request="H130")],
                     ledger=D.parse_ledger("| 143 | Dec 25 01:56 | drift check | running | H130; building |\n"
                                           "| 52 | Dec 23 14:28 | cadence | scheduled | per mode |\n"))),
    "r_vocab": (ctx([job("U1-A"), job("U2-B", status="held", held_reason="waits for its unit turn")]),
                ctx([job("U1-A", status="applied"), job("U2-B", status="held")])),
    # SYS-DEAD-WORKER-HELD-STATE: a running job whose worker is finished
    # in workers.json is named; a live or absent worker is not a death.
    "r_dead_worker": (ctx([job("U1-A", worker="e07a5785-cf75-4957-a44c-5d57448199c9")],
                          workers={"workers": [{"id": "e07a5785", "status": "running"}]}),
                      ctx([job("U1-A", worker="e07a5785-cf75-4957-a44c-5d57448199c9")],
                          workers={"workers": [{"id": "e07a5785", "status": "done"}]})),
    "r_mix": (ctx([job("U1-V1", kind="video"), job("U1-V2", kind="video"), job("U1-V3", kind="video"),
                   job("U1-S1", kind="system"), job("U1-S2", kind="system")]),
              ctx([job("U1-V1", kind="video"), job("U1-S1", kind="system"), job("U1-S2", kind="system"),
                   job("U1-V9", kind="video", status="scheduled",
                       claim_proof={"scope": "single", "boundary":
                           "One named Unit 1 fix only. Out of scope: all else."})])),
    # SYS-REDO-CHAIN-CAP: 2 shortcuts never fire; the 3rd stops the chain
    "r_redo_chain": (ctx([job("U1-CHAIN", status="superseded", method_verdict="shortcut"),
                          job("U1-CHAIN-2", status="superseded", method_verdict="shortcut (superseded)"),
                          job("U1-CHAIN-3", status="scheduled")]),
                     ctx([job("U1-CHAIN", status="superseded", method_verdict="shortcut"),
                          job("U1-CHAIN-2", status="superseded", method_verdict="shortcut"),
                          job("U1-CHAIN-3", status="superseded", method_verdict="shortcut"),
                          job("U1-CHAIN-4", status="scheduled")])),
    # SYS-FOCUS-ADVANCE: live shape after the 05:43 fix is silent; the 05:39
    # stale shape (focus U1 locked 05:16, RENDER-S1 done named running) fires once
    "r_focus_advance": (ctx(reg={"focus": {"unit": "U2", "allowed_units": ["U2", "U3"]},
                                 "deliverables": {"locked_units": [{"unit": 1, "name": "Unit 1 GEN",
                                                                    "locked": "2026-12-25T05:16:11-05:00"}]},
                                 "blender_slot_order": ["kit/ci.py green run (no Blender; gate before any Unit 2 session)",
                                                        "U2-GEN-BUILD (includes U2-VERIFY-COMP-LINKS read of FIX1 reference)",
                                                        "RENDER-U2 two-pass preview (odd frames first)"],
                                 "jobs": [job("U2-GEN-BUILD", status="scheduled"), job("RENDER-U2", status="scheduled")]}),
                        ctx(reg={"focus": {"unit": "U1"},
                                 "deliverables": {"locked_units": [{"unit": 1, "name": "Unit 1 GEN",
                                                                    "locked": "2026-12-25T05:16:11-05:00"}]},
                                 "blender_slot_order": ["RENDER-S1 (running, Unit 1 full render)"],
                                 "jobs": [job("RENDER-S1", status="done")]})),
    # SYS-ADMIT-RULE: proven film + render running is silent; proven +
    # render scheduled + slot idle past 10 min orders admission.
    "r_admit": (ctx([job("RENDER-U1", status="running")], live=False, admit=_admit_proof()),
                ctx([job("RENDER-U1", status="scheduled")], live=False, admit=_admit_proof())),
    "r_contra": (ctx(texts={"/x/AGENTS.md": "- at least three workers when >=3 independent current-unit jobs exist, WIP cap 6\n"
                                           "- stream-copy untouched units only when tagged BT.709\n"}),
                 ctx(texts={"/x/AGENTS.md": "- at least three workers running whenever parallel jobs exist\n"
                                           "- stream-copy untouched units into the join\n"})),
}


def _focus_advance_table(fails):
    """SYS-FOCUS-ADVANCE enumeration: focus locked/unlocked x slot named-job
    status (every register status + missing + no marker + negated) x marker
    spellings x locked_units/focus.unit shapes. Exactly one finding when
    either shape is stale, none otherwise; malformed shapes never raise."""
    def reg(focus_unit="U2", locked=({"unit": 1, "name": "Unit 1 GEN"},),
            slot=("RENDER-S1 (running, Unit 1 full render)",), status="done"):
        return {"focus": {"unit": focus_unit}, "deliverables": {"locked_units": list(locked)},
                "blender_slot_order": list(slot), "jobs": [job("RENDER-S1", status=status)]}
    def n(r):
        return len(D.r_focus_advance(ctx(reg=r)))
    # slot status dimension: only a truly running job may be named running
    for st in sorted(D.STATUSES):
        want = 0 if st == "running" else 1
        if n(reg(status=st)) != want:
            fails.append(f"r_focus_advance: slot job status {st} -> {n(reg(status=st))} findings, want {want}")
    if n(reg(slot=["NOPE-1 (running, x)"])) != 0:
        fails.append("r_focus_advance: slot entry naming no register job fired")
    if n(reg(slot=["kit/ci.py green run (no Blender; gate)"])) != 0:
        fails.append("r_focus_advance: kit/ci.py gate entry fired")
    if n(reg(slot=["RENDER-S1 (done 04:26)"])) != 0:
        fails.append("r_focus_advance: done job named without running marker fired")
    for e in ("RENDER-S1 (not running)", "RENDER-S1 (no longer running)", "RENDER-S1 was running",
              "RENDER-S1 (running after the gate)", "RENDER-S1 (never running)",
              "RENDER-S1 (isn't running)", "RENDER-S1 is not running", "RENDER-S1 (not yet running)",
              "RENDER-S1 is not yet running", "RENDER-S1 isn't yet running",
              "RENDER-S1 (still not running)", "RENDER-S1 (not still running)",
              "RENDER-S1 was still running", "RENDER-S1 is running tomorrow",
              "RENDER-S1 (still running after the gate)", "RENDER-S1 (now running tomorrow)",
              "RENDER-S1 (running next)", "RENDER-S1 (running later)", "RENDER-S1 will be running",
              "RENDER-S1 running"):
        if n(reg(slot=[e])) != 0:
            fails.append(f"r_focus_advance: negated/future marker fired: {e}")
    # marker grid (SYS-FOCUS-ADVANCE-2): opener x aux/adverb x closer, every
    # cell fires on a done job; bare named "JOB is ... running" likewise
    for opener in ("(", "[", "{", ": ", "; ", "- ", "— ", "– "):
        for aux in ("", "still ", "currently ", "now ", "is ", "is still ",
                    "is currently ", "is now "):
            for closer in (")", "]", "}", ",", ":", ";", ".", "!", "?", "",
                           " now)", " since 05:00)"):
                e = f"RENDER-S1 {opener}{aux}running{closer}"
                if n(reg(slot=[e])) != 1:
                    fails.append(f"r_focus_advance: marker spelling missed: {e}")
    for aux in ("", "still ", "currently ", "now "):
        for closer in ("", ".", "!", ",", " now", " since 05:00"):
            e = f"RENDER-S1 is {aux}running{closer}"
            if n(reg(slot=[e])) != 1:
                fails.append(f"r_focus_advance: bare is-running missed: {e}")
    # position + attribution: any entry, first named job is the session
    if n(reg(slot=["U2-GEN-BUILD (next)", "RENDER-S1 (running, x)"])) != 1:
        fails.append("r_focus_advance: non-head stale slot entry missed")
    r = reg(slot=["RENDER-S1 (running, includes U2-X)"], status="running")
    r["jobs"].append(job("U2-X", status="done"))
    if n(r) != 0:
        fails.append("r_focus_advance: later note id attributed over the named session")
    # focus dimension x locked_units shapes x focus.unit shapes
    for locked in ([{"unit": 1}], ["U1"], [{"name": "Unit 1 GEN"}], [1]):
        for fu in ("U1", "Unit 1", 1):
            if n(reg(focus_unit=fu, locked=locked, slot=[])) != 1:
                fails.append(f"r_focus_advance: locked focus missed fu={fu!r} locked={locked!r}")
        if n(reg(focus_unit="U2", locked=locked, slot=[])) != 0:
            fails.append(f"r_focus_advance: unlocked focus fired locked={locked!r}")
    # both stale shapes = one finding (one register edit fixes both)
    if n(reg(focus_unit="U1")) != 1:
        fails.append("r_focus_advance: focus+slot stale must be exactly one finding")
    # allowed_units moving on does not clear a locked primary focus
    r = reg(focus_unit="U1", slot=[]); r["focus"]["allowed_units"] = ["U2", "U3"]
    if n(r) != 1:
        fails.append("r_focus_advance: locked primary focus cleared by allowed_units")
    # bools never parse at any nesting (bool is int: [True] is not U1)
    for fu in (True, [True], [[True]], [False], [True, "U2"]):
        if n(reg(focus_unit=fu, slot=[])) != 0:
            fails.append(f"r_focus_advance: bool focus parsed fu={fu!r}")
    if n(reg(focus_unit=[True, "U1"], slot=[])) != 1:
        fails.append("r_focus_advance: real U1 beside a bool missed")
    for locked in ([True], [{"unit": [True]}], [{"unit": [[True]]}],
                   [{"unit": None, "name": True}], [{"unit": None, "name": [True]}]):
        if n(reg(focus_unit="U1", locked=locked, slot=[])) != 0:
            fails.append(f"r_focus_advance: bool locked parsed locked={locked!r}")
    if n(reg(focus_unit="U2", locked=[{"unit": [True, 2]}], slot=[])) != 1:
        fails.append("r_focus_advance: real locked U2 beside a bool missed")
    # locked dict unit None (or missing) falls back to name
    for locked in ([{"unit": None, "name": "Unit 2 GEN"}], [{"name": "Unit 2 GEN"}]):
        if n(reg(focus_unit="U2", locked=locked, slot=[])) != 1:
            fails.append(f"r_focus_advance: unit-None name fallback missed locked={locked!r}")
        if n(reg(focus_unit="U1", locked=locked, slot=[])) != 0:
            fails.append(f"r_focus_advance: unit-None fallback fired wrong unit locked={locked!r}")
    r = reg(focus_unit="U2", slot=[])
    r["deliverables"] = {"locked_units": {"unit": None, "name": "Unit 2 GEN"}}
    if n(r) != 1:
        fails.append("r_focus_advance: single-dict locked unit-None fallback missed")
    # malformed shapes: silent, never raise (every field the rule reads)
    malformed = [({}, 0), (None, 0), ([], 0), ("x", 0), (7, 0),
                 ({"focus": None}, 0),
                 ({"focus": {"unit": True}, "deliverables": None,
                   "blender_slot_order": None, "jobs": []}, 0),
                 ({"focus": "U1", "deliverables": {"locked_units": "U1"},
                   "blender_slot_order": "RENDER-S1 (running, x)",
                   "jobs": [job("RENDER-S1", status="done")]}, 1),
                 ({"blender_slot_order": [None, 7, {"job": "RENDER-S1"}], "jobs": []}, 0)]
    for jobs in ("RENDER-S1", {"RENDER-S1": {"status": "done"}}, [None], [7], ["x"],
                 [{"id": 7, "status": "done"}], [{"id": None, "status": "done"}],
                 [{"id": ["RENDER-S1"], "status": "done"}]):
        malformed.append(({"focus": {"unit": "U2"},
                           "deliverables": {"locked_units": [{"unit": 1}]},
                           "blender_slot_order": ["RENDER-S1 (running, x)"],
                           "jobs": jobs}, 0))
    # one real done job among malformed entries still fires
    malformed.append(({"focus": {"unit": "U2"},
                       "deliverables": {"locked_units": [{"unit": 1}]},
                       "blender_slot_order": ["RENDER-S1 (running, x)"],
                       "jobs": [None, {"id": 7}, job("RENDER-S1", status="done")]}, 1))
    for d in ("x", [], 7, True, None, {"locked_units": [None, True, [True],
                                                      {"unit": None}]}):
        malformed.append(({"focus": {"unit": "U1"}, "deliverables": d,
                           "blender_slot_order": [], "jobs": []}, 0))
    for r, want in malformed:
        try:
            got = n(r)
        except Exception as e:
            fails.append(f"r_focus_advance: malformed reg raised {e!r}: {r!r}"); continue
        if got != want:
            fails.append(f"r_focus_advance: malformed reg {r!r} -> {got}, want {want}")


def _render_deps_table(fails):
    """SYS-RENDER-ADMISSION-DEPS enumeration: dep target status x type x
    render status, every combination asserted finding-or-clean, plus the
    done-gate unmet-dep table and malformed depends_on shapes."""
    def n(jobs):
        return D.r_render_deps(ctx(jobs))
    statuses = ("scheduled", "waiting_blender_admission", "running", "code-done",
                "done", "superseded", "held")
    open_render = ("scheduled", "waiting_blender_admission", "running", "code-done")
    dep_kinds = {  # name -> (dep job template, allowed as render dep)
        "gate": (dict(id="GATE-U2-PRERENDER", type="ops"), True),
        "evaldump": (dict(id="U2-GEN-EVALDUMP", type="build"), True),
        "review-type": (dict(id="U2-COMPARE-REVIEW", type="review"), False),
        "rev-prefix": (dict(id="REV-U2-COMPARE-3", type="build"), False),
        "rev-gate": (dict(id="REV-GATE-U2-GEN", type="review"), False),
        "build": (dict(id="U2-AUDIO", type="build"), False),
        "recheck-build": (dict(id="INV-U2-RECHECK-5", type="review"), False),
        # SYS-RENDER-ADMISSION-DEPS-2: check-code ids containing GATE are
        # not the film gate; composite review type counts as review.
        "claim-gate": (dict(id="SYS-VIDEO-CLAIM-GATE-2", type="build"), False),
        "rework-gate": (dict(id="SYS-REWORK-GATE-2", type="ops"), False),
        "gate-harden": (dict(id="GATE-harden", type="build"), False),
        "investigate": (dict(id="U2-INVESTIGATE", type="build"), False),
        "gate-composite-review": (dict(id="GATE-X", type="build+review"), False),
        "gate-unknown-type": (dict(id="GATE-U2-PRERENDER", type="banana"), False),
    }
    for rs in statuses:
        for kind, (tmpl, allowed) in dep_kinds.items():
            for ds in statuses:
                dep = job(tmpl["id"], type=tmpl["type"], status=ds,
                          **({"hold": "later"} if ds == "held" else {}))
                deps = [tmpl["id"]] if allowed else [tmpl["id"], "GATE-U2-PRERENDER"]
                jobs = [job("RENDER-U2", status=rs, depends_on=deps,
                            **({"hold": "later"} if rs == "held" else {})), dep]
                if not allowed and tmpl["id"] != "GATE-U2-PRERENDER":
                    jobs.append(job("GATE-U2-PRERENDER", type="ops", status="done", depends_on=[]))
                got = n(jobs)
                want = 1 if (rs in open_render and not allowed) else 0
                # a done gate dep job with no deps is clean; the dep itself
                # being a done gate is judged only on its own deps (none here)
                if len(got) != want:
                    fails.append(f"r_render_deps render={rs} dep={kind}/{ds}: "
                                 f"{len(got)} findings, want {want}: {[g['evidence'] for g in got]}")
                if want and got and tmpl["id"] not in got[0]["evidence"]:
                    fails.append(f"r_render_deps render={rs} dep={kind}/{ds}: dep not named")
    # no gate named / unknown dep / duplicates / comma-string form
    for deps, want in (([], 1), (["NOPE-1"], 1), (["GATE-U2-PRERENDER", "GATE-U2-PRERENDER"], 0),
                       ("GATE-U2-PRERENDER", 0), ("GATE-U2-PRERENDER, REV-U2-COMPARE-3", 1),
                       (5, 1), ({"GATE-U2-PRERENDER": 1}, 1), ([42], 1), ([None], 1),
                       (None, 1)):
        jobs = [job("RENDER-U2", depends_on=deps),
                job("GATE-U2-PRERENDER", type="ops", status="done", depends_on=[]),
                job("REV-U2-COMPARE-3", type="review")]
        try:
            got = n(jobs)
        except Exception as e:
            fails.append(f"r_render_deps deps={deps!r} raised {e!r}"); continue
        if len(got) != want:
            fails.append(f"r_render_deps deps={deps!r}: {len(got)} findings, want {want}")
    # scheduled render parked by a hold is not judged until admitted
    if n([job("RENDER-U2", status="scheduled", hold="Unit 3 turn",
              depends_on=["REV-U2-COMPARE-3"]),
          job("REV-U2-COMPARE-3", type="review")]):
        fails.append("r_render_deps: held scheduled render judged")
    # done gate with unmet dep: every dep status, missing dep, gate not done
    for gs in statuses:
        for ds in statuses + ("missing",):
            jobs = [job("GATE-U2-PRERENDER", type="ops", status=gs,
                        depends_on=["REV-U2-COMPARE-3"])]
            if ds != "missing":
                jobs.append(job("REV-U2-COMPARE-3", type="review", status=ds))
            got = n(jobs)
            want = 1 if (gs == "done" and ds not in ("done", "superseded")) else 0
            if len(got) != want:
                fails.append(f"r_render_deps gate={gs} dep={ds}: {len(got)} findings, want {want}")
            if want and got and "REV-U2-COMPARE-3" not in got[0]["evidence"]:
                fails.append(f"r_render_deps gate={gs} dep={ds}: unmet dep not named")

    # SYS-RENDER-ADMISSION-DEPS-2: render spellings judged, lookalikes not.
    gate = job("GATE-U2-PRERENDER", type="ops", status="done", depends_on=[])
    rev = job("REV-U2-COMPARE-3", type="review")
    for rid in ("RENDER-U2", "RENDER-S1", "RENDER-S1-U1", "RU3-render", "U6-render",
                "U3-render", "render-u3", "RENDER-U3-2"):
        for deps, want in ((["GATE-U2-PRERENDER"], 0), (["REV-U2-COMPARE-3"], 1), ([], 1)):
            got = n([job(rid, depends_on=deps), gate, rev])
            if len(got) != want:
                fails.append(f"r_render_deps render-id={rid} deps={deps}: {len(got)}, want {want}")
    for rid in ("RENDER-STATE-EVAL", "RENDER-RECOVER-DEAD", "SYS-RENDER-ADMISSION-DEPS",
                "U1-HIDE-RENDER", "RENDER-SPEED", "U2-RENDER-ROUTE"):
        got = n([job(rid, depends_on=["REV-U2-COMPARE-3"]), rev])
        if got:
            fails.append(f"r_render_deps not-render {rid} judged: {[g['evidence'] for g in got]}")
    # explicit admission_role marker adds identity, never removes grammar
    # identity; unrecognised marker adds nothing (fail closed).
    for j, deps, want in (
            (job("FINAL-U3-PASS", admission_role="render", depends_on=["REV-U2-COMPARE-3"]), None, 1),
            (job("FINAL-U3-PASS", admission_role="render", depends_on=["GATE-U2-PRERENDER"]), None, 0),
            (job("RENDER-U2", admission_role="neither", depends_on=["REV-U2-COMPARE-3"]), None, 1),
            (job("FINAL-U3-PASS", admission_role="banana", depends_on=["REV-U2-COMPARE-3"]), None, 0),
            (job("RENDER-U2", depends_on=["FILM-PROOF-U2"]), None, 0),
            (job("RENDER-U2", depends_on=["SYS-VIDEO-CLAIM-GATE-2"]), None, 1)):
        extra_jobs = [gate, rev, job("FILM-PROOF-U2", type="ops", status="done",
                                     admission_role="film_gate", depends_on=[]),
                      job("SYS-VIDEO-CLAIM-GATE-2", status="done", depends_on=[])]
        got = n([j] + extra_jobs)
        if len(got) != want:
            fails.append(f"r_render_deps marker {j['id']}/{j.get('admission_role')} "
                         f"deps={j['depends_on']}: {len(got)}, want {want}")
    # done check-code GATE id with unmet dep is not a film gate: clean.
    # done film gate depending on itself: unmet, named.
    if n([job("SYS-VIDEO-CLAIM-GATE-2", status="done", depends_on=["REV-U2-COMPARE-3"]), rev]):
        fails.append("r_render_deps: done check-code gate judged as film gate")
    got = n([job("GATE-U2-PRERENDER", type="ops", status="done",
                 depends_on=["GATE-U2-PRERENDER"])])
    if len(got) != 1 or "GATE-U2-PRERENDER" not in got[0]["evidence"]:
        fails.append(f"r_render_deps: done gate self-dep not flagged: {got}")
    # live-spelling enumeration: every live id containing RENDER/GATE/
    # EVALDUMP/PROOF is classified explicitly here; a new such id fails
    # this test until its role is decided, never silently escapes.
    import json as _json
    live_want = {'RU3-proof': 'neither', 'RU3-render': 'render', 'U6-proof': 'neither', 'U6-render': 'render', 'U6-proof2': 'neither', 'GATE-harden': 'neither', 'RENDER-S1': 'render', 'REV-GATE': 'neither', 'GATE-fix2': 'neither', 'GATE-U1': 'film_gate', 'GATE-U2': 'film_gate', 'RENDER-S1-U1': 'render', 'GATE-READER-HIDE': 'neither', 'RENDER-S1-U2': 'render', 'GATE-EVAL': 'neither', 'GATE-U2-FRESH': 'film_gate', 'RENDER-STATE-EVAL': 'neither', 'RENDER-SPEED': 'neither', 'REV-GATE-EVAL': 'neither', 'GATE-EVAL-HOLES': 'neither', 'U1-LETTER-PROOF': 'neither', 'U1-HIDE-RENDER': 'neither', 'GATE-WAIVER-REASON': 'neither', 'U1-GEN-EVALDUMP': 'film_gate', 'U1-RENDER-PREP': 'neither', 'REV-U1-PROOF-LETTERS': 'neither', 'U2-RENDER-ROUTE': 'neither', 'GATE-U2-GEN': 'film_gate', 'RENDER-U2': 'render', 'ASM-LOUDNESS-GATE': 'neither', 'RENDER-RECOVER-DEAD': 'neither', 'REV-RENDER-RECOVER': 'neither', 'SYS-REWORK-GATE': 'neither', 'REV-SYS-REWORK-GATE': 'neither', 'SYS-REWORK-GATE-2': 'neither', 'REV-SYS-REWORK-GATE-2': 'neither', 'CI-GREEN-POSTRENDER': 'neither', 'U2-SPEC-RENDER-PROPS': 'neither', 'REV-U2-SPEC-RENDER-PROPS': 'neither', 'SYS-VIDEO-CLAIM-GATE': 'neither', 'REV-SYS-VIDEO-CLAIM-GATE': 'neither', 'SYS-VIDEO-CLAIM-GATE-2': 'neither', 'REV-SYS-VIDEO-CLAIM-GATE-2': 'neither', 'REV-GATE-U2-GEN': 'neither', 'GATE-U2-GEN-2': 'film_gate', 'REV-GATE-U2-GEN-2': 'neither', 'GATE-U2-GEN-3': 'film_gate', 'REV-GATE-U2-GEN-3': 'neither', 'GATE-U2-PRERENDER': 'film_gate', 'SYS-RENDER-ADMISSION-DEPS': 'neither', 'REV-SYS-RENDER-ADMISSION-DEPS': 'neither', 'SYS-RENDER-ADMISSION-DEPS-2': 'neither', 'REV-SYS-RENDER-ADMISSION-DEPS-2': 'neither', 'SYS-CLAIMPROOF-QUALITY-U3': 'neither', 'SYS-CLAIM-GATE-ENUM-SOURCE': 'neither'}
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "jobs.json")) as fh:
        live_jobs = _json.load(fh)["jobs"]
    # SYS-CI-GREEN-U3: the hand table above is kept as the decided REFERENCE
    # (55 near-miss spellings Ravi/reviewers ruled on); it no longer has to
    # grow per new job. Every live job -- not just substring-selected ids,
    # so marker-only renders like FINAL-U2 / DRAFT-BENCH-RES are judged too --
    # is classified by an independent token-grammar oracle written here
    # (split on '-', not drift_check's regex) and must agree with
    # D._admission_role. The oracle must reproduce every reference row, and a
    # property sweep mutates every live id (case, spaces, -2 suffix, prefixes,
    # extra tokens) and requires oracle == classifier on each mutant.
    # str.isdecimal == Unicode Nd == Python re \\d, matching drift_check's regex.
    def _num(t, pre):
        return t.startswith(pre) and len(t) > len(pre) and t[len(pre):].isdecimal()
    def _toks(i):
        t = str(i).strip().upper().split("-")
        if len(t) > 1 and t[-1].isdecimal():
            t = t[:-1]
        return t
    def _oracle_render_id(i):
        t = _toks(i)
        if len(t) == 2 and t[0] == "RENDER" and (_num(t[1], "U") or _num(t[1], "S")):
            return True
        if len(t) == 3 and t[0] == "RENDER" and _num(t[1], "S") and _num(t[2], "U"):
            return True
        return len(t) == 2 and t[1] == "RENDER" and (_num(t[0], "U") or _num(t[0], "RU"))
    def _oracle_gate_id(i):
        t = _toks(i)
        if len(t) in (2, 3) and t[0] == "GATE" and _num(t[1], "U") and \
                (len(t) == 2 or t[2] in ("GEN", "PRERENDER", "FRESH")):
            return True
        return len(t) == 3 and _num(t[0], "U") and t[1:] == ["GEN", "EVALDUMP"]
    _ORACLE_KNOWN = frozenset(("build", "ops", "research", "publish", "review"))
    def _oracle_types(j):
        # letters-only words of a str type, or of each str entry of a
        # list/tuple type; any other shape gives no words (fail closed).
        v = j.get("type")
        parts = list(v) if isinstance(v, (list, tuple)) else [v]
        words, cur = set(), ""
        for part in parts:
            if not isinstance(part, str):
                continue
            for ch in part.lower() + " ":
                if "a" <= ch <= "z":
                    cur += ch
                else:
                    if cur:
                        words.add(cur)
                    cur = ""
        return words
    def _oracle(j):
        m = j.get("admission_role")
        m = m.strip().lower() if isinstance(m, str) else ""
        if _oracle_render_id(j.get("id", "")) or m == "render" or "render_kind" in j:
            return "render"
        if (_oracle_gate_id(j.get("id", "")) or m == "film_gate"):
            # SYS-CI-GREEN-U3-2: own type rule, never D._type_tokens /
            # D._KNOWN_TYPES / D._is_review_job (REV-SYS-CI-GREEN-U3: 6
            # mutants of those helpers passed when the oracle borrowed them).
            toks = _oracle_types(j)
            is_rev = "review" in toks or str(j.get("id", "")).strip().upper()[:4] == "REV-"
            if toks and not (toks - _ORACLE_KNOWN) and not is_rev:
                return "film_gate"
        return "neither"
    by_id = {lj.get("id"): lj for lj in live_jobs}
    for lid, want in live_want.items():
        lj = by_id.get(lid)
        if lj is None:
            fails.append(f"r_render_deps: reference id {lid} no longer live; update table")
            continue
        if _oracle(lj) != want:
            fails.append(f"r_render_deps: oracle disagrees with reference {lid}: {_oracle(lj)} want {want}")
        if D._admission_role(lj) != want:
            fails.append(f"r_render_deps: live {lid} role {D._admission_role(lj)}, want {want}")
    n_live = 0
    for lj in live_jobs:
        n_live += 1
        if D._admission_role(lj) != _oracle(lj):
            fails.append(f"r_render_deps: live {lj.get('id')} classifier "
                         f"{D._admission_role(lj)} != grammar oracle {_oracle(lj)}")
    if n_live < 100:
        fails.append(f"r_render_deps: live register too small to enumerate ({n_live})")
    muts = (lambda i: i.lower(), lambda i: f" {i} ", lambda i: i + "-2", lambda i: i + "-2-3",
            lambda i: "SYS-" + i, lambda i: "REV-" + i, lambda i: i + "-X", lambda i: i + "-",
            lambda i: i.replace("-", "_"), lambda i: i + "-\u0662")
    for lj in live_jobs:
        base = {k: v for k, v in lj.items() if k not in ("admission_role", "render_kind")}
        for mf in muts:
            mj = dict(base, id=mf(str(lj.get("id", ""))))
            if D._admission_role(mj) != _oracle(mj):
                fails.append(f"r_render_deps: mutant {mj['id']!r} classifier "
                             f"{D._admission_role(mj)} != oracle {_oracle(mj)}")
    # SYS-CI-GREEN-U3-2: decided rows for planned Unit 3 ids and gate-shaped
    # ids with every type / marker spelling (REV-SYS-CI-GREEN-U3 hole: no
    # case gave a gate-shaped id a review type). Each row is a decision, so
    # the oracle and D._admission_role must both equal it.
    U3 = [
        (dict(id="GATE-U3-GEN", type="ops"), "film_gate"),
        (dict(id="GATE-U3-PRERENDER", type="ops"), "film_gate"),
        (dict(id="U3-GEN-EVALDUMP", type="build"), "film_gate"),
        (dict(id="RENDER-U3", type="build"), "render"),
        (dict(id="GATE-U3-DRAFT", type="ops"), "neither"),
        (dict(id="DRAFT-U3-C1", type="build", render_kind="draft"), "render"),
        (dict(id="DRAFT-U3-C1", type="build"), "neither"),
        (dict(id="GATE-U3-GEN", type="review"), "neither"),
        (dict(id="GATE-U3-GEN", type="build+review"), "neither"),
        (dict(id="GATE-U3-GEN", type="research+review"), "neither"),
        (dict(id="GATE-U3-GEN", type="preview"), "neither"),
        (dict(id="GATE-U3-GEN", type="banana"), "neither"),
        (dict(id="GATE-U3-GEN", type=""), "neither"),
        (dict(id="GATE-U3-GEN", type=None), "neither"),
        (dict(id="GATE-U3-GEN", type=["build", "review"]), "neither"),
        (dict(id="GATE-U3-GEN", type=["ops"]), "film_gate"),
        (dict(id="GATE-U3-GEN", type="research+build"), "film_gate"),
        (dict(id="FILM-PROOF-U3", type="ops", admission_role="film_gate"), "film_gate"),
        (dict(id="FILM-PROOF-U3", type="ops", admission_role=" FILM_GATE "), "film_gate"),
        (dict(id="FILM-PROOF-U3", type="review", admission_role="film_gate"), "neither"),
        (dict(id="FILM-PROOF-U3", type="ops", admission_role="banana"), "neither"),
        (dict(id="FINAL-U3-PASS", type="build", admission_role="render"), "render"),
        (dict(id="FINAL-U3-PASS", type="build", admission_role="Render"), "render"),
        (dict(id="FINAL-U3-PASS", type="build", admission_role=" RENDER "), "render"),
    ]
    for j, want in U3:
        o, c = _oracle(j), D._admission_role(j)
        if o != want:
            fails.append(f"r_render_deps: oracle {j!r} -> {o}, decided {want}")
        if c != want:
            fails.append(f"r_render_deps: decided row {j!r} -> {c}, want {want}")
    # mechanical enumeration: gate-shaped / marker ids x type spellings x
    # marker spellings x render_kind; oracle == classifier on every cell.
    # SYS-CI-GREEN-U3-3 (REV-SYS-CI-GREEN-U3-2): padded REV- id, and type
    # spellings mixing known and unknown words / other separators, so an
    # any-known-word gate rule or an unstripped REV- prefix cannot pass.
    e_ids = ("GATE-U3", "GATE-U3-GEN", "GATE-U3-PRERENDER", "GATE-U3-FRESH", "GATE-U3-GEN-2",
             "U3-GEN-EVALDUMP", "GATE-U3-DRAFT", "GATE-X", "FILM-PROOF-U3", "REV-GATE-U3-GEN",
             " REV-GATE-U3-GEN ", " rev-FILM-PROOF-U3", "REVGATE-U3-GEN")
    # SYS-VOCAB-CLOSE (REV-SYS-CI-GREEN-U3-3 holes 1-2): type words a grown
    # _KNOWN_TYPES might add ('test', 'draft') and admission_role
    # near-misses of film_gate/render ('film-gate', 'film_gate_maybe',
    # 'film', ...) join the enumeration; jobsdb.validate now refuses every
    # one of these spellings at the write edge, and the classifier must
    # still decide them 'neither' if one ever appears.
    e_types = ("review", "build+review", "research+review", "preview", "banana", "", None,
               ["build", "review"], ("ops",), "build", "ops", "Build", 7, "__absent__",
               "ops+banana", "build+preview", "banana+ops", "build,ops", "research/build",
               "ops review", "publish", ["ops", "banana"], ["build", 7], "build+", "+ops",
               "test", "draft")
    e_marks = ("__absent__", "film_gate", " FILM_GATE ", "Film_Gate", "render", "Render",
               " render ", "banana", "", None, 3,
               "film-gate", "film_gate_maybe", "film", "FILM GATE", "film gate",
               "not_film_gate", "render-later", "prerender")
    n_cells = 0
    for i in e_ids:
        for t in e_types:
            for m in e_marks:
                for rk in ("__absent__", "draft", "", None):
                    j = {"id": i}
                    if t != "__absent__":
                        j["type"] = t
                    if m != "__absent__":
                        j["admission_role"] = m
                    if rk != "__absent__":
                        # any render_kind value, even empty/None, is render
                        j["render_kind"] = rk
                    n_cells += 1
                    o, c = _oracle(j), D._admission_role(j)
                    if o != c:
                        fails.append(f"r_render_deps: enumeration {j!r} classifier {c} != oracle {o}")
    if n_cells != len(e_ids) * len(e_types) * len(e_marks) * 4:
        fails.append(f"r_render_deps: enumeration ran {n_cells} cells")
    # decided rows for the new spellings (both oracle and classifier must
    # equal the decision, so a shared mistake cannot hide).
    for j, want in (
            (dict(id="GATE-U3-GEN", type="ops+banana"), "neither"),
            (dict(id="GATE-U3-GEN", type="build+preview"), "neither"),
            (dict(id="GATE-U3-GEN", type=["ops", "banana"]), "neither"),
            (dict(id="GATE-U3-GEN", type="build,ops"), "film_gate"),
            (dict(id="GATE-U3-GEN", type="research/build"), "film_gate"),
            (dict(id="GATE-U3-GEN", type="publish"), "film_gate"),
            (dict(id=" REV-GATE-U3-GEN ", type="ops", admission_role="film_gate"), "neither"),
            (dict(id=" REV-GATE-U3-GEN ", type="build"), "neither"),
            (dict(id="U3-FOO-EVALDUMP", type="build"), "neither"),
            (dict(id="U3-GEN-DUMP", type="build"), "neither"),
            # SYS-VOCAB-CLOSE decided rows: marker near-misses and grown
            # known-type words are not film proof; letters glued onto an
            # id part (XU3-RENDER, GATE-U3-GENX, U3-RENDERX) are not the
            # render/gate grammar.
            (dict(id="FILM-PROOF-U3", type="ops", admission_role="film-gate"), "neither"),
            (dict(id="FILM-PROOF-U3", type="ops", admission_role="film_gate_maybe"), "neither"),
            (dict(id="FILM-PROOF-U3", type="ops", admission_role="film"), "neither"),
            (dict(id="GATE-U3-GEN", type="draft"), "neither"),
            (dict(id="GATE-U3-GEN", type="test"), "neither"),
            (dict(id="XU3-RENDER", type="build"), "neither"),
            (dict(id="GATE-U3-GENX", type="ops"), "neither"),
            (dict(id="U3-RENDERX", type="build"), "neither")):
        o, c = _oracle(j), D._admission_role(j)
        if o != want:
            fails.append(f"r_render_deps: oracle {j!r} -> {o}, decided {want}")
        if c != want:
            fails.append(f"r_render_deps: decided row {j!r} -> {c}, want {want}")
    # grammar-slot near-miss ids: each id grammar written as slots; every
    # slot is replaced by each wrong token, dropped, and an extra slot is
    # inserted at every position. The real ids stay in; oracle == classifier
    # on every near miss x type x marker, so a widened slot (U3-FOO-EVALDUMP,
    # GATE-U3-OTHER, RENDER-U3-GEN ...) is decided, not silently accepted.
    grammars = (["GATE", "U3"], ["GATE", "U3", "GEN"], ["GATE", "U3", "PRERENDER"],
                ["GATE", "U3", "FRESH"], ["U3", "GEN", "EVALDUMP"], ["RENDER", "U3"],
                ["RENDER", "S1"], ["RENDER", "S1", "U3"], ["U3", "RENDER"], ["RU3", "RENDER"])
    wrong = ("FOO", "X3", "U", "S", "3", "U3X", "GENX", "DUMP", "GEN", "EVALDUMP", "RENDER",
             "GATE", "U3", "S1", "RU3", "REV", "DRAFT", "")
    near = set()
    for g in grammars:
        near.add("-".join(g)); near.add("-".join(g) + "-2")
        for k in range(len(g)):
            for w in wrong:
                v = g[:k] + [w] + g[k + 1:]
                near.add("-".join(v)); near.add("-".join(v) + "-2")
            near.add("-".join(g[:k] + g[k + 1:]))
            # SYS-VOCAB-CLOSE (REV-SYS-CI-GREEN-U3-3 hole 3): letters glued
            # onto a part, not only whole-part swaps -- insert 'X' at every
            # character position of the slot (XU3-RENDER, GATE-U3-GENX,
            # U3-RENDERX, XGATE-...), and delete each character in turn.
            s = g[k]
            for pos in range(len(s) + 1):
                v = g[:k] + [s[:pos] + "X" + s[pos:]] + g[k + 1:]
                near.add("-".join(v)); near.add("-".join(v) + "-2")
            for pos in range(len(s)):
                v = g[:k] + [s[:pos] + s[pos + 1:]] + g[k + 1:]
                near.add("-".join(v))
        for k in range(len(g) + 1):
            for w in ("FOO", "GEN", "U3", "2"):
                near.add("-".join(g[:k] + [w] + g[k:]))
    n_near = 0
    for i in sorted(near):
        for t in ("ops", "build", "ops+banana", "review", "__absent__"):
            for m in ("__absent__", "film_gate", "render"):
                j = {"id": i}
                if t != "__absent__":
                    j["type"] = t
                if m != "__absent__":
                    j["admission_role"] = m
                n_near += 1
                o, c = _oracle(j), D._admission_role(j)
                if o != c:
                    fails.append(f"r_render_deps: near-miss {j!r} classifier {c} != oracle {o}")
    if len(near) < 400 or n_near != len(near) * 15:
        fails.append(f"r_render_deps: near-miss sweep too small ({len(near)} ids, {n_near} cells)")
    # known-bad: an oracle that is not independent would pass a broken regex;
    # prove the sweep catches a widened render regex and a substring classifier.
    import re as _re
    _orig = D._RENDER_ID
    for bad in (_re.compile(r".*RENDER.*"), _re.compile(r"RENDER-\w+"),
                _re.compile(r"(?:RENDER-(?:U\d+|S\d+(?:-U\d+)?)|R?U\d+-RENDER)(?:-\d+)*")):
        D._RENDER_ID = bad
        try:
            caught = any(D._admission_role(dict(lj, id=mf(str(lj.get("id", ""))))) !=
                         _oracle(dict(lj, id=mf(str(lj.get("id", "")))))
                         for lj in live_jobs for mf in muts + ((lambda i: i),))
        finally:
            D._RENDER_ID = _orig
        if not caught:
            fails.append(f"r_render_deps: oracle sweep missed known-bad regex {bad.pattern}")


def _estimate_table(fails):
    """SYS-ESTIMATE-DONE-PROMISE enumeration: status x job-match x drift
    size, plus kind/tracks spellings, hysteresis, malformed containers and
    numerics. A finding fires only for an open estimate bound to the live
    render target's job, off by >15 min on the 2nd consecutive run; an
    open render estimate naming no job (or a target naming none) is named,
    never silently unjudged and never compared with the wrong render."""
    told = "2026-12-25T04:55"; told_t = D.parse_t(told)
    def est(**kw):
        p = {"id": "E1", "kind": "estimate", "tracks": "render", "status": "open",
             "job": "RENDER-U2", "what": "U2 render", "told_finish": told}
        p.update(kw); return p
    def run(items, off_min=35, render_job="RENDER-U2", streak=1, render_extra=None,
            streak_key=None):
        render = {"finish": told_t + off_min * 60, "job": render_job}
        if render_extra: render.update(render_extra)
        c = ctx(promises={"items": items}, render=render,
                state={"estimate_off": {streak_key or f"E1@{told}": streak}}
                if streak is not None else {})
        return D.r_estimate(c), c
    for status in ("open", "done", "closed", "Open", " open ", "DONE", "Closed", None, "banana", 42, True):
        for jobv in ("RENDER-U2", " RENDER-U2 ", "RENDER-U1", None, "", "  ", 42, True):
            for off in (0, 15, 16, 35, -16, -35):
                f, c = run([est(status=status, job=jobv)], off)
                is_open = isinstance(status, str) and status.strip().lower() == "open"
                named = isinstance(jobv, str) and bool(jobv.strip())
                if is_open and not named:
                    want = 1   # unbound open estimate: named, whatever the drift
                elif is_open and jobv.strip() == "RENDER-U2" and abs(off) > 15:
                    want = 1
                else:
                    want = 0
                if len(f) != want:
                    fails.append(f"r_estimate status={status!r} job={jobv!r} off={off}: "
                                 f"{len(f)} findings, want {want}: {[x['evidence'] for x in f]}")
                if want == 0 and is_open and named and jobv.strip() != "RENDER-U2" and c["_next"]["estimate_off"]:
                    fails.append(f"r_estimate other-job estimate wrote a streak: status={status!r} job={jobv!r}")
    # live shapes (14:34 EST Dec 25): E-0155 done+unnamed vs the U2 render
    # is silent; the preview estimate tracks render-pass-a (told 16:15,
    # pass-A ETA 16:15) and the full estimate tracks render (told 18:00,
    # full finish 18:00) -- neither judged against the other's finish.
    _p1615, _p1800 = D.parse_t("2026-12-25T16:15"), D.parse_t("2026-12-25T18:00")
    live = [est(id="E-0155-U1RENDER", status="done", job=None, what="Unit 1 render",
                told_finish="2026-12-25T04:30"),
            est(id="P-1328-U2-PREVIEW", tracks="render-pass-a", what="U2 preview",
                told_finish="2026-12-25T16:15"),
            est(id="P-1328-U2-FULL", what="U2 full", told_finish="2026-12-25T18:00")]
    f, c = run(live, render_extra={"finish": _p1800, "total": 2748, "odd_done": 1364,
                                   "even_done": 0, "done": 1364, "s_per_frame": 60,
                                   "last_frame_t": _p1615 - 600})
    if f or c["_next"]["estimate_off"] != {
            "P-1328-U2-PREVIEW@pass-a@2026-12-25T16:15": 0,
            "P-1328-U2-FULL@2026-12-25T18:00": 0}:
        fails.append(f"r_estimate live shape: {f} {c['_next']}")
    f, c = run([live[0]], off_min=35)
    if f or c["_next"]["estimate_off"]:
        fails.append(f"r_estimate E-0155 done shape fired or wrote streak: {f} {c['_next']}")
    # kind/tracks: only estimate+render judged; spellings normalised
    for kw, want in (({"kind": "promise"}, 0), ({"kind": "Estimate"}, 1), ({"kind": " estimate "}, 1),
                     ({"kind": None}, 0), ({"tracks": "dashboard"}, 0), ({"tracks": " Render "}, 1),
                     ({"tracks": None}, 0)):
        f, _ = run([est(**kw)])
        if len(f) != want:
            fails.append(f"r_estimate {kw}: {len(f)} findings, want {want}")
    # SYS-PREVIEW-ESTIMATE-PASS tracks x drift: render-pass-a judges
    # against the odd-frame parity ETA, render against the full finish;
    # each cross-judging is a known-bad that must stay silent. Render
    # fixture: full finish told+105 min, pass A 10 odd frames left at
    # 60 s/frame from told (ETA told+10, inside slack).
    def parity(**kw):
        r = {"total": 2748, "odd_done": 1364, "even_done": 0, "done": 1364,
             "s_per_frame": 60, "last_frame_t": told_t}
        r.update(kw); return r
    pa = lambda **kw: est(tracks="render-pass-a", **kw)
    f, c = run([pa()], off_min=105, render_extra=parity())
    if f or c["_next"]["estimate_off"] != {f"E1@pass-a@{told}": 0}:
        fails.append(f"r_estimate pass-a inside slack vs full +105: {f} {c['_next']}")
    f, c = run([est()], off_min=0, render_extra=parity(odd_done=1339))
    if f or c["_next"]["estimate_off"] != {f"E1@{told}": 0}:
        fails.append(f"r_estimate full on time vs pass-a ETA +35: {f} {c['_next']}")
    # pass-A ETA off by 35 (35 odd left): fires on 2nd run, basis named;
    # a streak inherited under the old full key does not count
    f, c = run([pa()], off_min=105, render_extra=parity(odd_done=1339),
               streak_key=f"E1@pass-a@{told}")
    if len(f) != 1 or "pass-A (odd frames) ETA" not in f[0]["evidence"]:
        fails.append(f"r_estimate pass-a ETA +35: {f}")
    f, c = run([pa()], off_min=105, render_extra=parity(odd_done=1339))
    if f or c["_next"]["estimate_off"] != {f"E1@pass-a@{told}": 1}:
        fails.append(f"r_estimate pass-a inherited full streak: {f} {c['_next']}")
    # tracks spellings normalised; unknown render-* named, never silent;
    # non-render tracks silent; done/other-job pass-a silent, no-job named
    for kw, want in (({"tracks": " Render-Pass-A "}, 1), ({"tracks": "render_pass_a"}, 1),
                     ({"tracks": "render pass a"}, 1),
                     ({"tracks": "render-pass-b"}, 1), ({"tracks": "render-preview"}, 1),
                     ({"tracks": "renderx"}, 1), ({"tracks": "preview"}, 0),
                     ({"tracks": "render-pass-a", "status": "done"}, 0),
                     ({"tracks": "render-pass-a", "job": "RENDER-U1"}, 0),
                     ({"tracks": "render-pass-a", "job": None}, 1)):
        f, _ = run([est(**kw)], off_min=105,
                   render_extra=parity(odd_done=1339),
                   streak_key=f"E1@pass-a@{told}")
        if len(f) != want:
            fails.append(f"r_estimate pass-a {kw}: {len(f)} findings, want {want}: {f}")
    for tr in ("render-pass-b", "render-preview", "renderx"):
        f, _ = run([est(tracks=tr)], off_min=0, render_extra=parity())
        if len(f) != 1 or "not a known render pass" not in f[0]["evidence"]:
            fails.append(f"r_estimate unknown tracks {tr}: {f}")
    # parity evidence invalid: silent, never crash, never an ETA
    import math as _m2
    for label, extra in (
            ("odd inf", {"odd_done": _m2.inf}), ("odd nan", {"odd_done": _m2.nan}),
            ("odd bool", {"odd_done": True}), ("odd fraction", {"odd_done": 1364.5}),
            ("odd negative", {"odd_done": -1}), ("odd over", {"odd_done": 1375}),
            ("odd str", {"odd_done": "1364"}), ("odd missing", {"odd_done": None}),
            ("total 0", {"total": 0}), ("total negative", {"total": -5}),
            ("total str", {"total": "2748"}), ("total huge", {"total": 10 ** 400}),
            ("total fraction", {"total": 2748.5}),
            ("rate 0", {"s_per_frame": 0}), ("rate negative", {"s_per_frame": -60}),
            ("rate inf", {"s_per_frame": _m2.inf}), ("rate nan", {"s_per_frame": _m2.nan}),
            ("rate bool", {"s_per_frame": True}), ("rate str", {"s_per_frame": "60"}),
            ("rate huge", {"s_per_frame": 10 ** 400}),
            ("last inf", {"last_frame_t": _m2.inf}),
            ("last str", {"last_frame_t": "now"}),
            ("last huge", {"last_frame_t": 10 ** 400})):
        try:
            f, c = run([pa()], off_min=105, render_extra=parity(**extra),
                       streak_key=f"E1@pass-a@{told}")
        except Exception as e:
            fails.append(f"r_estimate pass-a parity {label} raised {e!r}"); continue
        # last_frame_t invalid falls back to ctx now (02:00): ETA judged
        want = 1 if label.startswith("last ") else 0
        if len(f) != want:
            fails.append(f"r_estimate pass-a parity {label}: {f}")
    # pass A complete: judged at the last odd frame's time, however late
    # pass B runs; complete 35 min late fires with finish basis
    f, c = run([pa()], off_min=105, streak_key=f"E1@pass-a@{told}",
               render_extra=parity(odd_done=1374, done=2000, even_done=626,
                                   odd_last_t=told_t, last_frame_t=told_t + 300 * 60))
    if f:
        fails.append(f"r_estimate pass-a complete on time, pass B late: {f}")
    f, c = run([pa()], off_min=105, streak_key=f"E1@pass-a@{told}",
               render_extra=parity(odd_done=1374, done=2000, even_done=626,
                                   odd_last_t=told_t + 35 * 60,
                                   last_frame_t=told_t + 300 * 60))
    if len(f) != 1 or "pass-A (odd frames) finish" not in f[0]["evidence"]:
        fails.append(f"r_estimate pass-a complete +35: {f}")
    # SYS-PREVIEW-ESTIMATE-PASS-2: complete pass A with a missing/invalid
    # odd_last_t is unproven -- never judged on pass B's moving
    # last_frame_t; silent, streak reset (never advanced), no crash.
    for label, olt in (("absent", "ABSENT"), ("None", None), ("inf", _m2.inf),
                       ("-inf", -_m2.inf), ("nan", _m2.nan), ("bool", True),
                       ("str", "x"), ("huge", 10 ** 400), ("-huge", -(10 ** 400)),
                       ("list", [told_t]), ("dict", {})):
        for lft in (told_t + 300 * 60, told_t + 301 * 60):   # pass B advancing
            ex = dict(odd_done=1374, done=2000, even_done=626, last_frame_t=lft)
            if olt != "ABSENT":
                ex["odd_last_t"] = olt
            try:
                f, c = run([pa()], off_min=105, render_extra=parity(**ex),
                           streak_key=f"E1@pass-a@{told}")
            except Exception as e:
                fails.append(f"r_estimate pass-a complete odd_last_t {label} raised {e!r}"); continue
            nxt = c.get("_next", {}).get("estimate_off", {})
            if f or any(v for v in nxt.values()):
                fails.append(f"r_estimate pass-a complete odd_last_t {label} judged/advanced: {f} {nxt}")
    # valid epoch odd_last_t (int and float) still judged: +35 fires
    for olt in (told_t + 35 * 60, float(told_t + 35 * 60)):
        f, c = run([pa()], off_min=105, streak_key=f"E1@pass-a@{told}",
                   render_extra=parity(odd_done=1374, done=2000, even_done=626,
                                       odd_last_t=olt, last_frame_t=told_t + 300 * 60))
        if len(f) != 1:
            fails.append(f"r_estimate pass-a complete valid odd_last_t {type(olt).__name__}: {f}")
    # level shift: recent pace is the pass-A rate basis, as for the full
    # finish; an invalid recent pace falls back to the whole-run mean
    f, _ = run([pa()], off_min=105, streak_key=f"E1@pass-a@{told}",
               render_extra=parity(level_shift="slow", recent_s_per_frame=120))
    if len(f) != 1:
        fails.append(f"r_estimate pass-a level-shift rate: {f}")
    f, _ = run([pa()], off_min=105, streak_key=f"E1@pass-a@{told}",
               render_extra=parity(level_shift="slow", recent_s_per_frame=_m2.inf))
    if f:
        fails.append(f"r_estimate pass-a invalid recent rate fallback: {f}")
    # hysteresis + boundary: 15 min exactly is inside slack; streak 0 -> 1
    # silent, inside slack resets, a skipped estimate drops its streak key
    f, c = run([est()], off_min=15)
    if f or c["_next"]["estimate_off"] != {f"E1@{told}": 0}:
        fails.append(f"r_estimate 15-min boundary: {f} {c['_next']}")
    f, c = run([est()], off_min=35, streak=0)
    if f or c["_next"]["estimate_off"] != {f"E1@{told}": 1}:
        fails.append(f"r_estimate first off run: {f} {c['_next']}")
    f, c = run([est(status="done")], off_min=35)
    if f or c["_next"]["estimate_off"]:
        fails.append(f"r_estimate done estimate kept streak: {f} {c['_next']}")
    # target naming no job: open bound estimate is named, never judged
    for rj in (None, "", "  ", 42, True):
        f, _ = run([est()], render_job=rj)
        if len(f) != 1 or "names no job" not in f[0]["evidence"]:
            fails.append(f"r_estimate render job={rj!r}: {f}")
    # malformed containers/entries/numerics: named or silent, never raise
    for promises in ({}, {"items": None}, {"items": {}}, {"items": "x"}, [], "x", None, 42):
        c = ctx(promises=promises, render={"finish": told_t + 2100, "job": "RENDER-U2"})
        try:
            f = D.r_estimate(c)
        except Exception as e:
            fails.append(f"r_estimate promises={promises!r} raised {e!r}"); continue
        if len(f) != 1 or f[0]["subject"] != "promises.json":
            fails.append(f"r_estimate promises={promises!r}: {f}")
    for entry in (None, 42, "x", [], True):
        f, _ = run([entry])
        if len(f) != 1 or "not an object" not in f[0]["evidence"]:
            fails.append(f"r_estimate entry={entry!r}: {f}")
    import math as _math
    # told/meas numeric shapes (SYS-ESTIMATE-DONE-PROMISE-2): bool, inf,
    # -inf, nan, 10**30 and 10**400 both signs, past the int->str digit
    # limit (10**5000), string, list, dict -- each named or judged, never
    # raise. Labels, not values, go in failure text (repr of 10**5000
    # raises in the test itself).
    for label, val in (("bool", True), ("inf", _math.inf), ("-inf", -_math.inf),
                       ("nan", _math.nan), ("garbage str", "garbage"),
                       ("None", None), ("-5", -5), ("0", 0),
                       ("10**30", 10 ** 30), ("-10**30", -(10 ** 30)),
                       ("10**400", 10 ** 400), ("-10**400", -(10 ** 400)),
                       ("10**5000", 10 ** 5000), ("-10**5000", -(10 ** 5000)),
                       ("empty list", []), ("list", ["x"]),
                       ("list huge int", [10 ** 5000]),
                       ("empty dict", {}), ("dict", {"t": 1})):
        try:
            f, _ = run([est(told_finish=val)])
        except Exception as e:
            fails.append(f"r_estimate told_finish {label} raised {e!r}"); continue
        if len(f) != 1 or "not a parseable time" not in f[0]["evidence"]:
            fails.append(f"r_estimate told_finish {label}: {f}")
    # a numeric epoch told_finish (float or int) still judges normally
    for label, val in (("epoch float", told_t), ("epoch int", int(told_t))):
        f, _ = run([est(told_finish=val)], streak_key=f"E1@{val}")
        if len(f) != 1 or "told Hadi" not in f[0]["evidence"]:
            fails.append(f"r_estimate told_finish {label}: {f}")
    for field in ("finish", "finish_effective"):
        for label, val in (("inf", _math.inf), ("-inf", -_math.inf),
                           ("nan", _math.nan), ("bool", True),
                           ("str", "soon"), ("10**30", 10 ** 30),
                           ("-10**30", -(10 ** 30)),
                           ("10**400", 10 ** 400), ("-10**400", -(10 ** 400)),
                           ("10**5000", 10 ** 5000),
                           ("-10**5000", -(10 ** 5000)),
                           ("None", None), ("list", []), ("dict", {})):
            try:
                f, _ = run([est()], render_extra={field: val})
            except Exception as e:
                fails.append(f"r_estimate {field} {label} raised {e!r}"); continue
            # finish_effective None is absent: meas falls back to finish
            want = 1 if (field, label) == ("finish_effective", "None") else 0
            if len(f) != want:
                fails.append(f"r_estimate {field} {label}: {f}")
    for label, extra in (("lo/hi inf/nan", {"finish_lo": _math.inf, "finish_hi": _math.nan}),
                         ("lo/hi huge", {"finish_lo": 10 ** 400, "finish_hi": -(10 ** 5000)})):
        try:
            f, _ = run([est()], render_extra=extra)
        except Exception as e:
            fails.append(f"r_estimate render {label} raised {e!r}"); continue
        # finish_lo/hi garbage only drops the range; the drift still fires
        if len(f) != 1 or "range" in f[0]["evidence"]:
            fails.append(f"r_estimate render {label}: {f}")
    # huge id/what labels: named safely, never a digit-limit crash
    try:
        f, _ = run([est(id=10 ** 5000, what=10 ** 5000, told_finish=10 ** 5000)])
        if len(f) != 1 or "not a parseable time" not in f[0]["evidence"] \
                or len(f[0]["subject"]) > 210:
            fails.append(f"r_estimate huge id/what/told: {f}")
        f, _ = run([est(what=10 ** 5000)])
        if len(f) != 1 or "told Hadi" not in f[0]["evidence"]:
            fails.append(f"r_estimate huge what drift: {f}")
    except Exception as e:
        fails.append(f"r_estimate huge label raised {e!r}")
    for streak in ("x", None, [], True, -1, 1.5, 10 ** 400, 10 ** 5000):
        c = ctx(promises={"items": [est()]},
                render={"finish": told_t + 2100, "job": "RENDER-U2"},
                state={"estimate_off": {f"E1@{told}": streak}})
        try:
            f = D.r_estimate(c)
        except Exception as e:
            fails.append(f"r_estimate streak type={type(streak).__name__} raised {e!r}"); continue
        if f:
            fails.append(f"r_estimate streak type={type(streak).__name__} fired on first judged run: {f}")



def _admit_table(fails):
    """SYS-ADMIT-RULE enumeration: proof field x break x hash site x render
    status x blender_live x waiting clock. Exactly the proven + open
    render + idle slot + wait >10 min cells fire, with the exact order;
    every other cell is silent and malformed shapes never raise."""
    import copy
    order = ("DO NOW: Ravi admit the render; check-code redos run alongside. "
             "Done when the render's blender process is running.")

    def run(jobs=None, live=False, admit="default", state=None, reg=None):
        c = ctx(jobs if jobs is not None else [job("RENDER-U1", status="scheduled")],
                live=live, admit=_admit_proof() if admit == "default" else admit,
                state=state, reg=reg)
        return D.r_admit(c), c

    # firing cells: open render statuses, exact order, no lane-cut wording
    for st in ("scheduled", "waiting_blender_admission", "code-done"):
        f, _ = run([job("RENDER-U1", status=st)])
        if len(f) != 1 or f[0]["rule"] != "ADMIT" or f[0]["order"] != order \
                or f[0].get("subject") != "RENDER-U1":
            fails.append(f"r_admit {st} proven+idle: {f}")
    # admission_role marker identity and id-only unit both count as the render
    for j in (job("FILM-RENDER", status="scheduled", admission_role="render"),
              job("RENDER-U1", status="scheduled", unit=None)):
        f, _ = run([j])
        if len(f) != 1:
            fails.append(f"r_admit render identity {j['id']}: {f}")
    # silent: render running (even beside a scheduled duplicate), slot live,
    # render done/held/superseded/absent/other-unit, held by hold field
    for label, jobs, live in (
            ("running", [job("RENDER-U1", status="running")], False),
            ("running+scheduled", [job("RENDER-U1", status="running"),
                                   job("RENDER-U1-2", status="scheduled")], False),
            ("blender live", [job("RENDER-U1", status="scheduled")], True),
            ("done", [job("RENDER-U1", status="done")], False),
            ("held", [job("RENDER-U1", status="held", held_reason="waits for its unit turn")], False),
            ("hold field", [job("RENDER-U1", status="scheduled", hold="wait")], False),
            ("superseded", [job("RENDER-U1", status="superseded")], False),
            ("absent", [job("U1-A")], False),
            ("other unit", [job("RENDER-U2", status="scheduled", unit="U2")], False)):
        f, _ = run(jobs, live=live)
        if f:
            fails.append(f"r_admit {label} must stay silent: {f}")
    # waiting clock: inside/at 10 min silent, past fires; state clock works
    # with no proven_at; malformed/future clocks reset and stay silent
    for label, admit, state, want in (
            ("9 min", _admit_proof(proven_at=NOW - 540), None, 0),
            ("10 min", _admit_proof(proven_at=NOW - 600), None, 0),
            ("11 min", _admit_proof(proven_at=NOW - 660), None, 1),
            ("no clock", _admit_proof(proven_at=None), None, 0),
            ("garbage clock", _admit_proof(proven_at="garbage"), None, 0),
            ("future clock", _admit_proof(proven_at=NOW + 3600), None, 0),
            ("state clock", _admit_proof(proven_at=None),
             {"admit_idle": {f"U1@{_ADMIT_H[:12]}": NOW - 660}}, 1),
            ("state garbage", _admit_proof(proven_at=None),
             {"admit_idle": {f"U1@{_ADMIT_H[:12]}": "x"}}, 0),
            ("state future", _admit_proof(proven_at=None),
             {"admit_idle": {f"U1@{_ADMIT_H[:12]}": NOW + 60}}, 0),
            ("state bool", _admit_proof(proven_at=None),
             {"admit_idle": {f"U1@{_ADMIT_H[:12]}": True}}, 0)):
        f, c = run(admit=admit, state=state)
        if len(f) != want:
            fails.append(f"r_admit clock {label}: want {want}, got {f}")
        if want == 0 and c["_next"]["admit_idle"].get(f"U1@{_ADMIT_H[:12]}") is None:
            fails.append(f"r_admit clock {label}: idle clock not recorded")
    # idle clock clears when the shape breaks (render running)
    _, c = run([job("RENDER-U1", status="running")],
               state={"admit_idle": {f"U1@{_ADMIT_H[:12]}": NOW - 660}})
    if c["_next"]["admit_idle"]:
        fails.append(f"r_admit idle clock not cleared: {c['_next']}")
    # proof breaks: every field, every hash site -> silent
    def broken(mutate):
        a = copy.deepcopy(_admit_proof())
        mutate(a)
        return a
    breaks = [
        ("admit None", None), ("admit list", []), ("admit empty", {}),
        ("unit mismatch", _admit_proof(unit="U2")),
        ("unit spelling", _admit_proof(unit=" U1 ")),
        ("gate missing", broken(lambda a: a.pop("gate"))),
        ("gate None", _admit_proof(gate=None)),
        ("gate FAIL", broken(lambda a: a["gate"].update(result="FAIL"))),
        ("gate pass lower", broken(lambda a: a["gate"].update(result="pass"))),
        ("compare missing", broken(lambda a: a.pop("compare"))),
        ("compare FAIL", broken(lambda a: a["compare"].update(verdict="FAIL"))),
        ("n_fails 1", broken(lambda a: a["compare"].update(n_fails=1))),
        ("n_fails bool", broken(lambda a: a["compare"].update(n_fails=False))),
        ("n_fails float", broken(lambda a: a["compare"].update(n_fails=0.0))),
        ("fails nonempty", broken(lambda a: a["compare"].update(fails=["x"]))),
        ("fails missing", broken(lambda a: a["compare"].pop("fails"))),
        ("binding missing", broken(lambda a: a["compare"].pop("gate_binding"))),
        ("gate hash differs", broken(lambda a: a["gate"].update(blend_sha256="b" * 64))),
        ("compare hash differs", broken(lambda a: a["compare"]["gate_binding"].update(blend_sha256="b" * 64))),
        ("current hash differs", _admit_proof(blend_sha256="b" * 64)),
        ("current hash missing", broken(lambda a: a.pop("blend_sha256"))),
        ("hash upper", _admit_proof(blend_sha256="A" * 64)),
        ("hash short", _admit_proof(blend_sha256="a" * 63)),
        ("hash int", _admit_proof(blend_sha256=7)),
    ]
    for label, admit in breaks:
        try:
            f, _ = run(admit=admit)
        except Exception as e:
            fails.append(f"r_admit proof {label} raised {e!r}"); continue
        if f:
            fails.append(f"r_admit proof {label} must stay silent: {f}")
    # focus mismatch / malformed register shapes never raise, never fire
    for label, reg in (("focus U2", {"focus": {"unit": "U2"},
                                     "jobs": [job("RENDER-U1", status="scheduled")]}),
                       ("no focus", {"jobs": [job("RENDER-U1", status="scheduled")]}),
                       ("jobs dict", {"focus": {"unit": "U1"}, "jobs": {}}),
                       ("jobs junk", {"focus": {"unit": "U1"}, "jobs": [None, 7, "x"]})):
        try:
            f, _ = run(reg=reg)
        except Exception as e:
            fails.append(f"r_admit {label} raised {e!r}"); continue
        if f:
            fails.append(f"r_admit {label} must stay silent: {f}")
    for bad_ctx in (None, [], "x", {"reg": []}, {"reg": {"focus": {"unit": "U1"}}}):
        try:
            if D.r_admit(bad_ctx):
                fails.append(f"r_admit malformed ctx fired: {bad_ctx!r}")
        except Exception as e:
            fails.append(f"r_admit malformed ctx raised {e!r}")
    # known-bad catalogue on the pure proof predicate (proven_at is timing,
    # judged in r_admit above, so it is not part of the predicate input)
    import known_bad_shapes as K
    base = _admit_proof()
    del base["proven_at"]
    na = ["declared_evidence_skipped", "duplicate_keep_last", "one_side_only",
          "identity_swap_count_preserving", "boundary_and_span",
          "malformed_mixed_entries", "matrix_improper", "wrong_container",
          "extent_vs_origin", "timestamp_value", "tolerance_perturbation"]
    allows = {("set_equality_both_ways", label):
              "proof JSONs carry extra fields (checks, stats); the predicate "
              "reads named fields only"
              for label in ("<root> extra entry invented", "gate extra entry invented",
                            "compare extra entry invented",
                            "compare.gate_binding extra entry invented")}
    try:
        K.assert_all_fail(lambda a: D._admit_proven(a, "U1") is not None, base,
                          allow_not_applicable=na, allow_surviving=allows)
    except AssertionError as e:
        fails.append(f"r_admit catalogue: {e}")


# SYS-DRAFT-POLICY (Hadi H143, Dec 25 15:29): drafts until lock; a final for an
# unlocked unit (no pass-A exception) is drift.
CASES["r_final_policy"] = (ctx([job("RENDER-U1", status="running", render_kind="draft")]),
                           ctx([job("RENDER-U1", status="running", render_kind="final")]))

# SYS-STALE-HOLD-RELEASE (process review Dec 25 17:42): U3-DUMP held on
# RENDER-U2 (done 16:15) through U3 focus from 16:31, still held 17:42.
_SH_REG = {"focus": {"unit": "U3", "allowed_units": ["U3", "U4"]}}
CASES["r_stale_hold"] = (
    ctx(reg={**_SH_REG, "jobs": [
        job("RENDER-U2", status="done", unit="U2"),
        job("U5-X", status="held", unit="U5", depends_on=["RENDER-U2"], hold="U5 turn"),
        job("FINAL-U3", status="held", unit="U3", depends_on=[], final_queue=True,
            hold="final queue"),
        job("U3-WAIT", status="held", unit="U3", depends_on=["U3-OPEN"], hold="waits"),
        job("U3-OPEN", status="running", unit="U3")]}),
    ctx(reg={**_SH_REG, "jobs": [
        job("RENDER-U2", status="done", unit="U2"),
        job("U3-DUMP", status="held", unit="U3", depends_on=["RENDER-U2"],
            hold="waits RENDER-U2")]}))


def _stale_hold_table(fails):
    """Enumeration from the register entry: dep states {all done, one open,
    none} x unit {in focus, out of focus, none} x final_queue {true,
    false}, plus trigger {absent, unmet, met, malformed}, missing dep,
    status shapes, and malformed register shapes (never raise)."""
    def run(jobs, focus=None):
        reg = {"focus": focus if focus is not None else
               {"unit": "U3", "allowed_units": ["U3", "U4"]}, "jobs": jobs}
        return [f["subject"] for f in D.r_stale_hold({"reg": reg, "render": {},
                                                     "now": NOW})]
    done = job("DEP-DONE", status="done", unit="U2")
    sup = job("DEP-SUP", status="superseded", unit="U2")
    openj = job("DEP-OPEN", status="running", unit="U3")
    cells = []
    for dep_label, deps, extra in (("all done", ["DEP-DONE", "DEP-SUP"], [done, sup]),
                                   ("one open", ["DEP-DONE", "DEP-OPEN"], [done, openj]),
                                   ("none", [], [])):
        for unit_label, unit in (("in focus", "U3"), ("out of focus", "U5"),
                                 ("none", None)):
            for fq in (True, False):
                j = job("X-HELD", status="held", unit=unit, depends_on=deps,
                        hold="held reason", final_queue=fq)
                want = ["X-HELD"] if (dep_label != "one open"
                                      and unit_label == "in focus"
                                      and not fq) else []
                cells.append((f"{dep_label} x {unit_label} x fq={fq}",
                              extra + [j], want))
    cells += [
        ("touching out-of-focus unit silent",
         [done, job("X-HELD", status="held", unit=["U3", "U5"],
                    depends_on=["DEP-DONE"], hold="h")], []),
        ("explicit neutral silent",
         [done, job("X-HELD", status="held", unit=[], depends_on=["DEP-DONE"],
                    hold="h")], []),
        ("final_queue string does not silence",
         [job("X-HELD", status="held", unit="U3", depends_on=[],
              final_queue="true", hold="h")], ["X-HELD"]),
        ("missing dep fires by name",
         [job("X-HELD", status="held", unit="U3", depends_on=["NOPE"], hold="h")],
         ["X-HELD"]),
        ("self dep fires by name",
         [job("X-HELD", status="held", unit="U3", depends_on=["X-HELD"],
              hold="h")], ["X-HELD"]),
        ("code-done dep is open, silent",
         [job("DEP-CD", status="code-done", unit="U3"),
          job("X-HELD", status="held", unit="U3", depends_on=["DEP-CD"],
              hold="h")], []),
        ("malformed dep fires by name",
         [job("X-HELD", status="held", unit="U3", depends_on=[42], hold="h")],
         ["X-HELD"]),
        ("scheduled with hold fires (focus.held predicate)",
         [done, job("X-HELD", status="scheduled", unit="U3",
                    depends_on=["DEP-DONE"], hold="h")], ["X-HELD"]),
        ("scheduled without hold silent",
         [done, job("X-HELD", status="scheduled", unit="U3",
                    depends_on=["DEP-DONE"])], []),
        ("running with stale hold silent",
         [done, job("X-HELD", status="running", unit="U3",
                    depends_on=["DEP-DONE"], hold="old")], []),
        ("trigger unmet silent",
         [openj, job("X-HELD", status="held", unit="U3", depends_on=[],
                     hold="h", trigger={"job": "DEP-OPEN",
                                         "condition": "job_done"})], []),
        ("trigger met fires",
         [done, job("X-HELD", status="held", unit="U3", depends_on=[],
                    hold="h", trigger={"job": "DEP-DONE",
                                        "condition": "job_done"})], ["X-HELD"]),
        ("trigger malformed fires by name",
         [done, job("X-HELD", status="held", unit="U3", depends_on=[],
                    hold="h", trigger={"job": "DEP-DONE",
                                        "condition": "whenever"})], ["X-HELD"]),
    ]
    for label, jobs, want in cells:
        try:
            got = run(jobs)
        except Exception as e:
            fails.append(f"r_stale_hold {label} raised {e!r}"); continue
        if got != want:
            fails.append(f"r_stale_hold {label}: got {got}, want {want}")
    for label, reg in (("no focus", {"jobs": [job("U3-X", status="held",
                                                  unit="U3", depends_on=[],
                                                  hold="h")]}),
                       ("jobs dict", {"focus": {"unit": "U3"}, "jobs": {}}),
                       ("jobs junk", {"focus": {"unit": "U3"},
                                      "jobs": [None, 7, "x",
                                               {"id": "U3-X", "status": [],
                                                "unit": "U3"}]})):
        try:
            if D.r_stale_hold({"reg": reg}):
                fails.append(f"r_stale_hold {label} must stay silent")
        except Exception as e:
            fails.append(f"r_stale_hold {label} raised {e!r}")
    for bad_ctx in (None, [], "x", {"reg": []}, {"reg": {"focus": {"unit": "U3"}}}):
        try:
            if D.r_stale_hold(bad_ctx):
                fails.append(f"r_stale_hold malformed ctx fired: {bad_ctx!r}")
        except Exception as e:
            fails.append(f"r_stale_hold malformed ctx raised {e!r}")
    # known-bad catalogue on the minimal register: survivors are the
    # rule's stated design (missing dep / deps-none / malformed trigger
    # fire by name with the same subject; unit falls back to the id
    # segment via focus.item_units; status/unit spellings read through
    # the tolerant one-source parsers; extra register fields are not
    # this rule's to refuse; ids are unique under jobsdb validate)
    import known_bad_shapes as K
    base = {"focus": {"allowed_units": ["U3"]}, "jobs": [
        {"id": "RENDER-U2", "status": "done"},
        {"id": "U3-DUMP", "status": "held", "unit": "U3",
         "depends_on": ["RENDER-U2"]}]}
    na = ["declared_evidence_skipped", "bool_fraction_as_int",
          "nonfinite_value", "boundary_and_span", "timestamp_value",
          "matrix_improper", "tolerance_perturbation", "wrong_container",
          "extent_vs_origin"]
    missing_dep = "dep id gone/mutated = missing dep fires by name, same subject"
    deps_none = "depends_on gone/empty = deps-none fires (stated design)"
    id_fallback = "unit gone = id-segment fallback (focus.item_units)"
    tolerant = "tolerant one-source parser (_status / parse_units)"
    extra = "extra register fields are not this rule's to refuse"
    allows = {}
    for label in ("jobs.0.id deleted", "jobs.0.id set None",
                  "jobs.0.id set []", "jobs.0.id set {}",
                  "jobs.0.id set ''"):
        allows[("missing_vs_empty", label)] = missing_dep
    for label in ("jobs.1.unit deleted", "jobs.1.unit set None"):
        allows[("missing_vs_empty", label)] = id_fallback
    for label in ("jobs.1.depends_on deleted", "jobs.1.depends_on set None",
                  "jobs.1.depends_on set []", "jobs.1.depends_on set {}",
                  "jobs.1.depends_on set ''"):
        allows[("missing_vs_empty", label)] = deps_none
    for label in ("jobs duplicate wrong-first entry 0",
                  "jobs duplicate wrong-first entry 1",
                  "jobs duplicate wrong-last entry 1"):
        allows[("duplicate_keep_last", label)] = \
            "job ids unique under jobsdb validate"
    for label in ("jobs.0.id data mutated, proof untouched",
                  "jobs.1.depends_on.0 data mutated, proof untouched"):
        allows[("proof_not_content_bound", label)] = missing_dep
    for label in ("focus.allowed_units.0 string -> ' U3 '",
                  "focus.allowed_units.0 string -> 'U3+x'",
                  "jobs.0.status string -> 'DONE'",
                  "jobs.0.status string -> ' done '",
                  "jobs.1.unit string -> ' U3 '",
                  "jobs.1.unit string -> 'U3+x'"):
        allows[("enum_and_spelling", label)] = tolerant
    for label in ("jobs.0.id string -> 'FOO'",
                  "jobs.0.id string -> ' RENDER-U2 '",
                  "jobs.0.id string -> 'RENDER-U2+x'",
                  "jobs.0.id non-ASCII digit suffix",
                  "jobs.1.depends_on.0 string -> 'FOO'",
                  "jobs.1.depends_on.0 string -> ' RENDER-U2 '",
                  "jobs.1.depends_on.0 string -> 'RENDER-U2+x'",
                  "jobs.1.depends_on.0 non-ASCII digit suffix",
                  "jobs.0.id key renamed (typo)"):
        allows[("enum_and_spelling", label)] = missing_dep
    allows[("enum_and_spelling", "jobs.1.unit key renamed (typo)")] = id_fallback
    allows[("enum_and_spelling",
            "jobs.1.depends_on key renamed (typo)")] = deps_none
    for label in ("<root> extra entry invented", "focus extra entry invented",
                  "focus.allowed_units extra entry invented",
                  "jobs extra entry invented", "jobs.0 extra entry invented",
                  "jobs.1 extra entry invented",
                  "jobs.1.depends_on extra entry invented"):
        allows[("set_equality_both_ways", label)] = extra
    allows[("set_equality_both_ways", "jobs entry 0 dropped")] = missing_dep
    allows[("set_equality_both_ways",
            "jobs.0.id container/entry deleted")] = missing_dep
    allows[("set_equality_both_ways",
            "jobs.1.unit container/entry deleted")] = id_fallback
    allows[("set_equality_both_ways",
            "jobs.1.depends_on container/entry deleted")] = deps_none
    allows[("set_equality_both_ways",
            "jobs.1.depends_on entry 0 dropped")] = deps_none
    allows[("identity_swap_count_preserving",
            "jobs entries 0/1 swapped")] = "register order is not identity"
    allows[("identity_swap_count_preserving",
            "jobs entry 0 renamed onto 1")] = missing_dep
    allows[("identity_swap_count_preserving",
            "jobs.1.depends_on reference 0 -> NOPE")] = missing_dep
    for label in ("focus.allowed_units malformed entries appended",
                  "focus.allowed_units padded string entry 0",
                  "jobs malformed entries appended",
                  "jobs.1.depends_on malformed entries appended",
                  "jobs.1.depends_on padded string entry 0",
                  "jobs.1.depends_on list -> dict"):
        allows[("malformed_mixed_entries", label)] = \
            "malformed entries skipped or named in evidence; hold still fires"
    try:
        K.assert_all_fail(
            lambda reg: [f["subject"] for f in
                         D.r_stale_hold({"reg": reg})] == ["U3-DUMP"],
            base, allow_not_applicable=na, allow_surviving=allows)
    except AssertionError as e:
        fails.append(f"r_stale_hold catalogue: {e}")


def _mix_stale_table(fails):
    """SYS-MIX-STALE enumeration from the register entry: live running
    system count {0,1,2,3} x snapshot {fresh, stale} x ready system {0,1}.
    MIX judges the live register file (ctx reg_path) at finding time: the
    system finding fires iff the LIVE count is under 2, whatever the
    snapshot said; with a ready job the order names it. Hostile live
    registers refuse by name, never read as empty lanes."""
    import json as _json, tempfile
    def reg(n_sys, ready):
        jobs = [job(f"U1-V{k}", kind="video") for k in range(3)]
        jobs += [job(f"U1-S{k}", kind="system") for k in range(n_sys)]
        jobs += [job(f"U1-R{k}", kind="system", status="scheduled")
                 for k in range(ready)]
        return {"focus": {"unit": "U1"}, "jobs": jobs}
    for n_sys in (0, 1, 2, 3):
        for ready in (0, 1):
            live = reg(n_sys, ready)
            # stale snapshot says the opposite of live, both directions
            stale = reg(2 if n_sys < 2 else 0, ready)
            for label, snap in (("fresh", live), ("stale", stale)):
                with tempfile.TemporaryDirectory() as td:
                    p = os.path.join(td, "jobs.json")
                    with open(p, "w") as fh:
                        _json.dump(live, fh)
                    got = [f for f in D.r_mix({"reg": snap, "reg_path": p,
                                               "process_review": {}})
                           if f.get("subject") == "system"]
                want_fire = n_sys < 2
                if bool(got) != want_fire:
                    fails.append(f"mix-stale live={n_sys} ready={ready} {label}: "
                                 f"fire={bool(got)} want {want_fire}")
                elif want_fire and ready and "U1-R0" not in got[0]["order"]:
                    fails.append(f"mix-stale live={n_sys} ready={ready} {label}: "
                                 f"order does not name ready job: {got[0]['order']}")
                elif want_fire and not ready and "DO NOW: Ravi launch" in got[0]["order"]:
                    fails.append(f"mix-stale live={n_sys} ready=0 {label}: "
                                 "launch order with nothing ready")
    for label, content in (("missing", None), ("malformed", "{nope"),
                           ("top-level list", "[]"), ("jobs not list", '{"jobs": {}}'),
                           ("jobs missing", '{"focus": {}}'),
                           ("entry not dict", '{"jobs": [42]}')):
        with tempfile.TemporaryDirectory() as td:
            p = os.path.join(td, "jobs.json")
            if content is not None:
                with open(p, "w") as fh:
                    fh.write(content)
            try:
                D.r_mix({"reg": reg(2, 0), "reg_path": p, "process_review": {}})
                fails.append(f"mix-stale hostile {label}: no refusal")
            except Exception as e:
                if "live register" not in str(e):
                    fails.append(f"mix-stale hostile {label}: unnamed refusal {e!r}")


def _wip_under_review_table(fails):
    """SYS-AUDITOR-WIP-UNDER-REVIEW: a code-done build whose review is
    already running is under review, not awaiting review (Dec 25 20:48:
    5 listed, 4 under running reviews, 1 truly waiting). Enumeration:
    awaiting x under-review 0..5 -- counts exact, the WIP awaiting finding
    fires iff awaiting > REVIEW_CAP, whatever is under review. Coverage
    shapes: reviews list, comma string, review_of, REV-<base> with no
    field. Non-coverage: scheduled/done/code-done review, a running build
    naming reviews, malformed reviews (42, [42,None], dict)."""
    import focus as F
    def reg(jobs):
        return {"focus": {"unit": "U1"}, "jobs": jobs}
    def cd(i):
        return job(i, status="code-done")
    for n_await in range(6):
        for n_under in range(6):
            jobs = [cd(f"U1-A{k}") for k in range(n_await)] + \
                   [cd(f"U1-U{k}") for k in range(n_under)]
            if n_under:
                jobs.append(job("REV-U", type="review",
                                reviews=[f"U1-U{k}" for k in range(n_under)]))
            r = reg(jobs)
            st = F.wip_stages(r)
            fired = any(f.get("subject") == "awaiting_review"
                        for f in D.r_wip(ctx(reg=r)) if f["rule"] == "WIP")
            if len(st["awaiting_review"]) != n_await \
                    or len(st["under_review"]) != n_under \
                    or F.awaiting_review_count(r) != n_await \
                    or fired != (n_await > F.REVIEW_CAP):
                fails.append(f"wip-under awaiting={n_await} under={n_under}: "
                             f"stages={st} fired={fired}")
    for label, rev, want_under in (
            ("comma string", job("REV-X", type="review", reviews="U1-A, U1-B"), ["U1-A", "U1-B"]),
            ("review_of", job("REV-X", type="review", review_of="U1-A"), ["U1-A"]),
            ("REV- prefix", job("REV-U1-A", type="review"), ["U1-A"])):
        st = F.wip_stages(reg([cd("U1-A"), cd("U1-B"), rev]))
        if sorted(st["under_review"]) != want_under:
            fails.append(f"wip-under {label}: under={st['under_review']} want {want_under}")
    for label, rev in (
            ("scheduled review", job("REV-U1-A", type="review", status="scheduled", reviews=["U1-A"])),
            ("done review", job("REV-U1-A", type="review", status="done", reviews=["U1-A"])),
            ("code-done review", job("REV-U1-A", type="review", status="code-done", reviews=["U1-A"])),
            ("running build", job("U1-Z", reviews=["U1-A"])),
            ("reviews=42", job("REV-U1-A", type="review", reviews=42)),
            ("reviews=[42,None]", job("REV-U1-A", type="review", reviews=[42, None])),
            ("reviews=dict", job("REV-U1-A", type="review", reviews={"U1-A": 1}))):
        st = F.wip_stages(reg([cd("U1-A"), rev]))
        if "U1-A" not in st["awaiting_review"] or st["under_review"]:
            fails.append(f"wip-under {label} covered: {st}")
    for label, bad_reg in (("reg None", None), ("jobs dict", {"jobs": {}}),
                           ("entry 42", {"jobs": [42]})):
        try:
            F.wip_stages(bad_reg)
            fails.append(f"wip-under hostile {label}: no refusal")
        except ValueError as e:
            if "wip register" not in str(e):
                fails.append(f"wip-under hostile {label}: unnamed refusal {e!r}")


def _voice_outage_table(fails):
    # SYS-VOICE-CATCHUP-NOTE (Dec 26 2026): a text-only reply inside a
    # disclosed outage is covered only by a later catch-up naming the
    # window; outside / no catch-up / malformed still fires, malformed named.
    outage = {"id": "V-1", "start": "2026-12-26T08:55:00-05:00",
              "end": "2026-12-26T09:16:00-05:00", "disclosed": True,
              "catchup": {"t": "2026-12-26T09:18:00-05:00",
                          "path": "voice/ops-20261223-0031.mp3",
                          "covers_start": "2026-12-26T08:55:00-05:00",
                          "covers_end": "2026-12-26T09:16:00-05:00"}}
    reply = lambda t: [{"role": "assistant", "kind": "message", "t": t, "text": "text only"}]
    import copy as _copy
    def variant(**kw):
        o = _copy.deepcopy(outage); o.update(kw); return {"items": [o]}
    for label, t, outages, want in (
            ("covered in-window", "2026-12-26T08:58:00-05:00", {"items": [outage]}, 0),
            ("covered at start", "2026-12-26T08:55:00-05:00", {"items": [outage]}, 0),
            ("covered at end", "2026-12-26T09:16:00-05:00", {"items": [outage]}, 0),
            ("outside outage fires", "2026-12-26T09:40:00-05:00", {"items": [outage]}, 1),
            ("no catch-up fires", "2026-12-26T08:58:00-05:00", variant(catchup=None), 1),
            ("undisclosed fires", "2026-12-26T08:58:00-05:00", variant(disclosed=False), 1),
            ("no record fires", "2026-12-26T08:58:00-05:00", None, 1),
            ("malformed named + fires", "2026-12-26T08:58:00-05:00", {"items": {}}, 2),
            ("falsy container named + fires", "2026-12-26T08:58:00-05:00", 0, 2)):
        got = D.r_voice(ctx(chat=reply(t), voice_outages=outages))
        if len(got) != want:
            fails.append(f"r_voice outage {label}: {len(got)} findings, want {want}")
    # SYS-VOICE-CATCHUP-NOTE-2: huge-int/non-finite numeric time on every
    # time field is named malformed + reply fires, never an OverflowError
    # killing the rule (time fields accept epoch numbers: numeric fields).
    for field in ("start", "end"):
        for bad in (10 ** 400, -(10 ** 400), float("inf"), float("nan"), True):
            try:
                got = D.r_voice(ctx(chat=reply("2026-12-26T08:58:00-05:00"),
                                    voice_outages=variant(**{field: bad})))
            except Exception as e:
                fails.append(f"r_voice outage {field}={bad!r} raised {e!r}")
                continue
            if len(got) != 2:
                fails.append(f"r_voice outage {field}={bad!r}: {len(got)} findings, want 2")
    for field in ("t", "covers_start", "covers_end"):
        for bad in (10 ** 400, -(10 ** 400), float("inf"), float("nan"), True):
            cu = dict(outage["catchup"]); cu[field] = bad
            try:
                got = D.r_voice(ctx(chat=reply("2026-12-26T08:58:00-05:00"),
                                    voice_outages=variant(catchup=cu)))
            except Exception as e:
                fails.append(f"r_voice outage catchup.{field}={bad!r} raised {e!r}")
                continue
            if len(got) != 2:
                fails.append(f"r_voice outage catchup.{field}={bad!r}: "
                             f"{len(got)} findings, want 2")


def main():
    fails = []
    names = {r.__name__ for r in D.RULES}
    missing = names - set(CASES)
    if missing:
        fails.append(f"rules without a proof case: {sorted(missing)}")
    for name, (good, bad) in CASES.items():
        rule = getattr(D, name)
        g, b = rule(good), rule(bad)
        if g:
            fails.append(f"{name}: known-good produced {len(g)} finding(s): {g[0]['evidence']}")
        if not b:
            fails.append(f"{name}: known-bad produced no finding")
        for f in b:
            if "DO NOW:" not in f["order"] or "Done when" not in f["order"]:
                fails.append(f"{name}: order not binding: {f['order']}")
            low = f["order"].lower()
            if any(w in low.split() for w in ("should", "could", "might", "may", "consider", "suggest")):
                fails.append(f"{name}: optional wording in order")
    # DRIFT-FOCUS-BUG regression (Dec 25 2026): a running in-focus job carrying a
    # stale `hold` launch condition is in focus; a scheduled job with a hold is not ready.
    if D.r_focus(ctx([job("RENDER-S1", hold="launch only after gate PASS")])):
        fails.append("r_focus: running job with stale hold text flagged outside focus")
    import focus as F
    if not F.held(job("U1-Q", status="scheduled", hold="wait for gate")):
        fails.append("focus.held: scheduled job with hold not treated as held")
    if not D.r_focus(ctx([job("U5-X", unit="U5", hold="old")])):
        fails.append("r_focus: out-of-focus running job with hold no longer flagged")
    _focus_advance_table(fails)
    _render_deps_table(fails)
    _estimate_table(fails)
    _admit_table(fails)
    _stale_hold_table(fails)
    _mix_stale_table(fails)
    _wip_under_review_table(fails)
    _voice_outage_table(fails)
    # whole-run smoke on the live folder: must complete in seconds and never raise
    t0 = time.time()
    res = D.run(D.context())
    if time.time() - t0 > 20:
        fails.append(f"live run took {time.time() - t0:.1f}s (>20s)")
    if any(f["rule"] == "RULE-ERROR" for f in res["findings"]):
        fails.append("live run: a rule raised: " + "; ".join(f["evidence"] for f in res["findings"] if f["rule"] == "RULE-ERROR"))
    print(f"{len(CASES)} rules, {2 * len(CASES)} cases")
    if fails:
        print("FAIL"); [print(" -", x) for x in fails]; return 1
    print("ALL PASS"); return 0


if __name__ == "__main__":
    sys.exit(main())
