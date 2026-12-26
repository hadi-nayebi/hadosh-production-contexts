"""Known-good / known-bad proof for every drift rule (check-proof rule, SOUL.md Dec 25 01:15).
A rule may report on the dashboard only if it passes its good case and fails its bad case.
Run: python3 test_drift.py   (prints ALL PASS or the failing rule)"""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import drift_check as D

NOW = D.parse_t("2026-12-25T02:00")
SK = os.path.expanduser("~/workspace/custom-skills/worker_ops/SKILL.md")


def job(i, **kw):
    j = {"id": i, "type": "build", "status": "running", "worker": "abc", "est_min": 10,
         "skills": [SK], "started_at": "2026-12-25T01:55", "unit": "U1"}
    j.update(kw)
    return j


def ctx(jobs=(), chat=(), dailies=None, promises=None, state=None, live=True, render=None, texts=None, ledger=(), reg=None):
    return {"reg": reg if reg is not None else {"focus": {"unit": "U1"}, "jobs": list(jobs)}, "chat": list(chat),
            "dailies": dailies if dailies is not None else {"items": [{"t": NOW - 600}]},
            "promises": promises or {}, "state": state or {}, "now": NOW, "blender_live": live,
            "render": render or {}, "texts": texts or {}, "ledger": list(ledger)}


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
    "r_unsure": (ctx([job("J10", status="held", method_verdict="unsure", held_reason="U4 turn")], state={"unsure_baseline": ["J10"]}),
                 ctx([job("U1-NEW", status="done", method_verdict="unsure")], state={"unsure_baseline": ["J10"]})),
    "r_render_deps": (ctx([job("RENDER-S1", depends_on=["INV-U1-RECHECK", "U1-GEN-EVALDUMP"])]),
                      ctx([job("RENDER-S1", depends_on=["U1-GEN-BUILD"])])),
    "r_overrun": (ctx([job("U1-A", started_at="2026-12-25T01:45", est_min=10)]),
                  ctx([job("U1-A", started_at="2026-12-25T01:30", est_min=10)])),
    # REV-ROLES defect 9: only Blender work waiting counts (a running code job never does)
    "r_constraint": (ctx([job("U1-A"), job("U1-Q", status="waiting_blender_admission")], live=True),
                     ctx([job("U1-Q", status="waiting_blender_admission")], live=False)),
    "r_dailies": (ctx([job("U1-A")], dailies={"items": [{"t": NOW - 1800}]}),
                  ctx([job("U1-A")], dailies={"items": [{"t": NOW - 5400}]})),
    "r_estimate": (ctx(promises={"items": [{"kind": "estimate", "tracks": "render", "what": "U1 render", "told_finish": "2026-12-25T05:00"}]},
                       render={"finish": D.parse_t("2026-12-25T05:10")}),
                   ctx(promises={"items": [{"kind": "estimate", "tracks": "render", "what": "U1 render", "told_finish": "2026-12-25T04:25"}]},
                       render={"finish": D.parse_t("2026-12-25T05:00")},
                       state={"estimate_off": {"U1 render@2026-12-25T04:25": 1}})),   # 2nd consecutive run off (hysteresis)
    "r_promises": (ctx(promises={"items": [{"kind": "promise", "what": "preview", "t": "2026-12-25T01:58", "due": "2026-12-25T02:30"}]}),
                   ctx(promises={"items": [{"kind": "promise", "what": "preview", "t": "2026-12-25T01:00", "due": "2026-12-25T01:30"}]})),
    "r_ledger": (ctx([job("U1-A", request="H130"), job("FA-J3", status="held", held_reason="U5 turn", request="H105")],
                     ledger=D.parse_ledger("| 143 | Dec 25 01:56 | drift check | running | H130; building |\n"
                                           "| 107 | Dec 24 20:24 | grids | running | H105 audit |\n"
                                           "| 50 | Dec 23 | locks | waiting-on-Hadi | none |\n")),
                 ctx([job("U1-A", status="done", request="H130")],
                     ledger=D.parse_ledger("| 143 | Dec 25 01:56 | drift check | running | H130; building |\n"
                                           "| 52 | Dec 23 14:28 | cadence | scheduled | per mode |\n"))),
    "r_vocab": (ctx([job("U1-A"), job("U2-B", status="held", held_reason="turn")]),
                ctx([job("U1-A", status="applied"), job("U2-B", status="held")])),
    "r_mix": (ctx([job("U1-V1", kind="video"), job("U1-V2", kind="video"), job("U1-V3", kind="video"),
                   job("U1-S1", kind="system"), job("U1-S2", kind="system")]),
              ctx([job("U1-V1", kind="video"), job("U1-S1", kind="system"), job("U1-S2", kind="system"),
                   job("U1-V9", kind="video", status="scheduled")])),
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
