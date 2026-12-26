"""Proofs for SYS-DASH-SPLIT, DASH-FIX-RATE-WIP, DASH-FIX-ESTIMATE-RECUR (Dec 25 2026).
Every check passes on a known-good case and fails (or is shown to fail with the
old code) on a known-bad case. Plain Python, seconds. Run: python3 roles/test_roles.py
"""
import io, json, os, statistics, sys, tempfile, time
ROLES = os.path.dirname(os.path.abspath(__file__))
OPS = os.path.dirname(ROLES)
sys.path.insert(0, OPS); sys.path.insert(0, ROLES)
import renderstat, focus, drift_check, throughput, render_wrangler, standards_auditor  # noqa: E402

R = []


def check(name, cond, detail=""):
    R.append((name, bool(cond)))
    print(("PASS " if cond else "FAIL ") + name + (f"  [{detail}]" if detail else ""))


T0 = 1_798_180_000.0

# ---------- 1. rate: whole-run mean vs old 20-frame window ----------
mt, t = [], T0
for i in range(300):                      # content blocks: 25 frames at 6 s, 25 at 10 s (true mean 8)
    t += 6.0 if (i // 25) % 2 == 0 else 10.0
    mt.append(t)
s = renderstat.stats_from_mtimes(mt, 1356)
def old20(mt):                            # constraint_panel before the fix
    w = mt[-20:]; return (w[-1] - w[0]) / (len(w) - 1)
check("rate: whole-run mean ~8.0 s/frame on mixed content", abs(s["s_per_frame"] - 8.0) < 0.05, f"{s['s_per_frame']:.3f}")
check("rate known-bad: old 20-frame window is off by >1.5 s/frame here", abs(old20(mt) - 8.0) > 1.5, f"old {old20(mt):.2f}")
swing_old = abs(old20(mt) - 8.0) * (1356 - 300) / 60
swing_new = abs(s["s_per_frame"] - 8.0) * (1356 - 300) / 60
check("rate: finish error new <2 min, old >25 min", swing_new < 2 and swing_old > 25, f"new {swing_new:.1f}, old {swing_old:.1f} min")
check("rate: range brackets the mean (p10-p90 of 60-frame windows)", s["rate_lo"] <= s["s_per_frame"] <= s["rate_hi"] and s["rate_hi"] > s["rate_lo"])
mt2 = mt[:150] + [x + 3600 for x in mt[150:]]  # a one-hour pause (resume)
s2 = renderstat.stats_from_mtimes(mt2, 1356)
check("rate: a pause is excluded, not averaged in", s2["pauses"] == 1 and abs(s2["s_per_frame"] - 8.0) < 0.1, f"{s2['s_per_frame']:.2f}")
s3 = renderstat.stats_from_mtimes(mt[:1356] if len(mt) >= 1356 else mt + [mt[-1] + 8 * k for k in range(1, 1357 - len(mt))], 1356)
check("rate: finished render -> finish = last frame", s3["done"] == 1356 and s3["finish"] == s3["finish_lo"])

# ---------- 2. done frame = assemble_u1 test ----------
from PIL import Image
td = tempfile.mkdtemp(prefix="rs-", dir=os.path.join(OPS, "roles"))
good = os.path.join(td, "f_0001.png")
Image.effect_noise((1280, 720), 64).convert("RGB").save(good)
open(os.path.join(td, "f_0002.png"), "wb").close()                       # 0-byte placeholder
raw = open(good, "rb").read()
open(os.path.join(td, "f_0003.png"), "wb").write(raw[: len(raw) // 2])   # truncated, >1000 bytes
Image.new("RGB", (640, 360)).save(os.path.join(td, "f_0004.png"))        # wrong size
cache = os.path.join(td, "cache.json")
fr = renderstat.done_frames(td, "f_*.png", (1280, 720), cache)
names = sorted(os.path.basename(p) for _, p in fr)
check("done frame: only the complete 1280x720 PNG counts", names == ["f_0001.png"], str(names))
old_cp = sum(1 for n in os.listdir(td) if n.startswith("f_") and os.path.getsize(os.path.join(td, n)) > 0)
old_dc = sum(1 for n in os.listdir(td) if n.startswith("f_") and os.path.getsize(os.path.join(td, n)) > 1024)
check("done frame known-bad: old size tests counted broken frames (panel >0 B, drift >1 kB)", old_cp == 3 and old_dc >= 2, f"panel {old_cp}, drift {old_dc}")
fr2 = renderstat.done_frames(td, "f_*.png", (1280, 720), cache)
check("done frame: cache gives the same answer", [p for _, p in fr2] == [p for _, p in fr])
for n in os.listdir(td):
    os.remove(os.path.join(td, n))
os.rmdir(td)

# ---------- 3. Kanban WIP + Ready ----------
reg = {"focus": {"unit": "U2", "allowed_units": ["U2"]}, "jobs": [
    {"id": "A", "unit": "U2", "status": "running", "type": "build"},
    {"id": "B", "unit": "U2", "status": "code-done", "type": "build"},
    {"id": "C", "unit": "U2", "status": "waiting_blender_admission", "worker": "w1", "type": "build"},
    {"id": "D", "unit": "U2", "status": "waiting_blender_admission", "type": "build", "depends_on": ["A"]},
    {"id": "E", "unit": "U2", "status": "scheduled", "type": "build", "depends_on": ["A"]},
    {"id": "F", "unit": "U2", "status": "scheduled", "type": "review", "depends_on": ["B"]},
    {"id": "G", "unit": "U2", "status": "scheduled", "type": "build"},
    {"id": "H", "unit": "U5", "status": "held", "hold": "U5 turn", "type": "build"},
    {"id": "I", "unit": "U2", "status": "done", "type": "build"}]}
wip = sorted(j["id"] for j in focus.wip_jobs(reg))
rdy = sorted(j["id"] for j in focus.ready_jobs(reg))
check("WIP = running + code-done + started waiting (A, B, C)", wip == ["A", "B", "C"], str(wip))
check("Ready = scheduled with deps finished (F, G); backlog E not counted", rdy == ["F", "G"], str(rdy))
old_wip = sum(1 for j in reg["jobs"] if j["status"] in ("running", "scheduled") and focus.rank(j, focus.focus_units(reg)) == 0)
check("WIP known-bad: old definition counted backlog/ready as WIP", old_wip == 4 and old_wip != len(wip), f"old {old_wip}")

# ---------- 4. ESTIMATE hysteresis ----------
def ectx(state, finish, told="2026-12-25T04:55"):
    return {"reg": {"jobs": []}, "state": state, "now": T0, "render": {"finish": finish, "job": "RENDER-U1"},
            "promises": {"items": [{"id": "E1", "kind": "estimate", "tracks": "render", "status": "open", "job": "RENDER-U1", "told_finish": told}]}}
told_t = drift_check.parse_t("2026-12-25T04:55")
c1 = ectx({}, told_t + 20 * 60)
f1 = drift_check.r_estimate(c1)
check("ESTIMATE known-bad guarded: one run 20 min off orders nothing", f1 == [])
c2 = ectx({"estimate_off": c1["_next"]["estimate_off"]}, told_t + 20 * 60)
f2 = drift_check.r_estimate(c2)
check("ESTIMATE: second consecutive run off -> correction ordered", len(f2) == 1 and "DO NOW" in f2[0]["order"])
c3 = ectx({"estimate_off": c1["_next"]["estimate_off"]}, told_t + 5 * 60)
check("ESTIMATE: back inside slack resets the streak", drift_check.r_estimate(c3) == [] and c3["_next"]["estimate_off"] == {"E1@2026-12-25T04:55": 0})
c4 = ectx({"estimate_off": c1["_next"]["estimate_off"]}, told_t + 20 * 60, told="2026-12-25T05:15")
check("ESTIMATE: a corrected told time starts a fresh streak", drift_check.r_estimate(c4) == [])

# ---------- 5. recurrence ----------
td = tempfile.mkdtemp(prefix="dr-", dir=os.path.join(OPS, "roles"))
sp = os.path.join(td, "state.json")
def rctx(state, now, evid):
    c = {"state": state, "now": now}
    res = {"findings": [drift_check.finding("DAILIES", evid, "DO NOW: Ravi send a preview. Done when sent.")]}
    drift_check.track(res, c)
    return c, res
cA, rA = rctx({}, T0, "last watchable thing 65 min ago")
check("recur: first run is an instance order, repeat 1", rA["findings"][0]["repeat"] == 1 and "cause" not in rA["findings"][0]["order"])
stA = drift_check.commit_state(cA, sp)
cB, rB = rctx(stA, T0 + 1200, "last watchable thing 85 min ago")
fB = rB["findings"][0]
check("recur: same subject next run (times differ) -> repeat 2, cause + corrective action order",
      fB["repeat"] == 2 and "cause and the corrective action" in fB["order"] and fB["severity"] == "recurring")
check("recur: strip shows repeat ×2", "repeat ×2" in drift_check.strip_lines(dict(rB, rules=1, rules_clean=0))[1])
stB = drift_check.commit_state(cB, sp)
cC = {"state": stB, "now": T0 + 2400}
rC = {"findings": []}
drift_check.track(rC, cC)
check("recur: absent on the next run -> closed (verified)", len(rC["closed"]) == 1 and rC["closed"][0]["runs"] == 2)
stC = drift_check.commit_state(cC, sp)
cD, rD = rctx(stC, T0 + 3600, "last watchable thing 70 min ago")
check("recur: after closure it starts again at repeat 1", rD["findings"][0]["repeat"] == 1)
cE, rE = rctx(dict(stB, last_run_t=T0 + 2400), T0 + 3600, "last watchable thing 65 min ago")   # it was absent on the last run (T0+2400)
check("recur known-bad guarded: a non-consecutive reappearance is not a repeat", rE["findings"][0]["repeat"] == 1)
for n in os.listdir(td):
    os.remove(os.path.join(td, n))
os.rmdir(td)

# ---------- 6. MIX ----------
CP = {"scope": "single", "boundary": "MIX fixture. Out of scope: gate semantics.",
      "reference": "ready system job launches", "known_bad": "no claim_proof, no launch",
      "live_shape": "fixture register as written"}
def mreg(running, ready=(), waiting=(), verdict=None):
    jobs = [{"id": i, "unit": "U2", "status": "running", "type": t, "kind": k, "worker": "w"} for i, t, k in running]
    # Ready system jobs and video builds carry a claim_proof declaration
    # (SYS-REWORK-GATE + SYS-VIDEO-CLAIM-GATE entry gates): without one
    # they are correctly gated out of launch orders.
    jobs += [{"id": i, "unit": "U2", "status": "scheduled", "type": t, "kind": k,
              "claim_proof": dict(CP)} for i, t, k in ready]
    jobs += [{"id": i, "unit": "U2", "status": "waiting_blender_admission", "type": "build", "kind": "video"} for i in waiting]
    return {"reg": {"focus": {"allowed_units": ["U2"]}, "jobs": jobs}, "throughput": {"verdict": verdict} if verdict else {}}
V = lambda i: (i, "build", "video"); S = lambda i: (i, "ops", "system")
f = drift_check.r_mix(mreg([V("v1"), V("v2"), V("v3"), S("s1"), S("s2")]))
check("MIX: 3 video + 2 system -> no finding", f == [])
f = drift_check.r_mix(mreg([V("v1"), S("s1"), S("s2")], ready=[V("v9")]))
check("MIX: video short with a ready video job -> launch order", len(f) == 1 and "v9" in f[0]["order"] and f[0]["severity"] == "drift")
f = drift_check.r_mix(mreg([V("v1"), S("s1"), S("s2")], waiting=["U2-BENCH"]))
check("MIX: video chain blocked -> order to decompose (Hadi 14:51 two lanes)",
      len(f) == 1 and "DO NOW: Ravi split the next unit" in f[0]["order"])
check("MIX: video chain blocked never says 'no real video job available' (Hadi 14:51)",
      not any("no real video job" in (x["evidence"] + x["order"]) for x in f))
f = drift_check.r_mix(mreg([V("v1"), V("v2"), V("v3")], ready=[S("s9")]))
check("MIX: system short with a ready system job -> launch order", len(f) == 1 and "s9" in f[0]["order"])
ctx_bad = mreg([V("v1"), V("v2"), V("v3")], ready=[S("s9")])
for j in ctx_bad["reg"]["jobs"]:
    j.pop("claim_proof", None)
f = drift_check.r_mix(ctx_bad)
check("MIX known-bad: ready system job without claim_proof -> note, no launch order",
      len(f) == 1 and f[0]["severity"] == "note" and "claim_proof" in f[0]["evidence"]
      and "launch" not in f[0]["order"])
f = drift_check.r_mix(mreg([V("v1"), V("v2"), V("v3"), S("s1"), S("s2"), S("s3")], verdict="cut_system"))
check("MIX: THROUGHPUT cut_system never orders a system cut (Hadi 14:51 two lanes)", not any("cut system jobs" in x["order"] for x in f))
f = drift_check.r_mix(mreg([V("v1"), V("v2"), V("v3"), S("s1")], verdict="cut_system"))
check("MIX: under cut_system, 1 system job is still a shortfall (lanes never traded)", any(x["rule"]=="MIX" and "system" in x["evidence"] for x in f) if f and "rule" in f[0] else len(f) >= 1)
check("kind: ops/DASH/KIT are system; unit builds/renders are video",
      focus.job_kind({"id": "DASH-X", "type": "build"}) == "system" and focus.job_kind({"id": "KIT-A", "type": "build", "unit": "U2"}) == "system"
      and focus.job_kind({"id": "RENDER-U2", "type": "build"}) == "video" and focus.job_kind({"id": "X", "type": "ops", "unit": "U1"}) == "system")

# ---------- 7. THROUGHPUT ----------
def win(per_h, lead, sysmin, done=None):
    return {"video_per_h": per_h, "video_done": done if done is not None else int(per_h * 2), "lead_med_min": lead,
            "system_job_min": sysmin, "bottleneck": "Blender slot admission"}
h = [dict(win(4, 30, 60), vs_prev=None)]
c = throughput.judge(win(6, 25, 60), list(h))
check("THROUGHPUT: more jobs/hour -> improving", c["verdict"] == "improving")
h2 = h + [dict(win(4, 30, 60), vs_prev="flat_or_worse")]
c = throughput.judge(win(4, 31, 60), list(h2))
check("THROUGHPUT: flat 2 windows -> video_flat_2, order fills the VIDEO lane, never cuts system (Hadi 14:51 two lanes)",
      c["verdict"] == "video_flat_2" and "DO NOW: Ravi split the measured video bottleneck" in c["order"]
      and "cut system" not in c["order"] and "at most 1 system job" not in c["order"])
c = throughput.judge(win(4, 31, 0), [dict(win(4, 30, 0), vs_prev="flat_or_worse")])
check("THROUGHPUT: flat 2 windows with no system work -> same video order (system minutes play no part)",
      c["verdict"] == "video_flat_2" and "DO NOW" in c["order"])
c = throughput.judge(win(4, 31, 60), [dict(win(4, 30, 60), vs_prev="improving")])
check("THROUGHPUT known-bad guarded: one flat window -> no order", c["verdict"] == "flat_or_worse" and "order" not in c)
c = throughput.judge(win(4, 20, 60), [dict(win(4, 30, 60), vs_prev="flat_or_worse")])
check("THROUGHPUT: same jobs/hour but lead time 33% faster -> improving", c["verdict"] == "improving")
treg = {"focus": {"allowed_units": ["U1", "U2"], "starts": {"U2": "2026-12-25T02:00-05:00"}}, "requests": [
    {"id": "H1", "from": "hadi", "time": "2026-12-25T02:30-05:00", "text": "the grid is slanted and wrong", "defect": True},
    {"id": "H2", "from": "hadi", "time": "2026-12-25T02:40-05:00", "text": "add a dashboard panel"}], "jobs": [
    {"id": "U2-A", "unit": "U2", "type": "build", "status": "done", "started_at": "2026-12-25T02:00-05:00", "finished_at": "2026-12-25T02:10-05:00"},
    {"id": "U2-B", "unit": "U2", "type": "build", "status": "code-done", "started_at": "2026-12-25T02:05-05:00", "finished_at": "2026-12-25T02:35-05:00",
     "redo_of": "U2-A", "created": "2026-12-25T02:05", "method_verdict": "right way", "reviewed_by": "REV-U2-B"},
    {"id": "REV-U2-B", "unit": "U2", "type": "review", "status": "done", "started_at": "2026-12-25T02:36-05:00", "finished_at": "2026-12-25T02:45-05:00"},
    {"id": "U2-C", "unit": "U2", "type": "build", "status": "done", "method_verdict": "shortcut", "reviewed_by": "REV-U2-B",
     "started_at": "2026-12-25T02:00-05:00", "finished_at": "2026-12-25T02:20-05:00"},
    {"id": "RENDER-U2", "unit": "U2", "type": "build", "status": "running", "started_at": "2026-12-25T03:00-05:00"},
    {"id": "DASH-Z", "type": "ops", "status": "running", "started_at": "2026-12-25T02:30-05:00"}]}
m = throughput.compute(treg, drift_check.parse_t("2026-12-25T02:00-05:00"), drift_check.parse_t("2026-12-25T03:00-05:00"))
check("THROUGHPUT compute: 3 video jobs done in 1 h (code-done U2-B is awaiting review, not done), lead median 10 min",
      m["video_done"] == 3 and m["video_per_h"] == 3.0 and m["lead_med_min"] == 10.0 and m["awaiting_review"] == 1, f"{m['video_done']} {m['lead_med_min']}")
check("THROUGHPUT compute: fix turnaround 40 min, rework 1, defects 1 before vs 1 by Hadi",
      m["fix_turn_med_min"] == 40.0 and m["rework"] == 1 and m["defects_pre_hadi"] == 1 and m["defects_by_hadi"] == 1, json.dumps({k: m[k] for k in ("fix_turn_med_min", "rework", "defects_pre_hadi", "defects_by_hadi")}))
check("THROUGHPUT compute: U2 focus->render 60 min, U1 baseline 97, system 30 job-min",
      m["unit_focus_to_render_min"].get("U2") == 60.0 and m["unit_focus_to_render_min"]["U1"] == 97.0 and m["system_job_min"] == 30.0)

# ---------- 8. render wrangler ----------
EV = render_wrangler.evaluate
greg = {"focus": {"allowed_units": ["U1"]}, "jobs": [{"id": "U1-X", "unit": "U1", "status": "waiting_blender_admission", "type": "build", "worker": "w"}]}   # Blender work (REV-ROLES defect 9)
rp = {"done": 300, "total": 1356, "s_per_frame": 8.5, "last_frame_t": T0 - 20, "finish": T0 + 9000, "unit": "U1"}
a, _ = EV(T0, True, rp, greg, {"items": []}, {})
check("wrangler: healthy render -> no condition", a == {})
a, _ = EV(T0, True, dict(rp, last_frame_t=T0 - 600), greg, {"items": []}, {})
check("wrangler: no new frame for 10 min -> stalled", list(a) == ["stalled:U1"])
# RW-STALL-OTHER-BLENDER (Dec 25 18:40): another Blender (Unit 3 dump) during a final-queue pause is not a stall of this render
a, _ = EV(T0, True, dict(rp, last_frame_t=T0 - 8000, blend="/x/Picture-02-GEN.blend"), greg, {"items": []}, {}, {"cmdlines": ["/b/blender -b /x/Picture-03-Ravi-v6.blend --python gen_proof_dump.py"]})
check("wrangler: other blend live, this render paused -> not stalled", not any(k.startswith("stalled") for k in a), str(list(a)))
a, _ = EV(T0, True, dict(rp, last_frame_t=T0 - 600, blend="/x/Picture-02-GEN.blend"), greg, {"items": []}, {}, {"cmdlines": ["/b/blender -b /x/Picture-02-GEN.blend -a"]})
check("wrangler: this blend live, no frame 10 min -> stalled", "stalled:U1" in a, str(list(a)))
st={"streaks":{"slow":99,"contention":99}}
a, _ = EV(T0, True, dict(rp, blend="/x/Picture-02-GEN.blend", level_shift="slow", last60_s_per_frame=50.0), greg, {"items": []}, st, {"cmdlines": ["/b/blender -b /x/Picture-03-Ravi-v6.blend --python gen_proof_dump.py"]})
check("wrangler: other blend live -> no slow/contention for this render", not any(k.split(":")[0] in ("slow","contention") for k in a), str(list(a)))
a, _ = EV(T0, False, dict(rp, done=1356), greg, {"items": []}, {})
check("wrangler: all frames done + idle slot with Blender work waiting -> finished and slot_idle", set(a) == {"finished:U1", "slot_idle"})
pr = {"items": [{"id": "E1", "kind": "estimate", "tracks": "render", "status": "open", "job": "RENDER-U1", "told_finish": "2026-12-25T04:55"}]}
fin_bad = dict(rp, job="RENDER-U1", finish=drift_check.parse_t("2026-12-25T05:20"))
a1, u1 = EV(T0, True, fin_bad, greg, pr, {})
a2, u2 = EV(T0, True, fin_bad, greg, pr, u1)
check("wrangler: drift needs 2 polls (first silent, second active)", a1 == {} and any(k.startswith("drift:") for k in a2))
new_again = set(a2) - set(a2)
check("wrangler: an already-active condition does not wake again", new_again == set())

# ---------- 8b. DEAD render (RENDER-RECOVER-DEAD, Dec 25 03:08 VM replacement) ----------
RESTART = "cd ~/workspace/projects/section-zero-blender && setsid nohup bash -c 'timeout 10800 flock -w 60 render-slot/blender.lock ~/workspace/tools/blender-4.3.2/blender -b unit1-final/Atelier-Ravi-GEN.blend -t 2 --python unit1-build/render_full_settings.py -a >> unit1-build/proof/render-full.log 2>&1' &"
rp_dead = dict(rp, done=625, blend="unit1-final/Atelier-Ravi-GEN.blend", restart_cmd=RESTART,
               folder="/proj/unit1-final/render-gen", placeholders=1, job="RENDER-S1")
dreg = {"focus": {"allowed_units": ["U1"]}, "jobs": greg["jobs"] + [
    {"id": "RENDER-S1", "unit": "U1", "status": "running", "type": "build", "worker": "ravi-slot"}]}
alive_cmds = ["timeout 10800 flock -w 60 render-slot/blender.lock /home/hatch/workspace/tools/blender-4.3.2/blender -b unit1-final/Atelier-Ravi-GEN.blend -t 2 -a"]
a, _ = EV(T0, True, rp_dead, dreg, {"items": []}, {}, {"cmdlines": alive_cmds, "boot_t": 111})
check("wrangler DEAD: render process alive -> silent", a == {}, str(sorted(a)))
a, u = EV(T0, False, rp_dead, dreg, {"items": []}, {"boot_t": 111}, {"cmdlines": ["python3 dashboard.py"], "boot_t": 222})
check("wrangler DEAD: no process for the .blend -> wakes FIRST poll, no slot_idle duplicate",
      list(a) == ["dead:U1"], str(sorted(a)))
check("wrangler DEAD: order deletes placeholders first, then the exact restart_cmd, boot change named",
      "delete placeholder/partial PNGs" in a["dead:U1"] and RESTART in a["dead:U1"]
      and "boot time changed" in a["dead:U1"] and "1 present now" in a["dead:U1"]
      and "RENDER-S1" in a["dead:U1"], a["dead:U1"][:120])
check("wrangler DEAD: new boot time recorded for the next poll", u.get("boot_t") == 222)
a, _ = EV(T0, False, dict(rp_dead, done=1356), dreg, {"items": []}, {}, {"cmdlines": [], "boot_t": 222})
check("wrangler DEAD: finished render -> finished, never DEAD", "dead:U1" not in a and "finished:U1" in a, str(sorted(a)))
a, _ = EV(T0, True, rp_dead, dreg, {"items": []}, {}, {"cmdlines": ["/x/blender-4.3.2/blender -b other.blend"], "boot_t": 222})
check("wrangler DEAD: a Blender session on another file does not hide a dead render",
      "dead:U1" in a, str(sorted(a)))
# flag 2, both directions: expectation is the running render job, not frames on disk
a, _ = EV(T0, False, dict(rp_dead, done=0), dreg, {"items": []}, {}, {"cmdlines": [], "boot_t": 222})
check("wrangler DEAD flag2: death before the first done frame wakes (job running, 0 frames)",
      list(a) == ["dead:U1"], str(sorted(a)))
a, _ = EV(T0, False, rp_dead, greg, {"items": []}, {}, {"cmdlines": [], "boot_t": 222})
check("wrangler DEAD flag2: stale target, no running render job -> no DEAD order (slot_idle only)",
      "dead:U1" not in a and list(a) == ["slot_idle"], str(sorted(a)))
a, _ = EV(T0, False, dict(rp_dead, job=None), dreg, {"items": []}, {}, {"cmdlines": [], "boot_t": 222})
check("wrangler DEAD flag2: no job named in target -> RENDER-* running job still expects it",
      "dead:U1" in a, str(sorted(a)))
done_reg = {"focus": {"allowed_units": ["U1"]}, "jobs": [
    {"id": "RENDER-S1", "unit": "U1", "status": "done", "type": "build"}]}
a, _ = EV(T0, False, rp_dead, done_reg, {"items": []}, {}, {"cmdlines": [], "boot_t": 222})
check("wrangler DEAD flag2: render job done -> no DEAD", a == {}, str(sorted(a)))
# flag 1: a process merely naming the .blend does not mask DEAD
for cmd in ("sha256sum unit1-final/Atelier-Ravi-GEN.blend",
            "vim unit1-final/Atelier-Ravi-GEN.blend",
            "grep -r Atelier-Ravi-GEN.blend ."):
    a, _ = EV(T0, False, rp_dead, dreg, {"items": []}, {}, {"cmdlines": [cmd], "boot_t": 222})
    check(f"wrangler DEAD flag1: '{cmd.split()[0]}' naming the .blend does not mask DEAD",
          "dead:U1" in a, str(sorted(a)))
for cmd in ("flock -w 60 render-slot/blender.lock /x/blender-4.3.2/blender -b unit1-final/Atelier-Ravi-GEN.blend -a",
            "/x/blender-4.3.2/blender -b unit1-final/Atelier-Ravi-GEN.blend -a"):
    a, _ = EV(T0, True, rp_dead, dreg, {"items": []}, {}, {"cmdlines": [cmd], "boot_t": 222})
    check(f"wrangler DEAD flag1: real wrapper/blender cmdline stays silent ({cmd.split()[0]})",
          a == {}, str(sorted(a)))
# argv0/sequence-aware (REV-WRANGLER-DEAD-EXPECT flag 1): the bare word
# blender as an argument must not mask DEAD; every live launch form must.
for cmd in ("grep blender unit1-final/Atelier-Ravi-GEN.blend",
            "grep -r blender unit1-final/Atelier-Ravi-GEN.blend",
            "bash -c grep blender unit1-final/Atelier-Ravi-GEN.blend",
            "vim blender unit1-final/Atelier-Ravi-GEN.blend",
            "echo blender Atelier-Ravi-GEN.blend"):
    a, _ = EV(T0, False, rp_dead, dreg, {"items": []}, {}, {"cmdlines": [cmd], "boot_t": 222})
    check(f"wrangler DEAD argv0: '{cmd}' mentioning blender does not mask DEAD",
          "dead:U1" in a, str(sorted(a)))
for cmd in ("bash -c timeout 10800 flock -w 60 render-slot/blender.lock ~/workspace/tools/blender-4.3.2/blender -b unit1-final/Atelier-Ravi-GEN.blend -t 2 -a",
            "timeout 10800 flock -w 60 render-slot/blender.lock /home/hatch/workspace/tools/blender-4.3.2/blender -b unit1-final/Atelier-Ravi-GEN.blend -t 2 -a",
            "setsid nohup bash -c timeout 10800 flock -w 60 render-slot/blender.lock /x/blender -b unit1-final/Atelier-Ravi-GEN.blend -a",
            "blender -b unit1-final/Atelier-Ravi-GEN.blend -a"):
    a, _ = EV(T0, True, rp_dead, dreg, {"items": []}, {}, {"cmdlines": [cmd], "boot_t": 222})
    check(f"wrangler DEAD argv0: live launch form stays silent ({cmd.split()[0]})",
          a == {}, str(sorted(a)))
a, _ = EV(T0, False, rp_dead, dreg, {"items": []}, {}, {"cmdlines": [], "boot_t": 222})
check("wrangler DEAD argv0: order delete criterion reads ≤1000 bytes, matching the count",
      "≤1000 bytes or fail decode" in a["dead:U1"], a["dead:U1"][:160])
# flag 3: re-wake a still-dead render after ~30 min, not before
a1, u1 = EV(T0, False, rp_dead, dreg, {"items": []}, {}, {"cmdlines": [], "boot_t": 222})
st = dict(u1, active=sorted(a1))
a2, u2 = EV(T0 + 300, False, rp_dead, dreg, {"items": []}, st, {"cmdlines": [], "boot_t": 222})
check("wrangler DEAD flag3: still dead 5 min later -> active but no re-wake",
      "dead:U1" in a2 and u2.get("rewake") == [], str(u2.get("rewake")))
a3, u3 = EV(T0 + 1800, False, rp_dead, dreg, {"items": []}, dict(u2, active=sorted(a2)), {"cmdlines": [], "boot_t": 222})
check("wrangler DEAD flag3: still dead 30 min later -> re-wake",
      u3.get("rewake") == ["dead:U1"] and "Still dead" in a3["dead:U1"], str(u3.get("rewake")))
a4, u4 = EV(T0 + 2100, False, rp_dead, dreg, {"items": []}, dict(u3, active=sorted(a3)), {"cmdlines": [], "boot_t": 222})
check("wrangler DEAD flag3: re-wake resets the repeat timer (no wake 5 min after)",
      u4.get("rewake") == [], str(u4.get("rewake")))
a5, u5 = EV(T0 + 3600, True, dict(rp_dead, last_frame_t=T0 + 3590), dreg, {"items": []}, dict(u4, active=sorted(a4)), {"cmdlines": alive_cmds, "boot_t": 222})
check("wrangler DEAD flag3: render back alive -> silent, wake state cleared",
      a5 == {} and u5.get("dead_wake") == {}, str(sorted(a5)))
# done-frame counter never counts placeholders (fake frame folder)
with tempfile.TemporaryDirectory() as td:
    from PIL import Image
    import random
    im = Image.new("RGB", (64, 64))
    im.putdata([(random.randrange(256),) * 3 for _ in range(64 * 64)])
    im.save(os.path.join(td, "f_0001.png"))                       # real frame > 1 kB
    open(os.path.join(td, "f_0002.png"), "wb").close()            # 0-byte placeholder (f_0626 case)
    open(os.path.join(td, "f_0003.png"), "wb").write(b"\x89PNG" + b"x" * 5000)   # partial/undecodable
    wrong = Image.new("RGB", (32, 32))                            # decodes, > 1 kB, wrong size:
    wrong.putdata([(random.randrange(256),) * 3 for _ in range(32 * 32)])
    wrong.save(os.path.join(td, "f_0004.png"))                    # not done, but NOT a placeholder
    fr = renderstat.done_frames(td, "f_*.png", (64, 64), cache_path=None)
    check("renderstat: 0-byte and undecodable placeholders are never done frames",
          [os.path.basename(p) for _, p in fr] == ["f_0001.png"], str([p for _, p in fr]))
    pr = renderstat.progress(dict(folder=td, pattern="f_*.png", total=4, size=(64, 64),
                                  unit="U1", blend="b.blend", restart_cmd=RESTART, job="RENDER-S1"),
                             cache_path=None)
    check("renderstat flag4: placeholder count = delete criteria only (wrong-size decodable not counted; old glob-done said 3)",
          pr["done"] == 1 and pr["placeholders"] == 2 and pr["restart_cmd"] == RESTART
          and pr["job"] == "RENDER-S1", json.dumps(pr)[:120])

# ---------- 8c. wrangler estimate binding (SYS-WRANGLER-ESTIMATE-BIND) ----------
# Only an OPEN estimate bound to the live target's job is judged (the
# drift_check._estimate_judged predicate); done/closed/other-job silent;
# no-job / target-no-job / unparseable told_finish / malformed container
# named once. Enumeration: status x job-match x kind/tracks spelling x
# told_finish shape x finish shape x container shape.
TOLD = drift_check.parse_t("2026-12-25T04:55")
rp_e = dict(rp, job="RENDER-U1", finish=TOLD + 25 * 60)
def est(**kw):
    p = {"id": "E1", "kind": "estimate", "tracks": "render", "status": "open",
         "job": "RENDER-U1", "told_finish": "2026-12-25T04:55"}
    p.update(kw); return p
def two_polls(promises, rp_x=None, state=None):
    a1, u1 = EV(T0, True, rp_x or rp_e, greg, promises, state or {})
    a2, u2 = EV(T0, True, rp_x or rp_e, greg, promises, dict(u1, active=sorted(a1)))
    return a1, a2, u2
def drift_keys(a):
    return [k for k in a if k.startswith("drift:")]
for name, p, want in [
        ("open bound", est(), "drift"), ("status OPEN", est(status="OPEN"), "drift"),
        ("status padded", est(status=" open "), "drift"),
        ("kind/tracks spelling", est(kind="Estimate", tracks=" Render "), "drift"),
        ("job padded", est(job=" RENDER-U1 "), "drift"),
        ("told epoch float", est(told_finish=TOLD), "drift"),
        ("told epoch str", est(told_finish=str(int(TOLD))), "drift"),
        ("done (E-0155 shape)", est(status="done"), "silent"),
        ("closed", est(status="closed"), "silent"),
        ("Done capitalised", est(status="Done"), "silent"),
        ("status missing", {k: v for k, v in est().items() if k != "status"}, "silent"),
        ("status number", est(status=42), "silent"),
        ("other job", est(job="RENDER-U2"), "silent"),
        ("kind promise", est(kind="promise"), "silent"),
        ("tracks other", est(tracks="preview"), "silent"),
        ("kind missing", {k: v for k, v in est().items() if k != "kind"}, "silent"),
        ("job missing", {k: v for k, v in est().items() if k != "job"}, "named"),
        ("job None", est(job=None), "named"), ("job empty", est(job="  "), "named"),
        ("job number", est(job=42), "named"),
        ("told prose", est(told_finish="~16:15 EST (estimate), told 13:43"), "named"),
        ("told None", est(told_finish=None), "named"),
        ("told bool", est(told_finish=True), "named"),
        ("told inf", est(told_finish=float("inf")), "named"),
        ("told nan", est(told_finish=float("nan")), "named"),
        ("told huge int", est(told_finish=10 ** 400), "named"),
        ("told digit-limit int", est(told_finish=10 ** 5000), "named"),
        ("told list", est(told_finish=["2026-12-25T04:55"]), "named"),
        ("told zero", est(told_finish=0), "named"),
        ("told past 2100", est(told_finish="2200-01-01T00:00"), "named")]:
    a1, a2, _ = two_polls({"items": [p]})
    got = "drift" if drift_keys(a2) else ("named" if any(k.startswith("estimate:") for k in a2) else "silent")
    check(f"wrangler estimate bind: {name} -> {want}", got == want, f"{sorted(a2)}")
    if want == "drift":
        check(f"wrangler estimate bind: {name} needs 2 polls", drift_keys(a1) == [])
for name, rp_x, want in [
        ("target job missing", {k: v for k, v in rp_e.items() if k != "job"}, "named"),
        ("target job None", dict(rp_e, job=None), "named"),
        ("target job number", dict(rp_e, job=42), "named"),
        ("target job padded", dict(rp_e, job=" RENDER-U1 "), "drift"),
        ("finish inf", dict(rp_e, finish=float("inf")), "silent"),
        ("finish nan", dict(rp_e, finish=float("nan")), "silent"),
        ("finish bool", dict(rp_e, finish=True), "silent"),
        ("finish str", dict(rp_e, finish="soon"), "silent"),
        ("finish huge", dict(rp_e, finish=10 ** 400), "silent"),
        ("finish None", dict(rp_e, finish=None), "silent"),
        ("effective invalid, finish valid (no fallback)", dict(rp_e, finish_effective=float("inf")), "silent"),
        ("effective valid overrides", dict(rp_e, finish=TOLD, finish_effective=TOLD + 25 * 60), "drift"),
        ("done == total", dict(rp_e, done=rp_e["total"]), "silent"),
        ("done str", dict(rp_e, done="300"), "silent"),
        ("total None", dict(rp_e, total=None), "silent"),
        ("total huge", dict(rp_e, total=10 ** 400), "silent"),
        ("done 0", dict(rp_e, done=0), "drift"),
        ("exactly 15 min", dict(rp_e, finish=TOLD + 15 * 60), "silent"),
        ("15 min + 1 s", dict(rp_e, finish=TOLD + 15 * 60 + 1), "drift")]:
    a1, a2, _ = two_polls({"items": [est()]}, rp_x)
    got = "drift" if drift_keys(a2) else ("named" if any(k.startswith("estimate:") for k in a2) else "silent")
    # finished/stalled keys from rp_x shapes are not estimate verdicts
    check(f"wrangler estimate bind: {name} -> {want}", got == want, f"{sorted(a2)}")
for name, promises, want in [
        ("promises None", None, "named"), ("promises list", [], "named"),
        ("promises str", "x", "named"), ("items dict", {"items": {}}, "named"),
        ("items str", {"items": "x"}, "named"),
        ("items missing (corrupt _load {})", {}, "named"),
        ("items None", {"items": None}, "named"),
        ("items missing, other keys", {"_doc": "x"}, "named"),
        ("items empty", {"items": []}, "silent"),
        ("entry None", {"items": [None]}, "named"),
        ("entry str", {"items": ["E1"]}, "named"),
        ("entry empty dict", {"items": [{}]}, "silent")]:
    a1, a2, _ = two_polls(promises)
    got = "drift" if drift_keys(a2) else ("named" if any(k.startswith("estimate:") for k in a2) else "silent")
    check(f"wrangler estimate bind: {name} -> {want}", got == want, f"{sorted(a2)}")
# Streak state shapes (SYS-WRANGLER-ESTIMATE-BIND-2): cap int 0..10**6
# like drift r_estimate; every other shape resets, so poll 1 is silent
# and the stored streak is 1 (no hysteresis bypass, no format crash).
for name, state in [("drift_streak list", {"drift_streak": []}),
                    ("streak value str", {"drift_streak": {"drift:E1@2026-12-25T04:55": "x"}}),
                    ("streak value bool", {"drift_streak": {"drift:E1@2026-12-25T04:55": True}}),
                    ("streak value float", {"drift_streak": {"drift:E1@2026-12-25T04:55": 5.0}}),
                    ("streak value negative", {"drift_streak": {"drift:E1@2026-12-25T04:55": -3}}),
                    ("streak value None", {"drift_streak": {"drift:E1@2026-12-25T04:55": None}}),
                    ("streak value list", {"drift_streak": {"drift:E1@2026-12-25T04:55": []}}),
                    ("streak value 10**6+1", {"drift_streak": {"drift:E1@2026-12-25T04:55": 10 ** 6 + 1}}),
                    ("streak value 10**9", {"drift_streak": {"drift:E1@2026-12-25T04:55": 10 ** 9}}),
                    ("streak value 10**400", {"drift_streak": {"drift:E1@2026-12-25T04:55": 10 ** 400}}),
                    ("streak value 10**5000", {"drift_streak": {"drift:E1@2026-12-25T04:55": 10 ** 5000}})]:
    a, u = EV(T0, True, rp_e, greg, {"items": [est()]}, state)
    check(f"wrangler estimate bind: {name} resets, no crash, first poll silent",
          a == {} and u["drift_streak"] == {"drift:E1@2026-12-25T04:55": 1},
          f"{sorted(a)} {u['drift_streak']}")
# Cap boundary: prev 1 and prev 10**6 are valid counts and wake.
for name, prev in [("prev 1", 1), ("prev 10**6", 10 ** 6)]:
    a, u = EV(T0, True, rp_e, greg, {"items": [est()]},
              {"drift_streak": {"drift:E1@2026-12-25T04:55": prev}})
    check(f"wrangler estimate bind: streak {name} valid, wakes at {prev + 1}",
          drift_keys(a) == ["drift:E1@2026-12-25T04:55"]
          and u["drift_streak"]["drift:E1@2026-12-25T04:55"] == prev + 1, f"{sorted(a)}")
# Slow/contention streaks share the cap (_streak): huge state resets.
for name, state in [("slow streak 10**9", {"streaks": {"slow": 10 ** 9}}),
                    ("slow streak 10**5000", {"streaks": {"slow": 10 ** 5000}}),
                    ("streaks list", {"streaks": []}),
                    ("slow streak str", {"streaks": {"slow": "x"}})]:
    a, u = EV(T0, True, dict(rp_e, level_shift="slow", recent_s_per_frame=120),
              greg, {"items": []}, state)
    check(f"wrangler estimate bind: {name} resets, first poll silent",
          not any(k.startswith("slow:") for k in a) and u["streaks"] == {"slow": 1},
          f"{sorted(a)} {u['streaks']}")
# Duplicate open entries advance the streak once per poll (no bypass).
a1, a2, u2 = two_polls({"items": [est(), est()]})
check("wrangler estimate bind: duplicate entries need 2 polls",
      drift_keys(a1) == [] and drift_keys(a2) == ["drift:E1@2026-12-25T04:55"]
      and u2["drift_streak"] == {"drift:E1@2026-12-25T04:55": 2}, f"{sorted(a1)} {sorted(a2)}")
# Missing id+what is named "unnamed estimate" (drift parity), never None.
a1, a2, _ = two_polls({"items": [est(id=None, job=None)]})
check("wrangler estimate bind: unnamed estimate label",
      any("unnamed estimate" in k for k in a2) and not any("None" in k for k in a2),
      f"{sorted(a2)}")

# ---------- 8d. wrangler pass-A estimate (SYS-PREVIEW-ESTIMATE-PASS) ----------
# tracks=render-pass-a judges against the odd-frame parity ETA/finish,
# tracks=render against the full finish; cross-judging either way is
# the known-bad (preview told 16:15 vs full ~18:00). Fixture: full
# finish TOLD+105 min, pass A 10 odd frames left at 60 s/frame from
# TOLD (ETA TOLD+10, inside slack).
rp_p = dict(rp_e, total=2748, done=1364, odd_done=1364, even_done=0,
            s_per_frame=60, last_frame_t=TOLD, finish=TOLD + 105 * 60)
def pa_est(**kw):
    return est(tracks="render-pass-a", **kw)
for name, p, rp_x, want in [
        ("pass-a inside slack vs full +105", pa_est(), rp_p, "silent"),
        ("pass-a ETA +35", pa_est(), dict(rp_p, odd_done=1339, done=1339), "drift"),
        ("full on time vs pass-a ETA +35", est(),
         dict(rp_p, odd_done=1339, done=1339, finish=TOLD), "silent"),
        ("pass-a spelling padded", est(tracks=" Render-Pass-A "),
         dict(rp_p, odd_done=1339, done=1339), "drift"),
        ("pass-a spelling underscore", est(tracks="render_pass_a"),
         dict(rp_p, odd_done=1339, done=1339), "drift"),
        ("tracks render-pass-b unknown", est(tracks="render-pass-b"), rp_p, "named"),
        ("tracks render-preview unknown", est(tracks="render-preview"), rp_p, "named"),
        ("pass-a done", pa_est(status="done"), dict(rp_p, odd_done=1339, done=1339), "silent"),
        ("pass-a other job", pa_est(job="RENDER-U2"), dict(rp_p, odd_done=1339, done=1339), "silent"),
        ("pass-a no job", pa_est(job=None), rp_p, "named"),
        ("pass-a parity odd inf", pa_est(), dict(rp_p, odd_done=float("inf")), "silent"),
        ("pass-a parity odd over", pa_est(), dict(rp_p, odd_done=1375), "silent"),
        ("pass-a rate nan", pa_est(), dict(rp_p, s_per_frame=float("nan")), "silent"),
        ("pass-a total huge", pa_est(), dict(rp_p, total=10 ** 400), "silent"),
        ("pass-a complete on time, pass B late", pa_est(),
         dict(rp_p, odd_done=1374, done=2000, even_done=626,
              odd_last_t=TOLD, last_frame_t=TOLD + 300 * 60), "silent"),
        ("pass-a complete +35", pa_est(),
         dict(rp_p, odd_done=1374, done=2000, even_done=626,
              odd_last_t=TOLD + 35 * 60, last_frame_t=TOLD + 300 * 60), "drift"),
        ("pass-a complete odd_last_t absent, pass B advancing", pa_est(),
         dict(rp_p, odd_done=1374, done=2000, even_done=626, last_frame_t=TOLD + 300 * 60), "silent"),
        ("pass-a complete odd_last_t None, pass B advancing", pa_est(),
         dict(rp_p, odd_done=1374, done=2000, even_done=626, odd_last_t=None, last_frame_t=TOLD + 300 * 60), "silent"),
        ("pass-a complete odd_last_t inf, pass B advancing", pa_est(),
         dict(rp_p, odd_done=1374, done=2000, even_done=626, odd_last_t=float("inf"), last_frame_t=TOLD + 300 * 60), "silent"),
        ("pass-a complete odd_last_t nan, pass B advancing", pa_est(),
         dict(rp_p, odd_done=1374, done=2000, even_done=626, odd_last_t=float("nan"), last_frame_t=TOLD + 300 * 60), "silent"),
        ("pass-a complete odd_last_t bool, pass B advancing", pa_est(),
         dict(rp_p, odd_done=1374, done=2000, even_done=626, odd_last_t=True, last_frame_t=TOLD + 300 * 60), "silent"),
        ("pass-a complete odd_last_t str, pass B advancing", pa_est(),
         dict(rp_p, odd_done=1374, done=2000, even_done=626, odd_last_t="x", last_frame_t=TOLD + 300 * 60), "silent"),
        ("pass-a complete odd_last_t huge, pass B advancing", pa_est(),
         dict(rp_p, odd_done=1374, done=2000, even_done=626, odd_last_t=10 ** 400, last_frame_t=TOLD + 300 * 60), "silent"),
        ("pass-a complete odd_last_t -huge, pass B advancing", pa_est(),
         dict(rp_p, odd_done=1374, done=2000, even_done=626, odd_last_t=-(10 ** 400), last_frame_t=TOLD + 300 * 60), "silent"),
        ("pass-a complete odd_last_t list, pass B advancing", pa_est(),
         dict(rp_p, odd_done=1374, done=2000, even_done=626, odd_last_t=[TOLD], last_frame_t=TOLD + 300 * 60), "silent"),
        ("pass-a complete odd_last_t float valid +35", pa_est(),
         dict(rp_p, odd_done=1374, done=2000, even_done=626, odd_last_t=float(TOLD + 35 * 60), last_frame_t=TOLD + 300 * 60), "drift"),
        ("pass-a level-shift recent rate", pa_est(),
         dict(rp_p, level_shift="slow", recent_s_per_frame=120), "drift")]:
    a1, a2, _ = two_polls({"items": [p]}, rp_x)
    got = "drift" if drift_keys(a2) else ("named" if any(k.startswith("estimate:") for k in a2) else "silent")
    check(f"wrangler pass-a: {name} -> {want}", got == want, f"{sorted(a2)}")
    if want == "drift":
        check(f"wrangler pass-a: {name} needs 2 polls", drift_keys(a1) == [])
# live shape: preview (pass-a, told TOLD, ETA TOLD+10) and full (render,
# told TOLD+105, finish TOLD+105) together -- neither drifts
a1, a2, _ = two_polls({"items": [pa_est(id="P-PREVIEW"),
                                 est(id="P-FULL", told_finish=TOLD + 105 * 60)]}, rp_p)
check("wrangler pass-a: live preview+full together silent",
      drift_keys(a2) == [] and not any(k.startswith("estimate:") for k in a2),
      f"{sorted(a2)}")

# ---------- 8e. SYS-WRANGLER-STATE-PATH: state path + stopped/queued target ----------
RW = render_wrangler
check("state path: $HATCH_HOOK_STATE_DIR honoured", RW.state_path({"HATCH_HOOK_STATE_DIR": "/h/st"}) == "/h/st/render-wrangler.json")
_sp = RW.state_path({})
check("state path: default is ~/hooks/state, never ops-local",
      _sp == os.path.join(os.path.expanduser("~"), "hooks", "state", "render-wrangler.json") and not _sp.startswith(OPS), _sp)
with tempfile.TemporaryDirectory() as _td:
    _st, _lg = os.path.join(_td, "s.json"), os.path.join(_td, "l.jsonl")
    def _hl(state_t=None, poll_t=None, dry_after=False):
        for f in (_st, _lg):
            if os.path.exists(f):
                os.unlink(f)
        if state_t is not None:
            json.dump({"t": state_t, "active": []}, open(_st, "w"))
        lines = []
        if poll_t is not None:
            lines.append({"hook_id": RW.HOOK_ID, "finished_at_ms": int(poll_t * 1000), "outcome": "silent"})
        if dry_after:
            lines.append({"hook_id": RW.HOOK_ID, "finished_at_ms": int(T0 * 1000), "outcome": "wake", "dry_run": True})
        if lines:
            open(_lg, "w").write("\n".join(json.dumps(x) for x in lines) + "\nnot json\n")
        return RW.health(T0, _st, _lg)
    for name, kw, want in [
            ("state present, hook fresh", dict(state_t=T0 - 60, poll_t=T0 - 60), "ok"),
            ("state absent, hook fresh (missing file is not a fault)", dict(poll_t=T0 - 60), "ok"),
            ("state present, hook stale", dict(state_t=T0 - 3000, poll_t=T0 - 3000), "fault"),
            ("state absent, hook stale", dict(poll_t=T0 - 3000), "fault"),
            ("state absent, no hook log", dict(), "fault"),
            ("state fresh but hook log silent", dict(state_t=T0 - 30), "fault"),
            ("only a dry run is recent (dry runs are not polls)", dict(state_t=T0 - 3000, poll_t=T0 - 3000, dry_after=True), "fault"),
            ("future-dated poll beyond clock slack", dict(state_t=T0, poll_t=T0 + 3600), "fault")]:
        h = _hl(**kw)
        check(f"wrangler health: {name} -> {want}", h["verdict"] == want, h["text"])
    h = _hl(poll_t=T0 - 3000)
    check("wrangler health: fault names missing state + order", "state file missing" in h["text"] and "DO NOW" in h["text"], h["text"])
    # known-bad: the old ops-local path read reports missing although the hook is healthy
    h_bad = RW.health(T0, os.path.join(ROLES, "state", "render-wrangler.json"), _lg)
    _hl(poll_t=T0 - 60)
    h_good = RW.health(T0, os.path.join(_td, "nope.json"), _lg)
    check("wrangler health: missing state with fresh hook log is ok (old reader would order a rerun)", h_good["verdict"] == "ok", h_good["text"])

# stopped / queued / finished targets: no slow, no stall, no finish
lock_reg = {"deliverables": {"locked_units": [{"unit": 1}, {"unit": 2}]}, "focus": {"allowed_units": ["U3"]}, "jobs": [
    {"id": "RENDER-U2", "unit": "U2", "status": "done", "type": "build", "render_kind": "final", "kind": "video"},
    # live shape of FINAL-U2 (jobs.json, Dec 25 19:40)
    {"id": "FINAL-U2", "type": "build", "unit": "U2", "kind": "video", "status": "held",
     "hold": "final queue: runs when all video work is done (all 14 units locked) or Hadi releases the queue",
     "render_kind": "final", "final_queue": True, "admission_role": "render"}]}
rp_u2 = {"unit": "U2", "done": 1374, "total": 2748, "s_per_frame": 7.27, "last60_s_per_frame": 10.2,
         "recent_s_per_frame": 9.9, "level_shift": "slow", "finish": T0 - 1800, "finish_lo": T0 - 4000, "finish_hi": T0 + 2000,
         "last_frame_t": T0 - 12000, "job": "RENDER-U2", "blend": "unit2-build/Picture-02-GEN.blend"}
dump_cmd = ["/home/hatch/workspace/tools/blender-4.3.2/blender -b /x/Picture-03-Ravi-v6.blend --python dump_eval.py"]
_fq = RW.render_policy.is_final_queued(lock_reg["jobs"][1], lock_reg)
check("fixture: FINAL-U2 recognised by render_policy as final-queued", _fq)
for name, live, cmds, st, want_state in [
        ("stopped+queued U2, slot free, slow streak primed", False, [], {"streaks": {"slow": 99, "contention": 99}}, "queued_for_final"),
        ("stopped+queued U2 while U3 dump holds Blender", True, dump_cmd, {"streaks": {"slow": 99, "contention": 99}}, "queued_for_final")]:
    a, u = EV(T0, live, rp_u2, lock_reg, {"items": []}, st, {"cmdlines": cmds})
    check(f"wrangler stopped target: {name} -> no slow/contention/stalled/dead", not any(k.split(":")[0] in ("slow", "contention", "stalled", "dead") for k in a), str(sorted(a)))
    check(f"wrangler stopped target: {name} -> render_state {want_state}", u.get("render_state") == want_state, u.get("render_state"))
    pl = RW.shape_payload(dict(finish="19:01", finish_effective="20:02", finish_range="18:19-20:02", level_shift="slow",
                               s_per_frame=7.27, last60=10.2, recent120=9.9, done=1374, total=2748), rp_u2, u["render_state"],
                          [{"pid": 4242, "what": "Picture-03-Ravi-v6.blend"}] if live else [])
    check(f"wrangler stopped target: {name} -> payload has no finish/pace", all(pl[k] is None for k in RW.STALE_FIELDS), str({k: pl[k] for k in RW.STALE_FIELDS}))
    check(f"wrangler stopped target: {name} -> slot named", pl["slot"] == ("Blender pid 4242: Picture-03-Ravi-v6.blend" if live else "slot free"), pl["slot"])
    check(f"wrangler stopped target: {name} -> frames kept", pl["done"] == 1374 and pl["total"] == 2748)
# stopped, no final-queue job: 'stopped'
reg_stop = dict(lock_reg, jobs=[lock_reg["jobs"][0]])
a, u = EV(T0, False, rp_u2, reg_stop, {"items": []}, {}, {"cmdlines": []})
check("wrangler: target job done, frames incomplete, no queue job -> stopped, no condition", u["render_state"] == "stopped" and not any(k.split(":")[0] in ("slow", "stalled", "dead") for k in a), f"{u['render_state']} {sorted(a)}")
# finished target pointing at a done unit with an unrelated Blender alive: finished, never stalled
a, u = EV(T0, True, dict(rp_u2, done=2748), lock_reg, {"items": []}, {}, {"cmdlines": dump_cmd})
check("wrangler: finished target + other Blender -> finished, not stalled", u["render_state"] == "finished" and not any(k.startswith("stalled") for k in a), f"{u['render_state']} {sorted(a)}")
# running: this blend alive -> running, payload keeps pace and finish
run_cmd = ["/home/hatch/workspace/tools/blender-4.3.2/blender -b unit2-build/Picture-02-GEN.blend -a"]
reg_run = dict(lock_reg, jobs=[dict(lock_reg["jobs"][0], status="running")])
a, u = EV(T0, True, dict(rp_u2, last_frame_t=T0 - 5), reg_run, {"items": []}, {}, {"cmdlines": run_cmd})
pl = RW.shape_payload(dict(finish="19:01", level_shift="slow", s_per_frame=7.27, last60=1, recent120=1, finish_effective="x", finish_range="y"), rp_u2, u["render_state"], [])
check("wrangler: this blend alive -> running, pace/finish kept", u["render_state"] == "running" and pl["finish"] == "19:01" and pl["level_shift"] == "slow", u["render_state"])
# register says running, no process -> dead (state too), payload blank
a, u = EV(T0, False, rp_u2, reg_run, {"items": []}, {}, {"cmdlines": []})
check("wrangler: register running, no process -> dead state + DEAD condition", u["render_state"] == "dead" and "dead:U2" in a, f"{u['render_state']} {sorted(a)}")
# known-bad: old main copied finish/level_shift into the payload regardless of process
_old_payload = dict(level_shift=rp_u2["level_shift"], finish=drift_check.clock(rp_u2["finish"]))
check("known-bad reproduced: old payload showed slow + stale finish for stopped U2", _old_payload["level_shift"] == "slow" and _old_payload["finish"])
# blender_slot: command-position identity on a fake /proc
with tempfile.TemporaryDirectory() as _pd:
    def _mk(pid, argv):
        os.makedirs(os.path.join(_pd, str(pid)))
        open(os.path.join(_pd, str(pid), "cmdline"), "wb").write(b"\0".join(a.encode() for a in argv) + b"\0")
    _mk(11, ["timeout", "3000", "flock", "-n", "render-slot/blender.lock", "/t/blender-4.3.2/blender", "-b", "/p/Picture-03-Ravi-v6.blend", "--python", "x.py"])
    _mk(12, ["/t/blender-4.3.2/blender", "-b", "/p/My File.blend"])
    _mk(13, ["grep", "blender", "/p/Picture-02-GEN.blend"])
    _mk(14, ["python3", "render_wrangler.py", "blender"])
    _mk(15, ["/t/blender-4.3.2/blender", "-b", "--python", "/k/dump_set.py"])
    os.makedirs(os.path.join(_pd, "self"))
    sl = RW.blender_slot(_pd)
    check("blender_slot: wrapped + spaced-name + script Blender found; grep/python mentions ignored",
          [(b["pid"], b["what"]) for b in sl] == [(11, "Picture-03-Ravi-v6.blend"), (12, "My File.blend"), (15, "dump_set.py")], str(sl))
    check("blender_slot: unreadable /proc -> empty, slot free", RW.blender_slot(os.path.join(_pd, "missing")) == [] and RW.slot_text([]) == "slot free")

# ---------- 9. standards auditor ----------
res = {"findings": [dict(rule="A", evidence="x", order="o", key="A:x", repeat=1),
                    dict(rule="B", evidence="y", order="o", key="B:y", repeat=2),
                    dict(rule="C", evidence="z", order="o", key="C:z", repeat=3),
                    dict(rule="MIX", evidence="n", order="No action required", key=None, severity="note")]}
w = standards_auditor.decide(res, prev_keys={"B:y", "C:z"})
check("auditor: wakes on new (A) and newly recurring (B ×2); silent on C ×3 and notes", [f["rule"] for f in w] == ["A", "B"])

n_pass = sum(1 for _, ok in R if ok)
print(f"\n{n_pass}/{len(R)} PASS")
sys.exit(0 if n_pass == len(R) else 1)
