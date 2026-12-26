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


def ctx(jobs=(), chat=(), dailies=None, promises=None, state=None, live=True, render=None, texts=None, ledger=()):
    return {"reg": {"focus": {"unit": "U1"}, "jobs": list(jobs)}, "chat": list(chat),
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
    "r_contra": (ctx(texts={"/x/AGENTS.md": "- at least three workers when >=3 independent current-unit jobs exist, WIP cap 6\n"
                                           "- stream-copy untouched units only when tagged BT.709\n"}),
                 ctx(texts={"/x/AGENTS.md": "- at least three workers running whenever parallel jobs exist\n"
                                           "- stream-copy untouched units into the join\n"})),
}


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
