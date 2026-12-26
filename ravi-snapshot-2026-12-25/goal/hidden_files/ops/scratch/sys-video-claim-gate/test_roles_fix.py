"""Proofs for ROLES-FIX (REV-ROLES defects 1-11 + 12th CONTENTION + per-stage WIP).
Each defect: the new code passes a known-good case and the OLD code (git HEAD,
run in a subprocess from a scratch copy) is shown to fail the known-bad case.
Plain Python. Run one at a time beside a render:
  flock ~/workspace/projects/section-zero-blender/render-slot/cpu.lock python3 roles/test_roles_fix.py
"""
import json, os, re, shutil, subprocess, sys, tempfile
ROLES = os.path.dirname(os.path.abspath(__file__))
OPS = os.path.dirname(ROLES)
sys.path.insert(0, OPS); sys.path.insert(0, ROLES)
import renderstat, focus, drift_check, throughput, render_wrangler, jobsdb, constraint_panel  # noqa: E402

R = []
OLD_REV = os.environ.get("ROLES_FIX_OLD_REV", "3e583d3")   # SYS-DASH-SPLIT commit = the reviewed code


def check(name, cond, detail=""):
    R.append((name, bool(cond)))
    print(("PASS " if cond else "FAIL ") + name + (f"  [{detail}]" if detail else ""))


SCR = tempfile.mkdtemp(prefix="rfix-", dir=ROLES)
OLD = os.path.join(SCR, "old"); os.makedirs(os.path.join(OLD, "roles"))
for f in ("renderstat.py", "drift_check.py", "focus.py", "throughput.py", "constraint_panel.py", "jobsdb.py",
          "collect.py", "roles/render_wrangler.py", "roles/production-coordinator.md"):
    src = subprocess.run(["git", "-C", OPS, "show", f"{OLD_REV}:{f}"], capture_output=True, text=True)
    if src.returncode == 0:
        open(os.path.join(OLD, f), "w").write(src.stdout)


def J(x):
    """Embed a Python value in old() code safely (JSON true/null -> Python)."""
    return f"json.loads({json.dumps(json.dumps(x))})"


def old(code):
    """Run `code` against the old modules; returns parsed JSON printed last."""
    pre = (f"import sys,json; sys.path.insert(0,{OLD!r}); sys.path.insert(0,{os.path.join(OLD, 'roles')!r})\n")
    p = subprocess.run([sys.executable, "-c", pre + code], capture_output=True, text=True, cwd=OLD, timeout=60)
    try:
        return json.loads(p.stdout.strip().splitlines()[-1])
    except Exception:
        return {"error": (p.stderr or p.stdout)[-300:]}


T0 = 1_798_180_000.0


def mts(rates):
    t, out = T0, []
    for r in rates:
        t += r
        out.append(t)
    return out


# ---------- defect 1: level shift ----------
steady = mts([8.5] * 420)
shift = mts([8.5] * 300 + [13.0] * 120)
s_ok = renderstat.stats_from_mtimes(steady, 1356)
s_sh = renderstat.stats_from_mtimes(shift, 1356)
check("D1 level shift: steady render -> no shift, effective finish = whole-run", s_ok["level_shift"] is None and s_ok["finish_effective"] == s_ok["finish"])
check("D1 level shift: 8.5 -> 13 s/frame for 120 frames -> slow, finish projected at recent pace",
      s_sh["level_shift"] == "slow" and abs(s_sh["recent_s_per_frame"] - 13.0) < 0.01
      and s_sh["finish_effective"] - s_sh["finish"] > 3000, f"lag {(s_sh['finish_effective'] - s_sh['finish']) / 60:.0f} min")
o = old(f"import renderstat; r=renderstat.stats_from_mtimes({shift!r},1356); print(json.dumps({{'ls': r.get('level_shift'), 'fin': r['finish']}}))")
check("D1 known-bad: old renderstat has no level-shift and its finish lags the recent pace by >50 min",
      o.get("ls") is None and "fin" in o and (s_sh["finish_effective"] - o["fin"]) / 60 > 50, str(o)[:80])
greg = {"focus": {"allowed_units": ["U1"]}, "jobs": []}
rp_sh = dict(s_sh, unit="U1", last_frame_t=shift[-1])
a1, u1 = render_wrangler.evaluate(shift[-1] + 5, True, rp_sh, greg, {}, {})
a2, u2 = render_wrangler.evaluate(shift[-1] + 5, True, rp_sh, greg, {}, dict(u1, active=sorted(a1)))
check("D1 wrangler: slow needs 2 polls (first silent, second active)", "slow:U1" not in a1 and "slow:U1" in a2)
pr = {"items": [{"id": "E1", "kind": "estimate", "tracks": "render", "status": "open",
                 "told_finish": drift_check._dt.datetime.fromtimestamp(s_sh["finish"], drift_check.TZ).strftime("%Y-%m-%dT%H:%M")}]}
c = {"reg": {"jobs": []}, "state": {"estimate_off": {f"E1@{pr['items'][0]['told_finish']}": 1}}, "now": T0, "render": s_sh, "promises": pr}
f = drift_check.r_estimate(c)
check("D1 ESTIMATE: told = whole-run finish, but level shift -> correction ordered from the recent pace",
      len(f) == 1 and "recent-rate" in f[0]["evidence"])

# ---------- defect 12: CONTENTION ----------
cont = mts([8.5] * 360 + [13.0] * 60)
s_c = dict(renderstat.stats_from_mtimes(cont, 1356), unit="U1", last_frame_t=cont[-1])
si = {"cpu_some_avg60": 78.0, "procs": [(27.0, "python3 kit/selftest_compare_gen.py"), (26.0, "python3 kit/test_motion_audit.py")]}
c1, cu1 = render_wrangler.evaluate(cont[-1] + 5, True, s_c, greg, {}, {}, si)
c2, cu2 = render_wrangler.evaluate(cont[-1] + 5, True, s_c, greg, {}, dict(cu1, active=sorted(c1)), si)
check("D12 contention: last 60 frames +53% -> silent on check 1, finding on check 2 naming the processes",
      "contention:U1" not in c1 and "contention:U1" in c2 and "selftest_compare_gen" in c2["contention:U1"] and "78%" in c2["contention:U1"],
      c2.get("contention:U1", "")[:90])
k1, ku1 = render_wrangler.evaluate(steady[-1] + 5, True, dict(s_ok, unit="U1", last_frame_t=steady[-1]), greg, {}, {"streaks": {"contention": 1}}, si)
check("D12 contention: steady rate -> no finding and the streak resets", "contention:U1" not in k1 and "contention" not in ku1.get("streaks", {}))
c3, _ = render_wrangler.evaluate(cont[-1] + 5, True, s_c, greg, {}, {"streaks": {}}, si)
check("D12 contention known-bad guarded: one slow check alone never fires", "contention:U1" not in c3)
o = old(f"import render_wrangler as w; rp={J(s_c)}; st={{}}\n"
        f"a,u=w.evaluate({cont[-1] + 5},True,rp,{J(greg)},{{}},st); a,u=w.evaluate({cont[-1] + 5},True,rp,{J(greg)},{{}},dict(u,active=sorted(a)))\n"
        "print(json.dumps(sorted(a)))")
check("D12 known-bad: the old wrangler reports nothing on the same 53% slowdown", o == [], str(o)[:80])

# ---------- defect 2: done frame mode + one target ----------
from PIL import Image
td = os.path.join(SCR, "frames"); os.makedirs(td)
Image.effect_noise((1280, 720), 64).convert("RGB").save(os.path.join(td, "f_0001.png"))
Image.effect_noise((1280, 720), 64).convert("L").save(os.path.join(td, "f_0002.png"))     # grey: assemble_u1 rejects
names = sorted(os.path.basename(p) for _, p in renderstat.done_frames(td, "f_*.png", (1280, 720), os.path.join(SCR, "c.json")))
check("D2 done frame: mode L rejected like assemble_u1.check_frames; RGB accepted", names == ["f_0001.png"], str(names))
o = old(f"import renderstat; print(json.dumps(renderstat.frame_done({os.path.join(td, 'f_0002.png')!r},(1280,720))))")
check("D2 known-bad: old frame_done accepted the grey frame", o is True, str(o))
asm = open(os.path.expanduser("~/workspace/projects/section-zero-blender/unit1-build/render/assemble_u1.py")).read()
check("D2 same rule as assemble_u1 (RGB/RGBA, >1000 B)", "('RGB', 'RGBA')" in asm and "<= 1000" in asm and renderstat.MODES == ("RGB", "RGBA") and renderstat.MIN_BYTES == 1000)
tj = os.path.join(SCR, "target.json")
json.dump({"unit": "U2", "folder": "unit2-final/render-gen", "total": 2748}, open(tj, "w"))
t2 = renderstat.load_target(tj)
check("D2 one target: render-target.json drives unit/folder/total", t2["unit"] == "U2" and t2["total"] == 2748 and t2["folder"].endswith("unit2-final/render-gen"))
check("D2 one target: constraint_panel and drift_check use renderstat.TARGET",
      constraint_panel.RENDER is renderstat.TARGET and drift_check.RENDER_DIR == renderstat.TARGET["folder"]
      and renderstat.TARGET == renderstat.load_target())
oldcp = open(os.path.join(OLD, "constraint_panel.py")).read()
check("D2 known-bad: old constraint_panel kept its own RENDER dict", "RENDER = dict(" in oldcp)

# ---------- defect 3: timestamps ----------
reg_live = jobsdb.read()
vals = [j.get(k) for j in reg_live["jobs"] for k in ("started_at", "finished_at", "started", "finished") if isinstance(j.get(k), str) and j.get(k)]
shapes = sorted({re.sub(r"\d", "9", v) for v in vals})
none_new = [v for v in vals if drift_check.parse_t(v) is None]
check(f"D3 parse_t: every live register timestamp parses ({len(vals)} values, {len(shapes)} shapes)", not none_new, str(none_new[:3]))
# the 12 shapes the register held before normalisation (REV-ROLES count incl. started/finished)
samples = ["2026-12-25T02:15:01.512345-05:00", "2026-12-25T07:15:01.512345+00:00", "2026-12-25T07:15:01Z",
           "2026-12-25 02:15 EST", "2026-12-25T02:15", "2026-12-25 02:15:01", "2026-12-25T02:15-05:00",
           "2026-12-25T02:15:01-05:00", "2026-12-25T07:15:01+00:00", "2026-12-25T02:15 EST", "2026-12-25T07:15Z",
           "2026-12-25T02:15:01", "2026-12-25 02:15"]
eps = [drift_check.parse_t(x) for x in samples]
check("D3 parse_t: fractional/Z/offset/EST/naive give the same instant (within 2 s)", None not in eps and max(eps) - min(eps) < 2, str([round(e or 0) for e in eps]))
o = old(f"from drift_check import parse_t; print(json.dumps([parse_t(x) for x in {samples!r}]))")
check("D3 known-bad: old parse_t returns None for fractional seconds", isinstance(o, list) and o[0] is None and o[1] is None, str(o)[:80])
norm = [jobsdb.norm_time(x) for x in samples]
check("D3 jobsdb: every shape normalised to ISO seconds + New York offset",
      all(re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d-0[45]:00", n) for n in norm), str(norm[:3]))
tmpj = os.path.join(SCR, "jobs.json")
json.dump({"requests": [], "jobs": [{"id": "X", "status": "running", "started_at": "2026-12-25T07:12:14.123Z"}]}, open(tmpj, "w"))
d = jobsdb.update(lambda d: None, path=tmpj)
check("D3 jobsdb normalises on write", d["jobs"][0]["started_at"] == "2026-12-25T02:12:14-05:00", d["jobs"][0]["started_at"])

# ---------- defect 4: recurrence key ----------
def wipf(n):
    return drift_check.finding("WIP", f"{n} started in-focus jobs (running+code-done+waiting for Blender) > cap 6", "DO NOW: x. Done when y.", subject="cap")
check("D4 key: WIP 16 then 15 -> same key", drift_check.finding_key(wipf(16)) == drift_check.finding_key(wipf(15)))
l1 = {"rule": "LEDGER", "evidence": "1 open asks whose jobs are all finished: rows 140"}
l2 = {"rule": "LEDGER", "evidence": "2 open asks whose jobs are all finished: rows 140, 141"}
check("D4 key: subjectless evidence with changed counts/row numbers -> same key", drift_check.finding_key(l1) == drift_check.finding_key(l2), drift_check.finding_key(l1))
check("D4 key: different job ids stay different subjects",
      drift_check.finding_key({"rule": "OVERRUN", "evidence": "FA-J22 40 min"}) != drift_check.finding_key({"rule": "OVERRUN", "evidence": "FA-J23 40 min"}))
st, sp = {}, os.path.join(SCR, "ds.json")
for n, t in ((16, T0), (15, T0 + 1200)):
    cx = {"state": st, "now": t}
    res = {"findings": [wipf(n)]}
    drift_check.track(res, cx)
    st = drift_check.commit_state(cx, sp)
check("D4 track: persistent WIP overrun with a changing count reaches repeat 2 (recurring)", res["findings"][0]["repeat"] == 2 and res["findings"][0]["severity"] == "recurring")
o = old("import drift_check as d\n"
        "a={'rule':'WIP','evidence':'16 started in-focus jobs (running+code-done+waiting for Blender) > cap 6'}\n"
        "b={'rule':'WIP','evidence':'15 started in-focus jobs (running+code-done+waiting for Blender) > cap 6'}\n"
        "print(json.dumps(d.finding_key(a)==d.finding_key(b)))")
check("D4 known-bad: old key changed with the count", o is False, str(o))

# ---------- defects 5, 6, 7: throughput ----------
treg = {"focus": {"allowed_units": ["U1", "U2"], "starts": {"U1": "2026-12-25T00:06:00-05:00", "U2": "2026-12-25T03:00:00-05:00"}},
        "requests": [{"id": "H1", "from": "hadi", "time": "2026-12-25T03:30-05:00", "text": "what are you doing in the wrong way"},
                     {"id": "H2", "from": "hadi", "time": "2026-12-25T03:40-05:00", "text": "the grid jumps", "defect": True}],
        "jobs": [{"id": "U2-PREP", "unit": "U2", "type": "research", "status": "done", "started_at": "2026-12-25T01:47-05:00", "finished_at": "2026-12-25T02:00-05:00"},
                 {"id": "U2-A", "unit": "U2", "type": "build", "status": "done", "started_at": "2026-12-25T03:05-05:00", "finished_at": "2026-12-25T03:20-05:00"},
                 {"id": "U2-B", "unit": "U2", "type": "build", "status": "code-done", "started_at": "2026-12-25T03:10-05:00", "finished_at": "2026-12-25T03:30-05:00"},
                 {"id": "RENDER-S1", "unit": "U1", "type": "build", "status": "running", "started_at": "2026-12-25T01:43-05:00"},
                 {"id": "RENDER-U2", "unit": "U2", "type": "build", "status": "running", "started_at": "2026-12-25T05:00-05:00"}]}
a, b = drift_check.parse_t("2026-12-25T03:00-05:00"), drift_check.parse_t("2026-12-25T06:00-05:00")
m = throughput.compute(treg, a, b)
check("D5 throughput: code-done is not finished (1 done) and shows as awaiting review (1)", m["video_done"] == 1 and m["awaiting_review"] == 1, f"{m['video_done']} {m['awaiting_review']}")
check("D6 focus->render: U2 measured from focus.starts (03:00 -> 05:00 = 120 min), not from prep at 01:47",
      m["unit_focus_to_render_min"].get("U2") == 120.0, str(m["unit_focus_to_render_min"]))
check("D6 takt: U1 render start -> U2 render start = 197 min", m["takt_min"].get("U1->U2") == 197.0, str(m["takt_min"]))
treg2 = json.loads(json.dumps(treg)); del treg2["focus"]["starts"]["U2"]
check("D6 no recorded focus start -> no U2 number (never guessed from prep)", "U2" not in throughput.compute(treg2, a, b)["unit_focus_to_render_min"])
check("D7 defects: only the tagged request counts; the untagged keyword match is 'unknown'", m["defects_by_hadi"] == 1 and m["defects_untagged"] == 1)
o = old(f"import throughput as t; m=t.compute({J(treg)},{a},{b}); print(json.dumps([m['video_done'],m['unit_focus_to_render_min'].get('U2'),m['defects_by_hadi']]))")
check("D5/D6/D7 known-bad: old compute counted code-done, measured U2 from prep, counted 'wrong'",
      isinstance(o, list) and o[0] == 2 and o[1] == 193.0 and o[2] == 2, str(o))

# ---------- defect 8: coordinator cadence ----------
body = open(os.path.join(ROLES, "production-coordinator.md")).read()
hooks = open(os.path.join(ROLES, "HOOKS.md")).read()
check("D8 coordinator stays 20/40/80 (no 30 min working interval)",
      "interval is 30 minutes" not in body and "every 30 min" not in body and "20 minutes while working" in body
      and "every 30m" not in hooks and "interval every 20m" in hooks)
oldbody = open(os.path.join(OLD, "roles", "production-coordinator.md")).read()
check("D8 known-bad: the reviewed body set 30 min", "interval is 30 minutes" in oldbody)

# ---------- defect 9: slot_idle Blender-only ----------
code_only = {"focus": {"allowed_units": ["U1"]}, "jobs": [{"id": "REV-X", "unit": "U1", "type": "review", "status": "scheduled"},
                                                          {"id": "KIT-Y", "unit": "U1", "type": "build", "status": "running", "worker": "w"}]}
rp_done = {"done": 0, "total": 1356, "unit": "U1"}
a, _ = render_wrangler.evaluate(T0, False, rp_done, code_only, {}, {})
cx = {"reg": code_only, "blender_live": False}
check("D9 code-only work with idle Blender -> no slot_idle, no CONSTRAINT", "slot_idle" not in a and drift_check.r_constraint(cx) == [])
bl = json.loads(json.dumps(code_only)); bl["jobs"].append({"id": "U1-DUMP", "unit": "U1", "type": "build", "status": "waiting_blender_admission", "worker": "w"})
a, _ = render_wrangler.evaluate(T0, False, rp_done, bl, {}, {})
check("D9 a waiting Blender job -> slot_idle and CONSTRAINT fire", "slot_idle" in a and len(drift_check.r_constraint({"reg": bl, "blender_live": False})) == 1)
rr = json.loads(json.dumps(code_only)); rr["jobs"].append({"id": "RENDER-U1B", "unit": "U1", "type": "build", "status": "scheduled"})
check("D9 a ready render job -> slot_idle", "slot_idle" in render_wrangler.evaluate(T0, False, rp_done, rr, {}, {})[0])
o = old(f"import render_wrangler as w; a,u=w.evaluate({T0},False,{J(rp_done)},{J(code_only)},{{}},{{}}); print(json.dumps(sorted(a)))")
check("D9 known-bad: old wrangler ordered a Blender admission for code-only work", o == ["slot_idle"], str(o))

# ---------- defect 10: git add list + ignores ----------
ign = subprocess.run(["git", "-C", OPS, "check-ignore", "render-frames-cache.json", "roles/state/chat-rows.json", "foo-cache.json"],
                     capture_output=True, text=True).stdout.split()
check("D10 .gitignore: caches and hook scratch ignored", len(ign) == 3, str(ign))
step9 = [l for l in body.splitlines() if l.startswith("9.")][0]
check("D10 step 9 adds an explicit file list, never git add -A",
      "git add runs/ snapshots/" in step9 and "git add -A &&" not in step9 and "Never `git add -A`" in step9)
check("D10 known-bad: the reviewed body used git add -A", "git add -A &&" in oldbody)

# ---------- defect 11: MIX never orders system busywork ----------
mreg = {"focus": {"allowed_units": ["U2"]}, "jobs": [
    {"id": f"v{i}", "unit": "U2", "status": "running", "type": "build", "kind": "video", "worker": "w"} for i in range(3)]}
f = drift_check.r_mix({"reg": mreg, "throughput": {}, "process_review": {}})
check("D11 MIX: system short, nothing ready, no traced problem -> note 'No action required'",
      len(f) == 1 and f[0]["severity"] == "note" and f[0]["order"].startswith("No action required"))
f = drift_check.r_mix({"reg": mreg, "throughput": {}, "process_review": {"problems": [{"problem": "checks run serially in Blender", "evidence": "J63 02:20", "job": None}]}})
check("D11 MIX: with a traced problem -> order names that problem", len(f) == 1 and f[0]["severity"] == "drift" and "checks run serially" in f[0]["order"])
o = old(f"import drift_check as d; f=d.r_mix({{'reg':{J(mreg)},'throughput':{{}}}}); print(json.dumps([x['order'][:6] for x in f]))")
check("D11 known-bad: old MIX ordered a system job with nothing traced", o == ["DO NOW"], str(o))
check("D11 HOOKS.md documents the auditor's state location", "drift-state.json" in hooks and "State locations" in hooks)

# ---------- per-stage WIP (needs Hadi's OK; reported only until approved) ----------
sreg = {"focus": {"allowed_units": ["U2"]}, "jobs":
        [{"id": f"r{i}", "unit": "U2", "status": "running", "type": "build", "worker": "w"} for i in range(3)] +
        [{"id": f"c{i}", "unit": "U2", "status": "code-done", "type": "build"} for i in range(4)] +
        [{"id": "q1", "unit": "U2", "status": "waiting_blender_admission", "type": "build", "worker": "w", "started_at": "2026-12-24T23:55:59-05:00"}]}
stg = focus.wip_stages(sreg, drift_check.parse_t("2026-12-25T02:55:59-05:00"))
check("STAGES: in progress 3, awaiting review 4, waiting for Blender 1 (aged 180 min)",
      len(stg["in_progress"]) == 3 and len(stg["awaiting_review"]) == 4 and stg["waiting_blender"] == ["q1"] and stg["oldest_waiting_min"] == 180.0, str(stg)[:120])
_stage_flag_live = focus.STAGE_LIMITS_APPROVED   # live value (True since Hadi's yes, Dec 25 03:51)
focus.STAGE_LIMITS_APPROVED = False   # test the OFF state explicitly, whatever the live default
check("STAGES not approved: the single cap 6 rule is what fires (8 > 6)", not focus.STAGE_LIMITS_APPROVED and
      [x["subject"] for x in drift_check.r_wip({"reg": sreg}) if x["rule"] == "WIP"] == ["cap"])
focus.STAGE_LIMITS_APPROVED = True
fw = [x for x in drift_check.r_wip({"reg": sreg}) if x["rule"] == "WIP"]
check("STAGES if approved: review queue 4 > 3 -> 'reviews first' order; in progress 3 is fine", [x["subject"] for x in fw] == ["awaiting_review"] and "launch reviews" in fw[0]["order"])

# ---------- WIP-STAGES-LIVE (Hadi's yes, Dec 25 2026 03:51) ----------
import constraint_panel
check("LIVE: the shipped flag is True (Hadi's yes 03:51)", _stage_flag_live is True)
rdy = [{"id": "B1", "type": "build", "unit": "U2"}, {"id": "REV-X", "type": "review", "unit": "U2"},
       {"id": "B2", "type": "build", "unit": "U2"}]
focus.STAGE_LIMITS_APPROVED = True
lp, _ = focus.launch_plan(rdy, 0, 3, n_awaiting_review=4)
check("LIVE gate: 4 awaiting review > 3 -> only the review launches, no build", [j["id"] for j in lp] == ["REV-X"], str([j["id"] for j in lp]))
# REV-WIP-STAGES-LIVE: a column AT its limit is full — the gate binds at
# exactly REVIEW_CAP, not one job later (what Hadi was told 03:53).
lp, _ = focus.launch_plan(rdy, 0, 3, n_awaiting_review=3)
check("LIVE gate: 3 awaiting review (column full) -> only the review launches", [j["id"] for j in lp] == ["REV-X"], str([j["id"] for j in lp]))
lp, _ = focus.launch_plan(rdy, 0, 3, n_awaiting_review=2)
check("LIVE gate: 2 awaiting review (room in column) -> builds allowed", [j["id"] for j in lp] == ["B1", "REV-X", "B2"], str([j["id"] for j in lp]))
# The over-cap warning/order stays at > cap: exactly 3 is full, not over.
sreg3 = {"focus": {"allowed_units": ["U2"]}, "jobs":
         [{"id": f"c{i}", "unit": "U2", "status": "code-done", "type": "build"} for i in range(3)]}
check("LIVE warning: exactly 3 awaiting review -> no over-cap order (gate only)",
      [x["subject"] for x in drift_check.r_wip({"reg": sreg3}) if x["rule"] == "WIP"] == [])
# Known-bad = the reviewed 92637c9 code at the exact limit value.
_w2 = os.path.join(SCR, "wip2old"); os.makedirs(_w2)
for _f in ("focus.py", "dashboard.py"):
    _src = subprocess.run(["git", "-C", OPS, "show", f"92637c9:{_f}"], capture_output=True, text=True)
    open(os.path.join(_w2, _f), "w").write(_src.stdout)
def _wip2old(code):
    pre = f"import sys,json; sys.path.insert(0,{OPS!r}); sys.path.insert(0,{_w2!r})\n"
    p = subprocess.run([sys.executable, "-c", pre + code], capture_output=True, text=True, cwd=_w2, timeout=60)
    try:
        return json.loads(p.stdout.strip().splitlines()[-1])
    except Exception:
        return {"error": (p.stderr or p.stdout)[-300:]}
o = _wip2old("import focus as f; f.STAGE_LIMITS_APPROVED=True\n"
             "r=[{'id':'B1','type':'build'},{'id':'REV-X','type':'review'},{'id':'B2','type':'build'}]\n"
             "lp,_=f.launch_plan(r,0,3,n_awaiting_review=3); print(json.dumps([j['id'] for j in lp]))")
check("LIVE known-bad: 92637c9 launches builds at exactly 3 awaiting review", o == ["B1", "REV-X", "B2"], str(o))
# Defect 2: the plan-block path in diagnose() obeys the same gate.
import dashboard as _dash
_plan_b = {"blocks": [
    {"id": "BLD1", "title": "build block", "type": "build", "units": ["U2"], "status": "waiting", "depends_on": []},
    {"id": "REV-BLK", "title": "review block", "type": "review", "units": ["U2"], "status": "waiting", "depends_on": []}]}
_reg3 = dict(sreg3, requests=[])
_saved = (_dash.load_jobs, _dash.slot_queued_job_ids)
_dash.load_jobs = lambda: _reg3
_dash.slot_queued_job_ids = lambda path=None: set()
try:
    _orders = [d["change"] for d in _dash.diagnose(
        _plan_b, [{"name": "w1", "status": "running", "type": "ops"}],
        [{"cpu_window_pct": 90, "cpu_live_pct": 90}], 1798180000.0)]
finally:
    _dash.load_jobs, _dash.slot_queued_job_ids = _saved
check("LIVE plan-block gate: at 3 awaiting review no launch order for the build block, review block ordered",
      not any("launch BLD1" in c or "start ready block BLD1" in c for c in _orders)
      and any("launch REV-BLK" in c for c in _orders), str(_orders))
o = _wip2old("import dashboard as D\n"
             f"reg=json.loads({json.dumps(json.dumps(_reg3))}); plan=json.loads({json.dumps(json.dumps(_plan_b))})\n"
             "D.load_jobs=lambda: reg; D.slot_queued_job_ids=lambda path=None: set()\n"
             "out=D.diagnose(plan,[{'name':'w1','status':'running','type':'ops'}],"
             "[{'cpu_window_pct':90,'cpu_live_pct':90}],1798180000.0)\n"
             "print(json.dumps([d['change'] for d in out]))")
check("LIVE plan-block known-bad: 92637c9 diagnose orders the build block launched at 3 awaiting review",
      isinstance(o, list) and any("launch BLD1" in c for c in o), str(o)[:200])
lp, _ = focus.launch_plan(rdy, 0, 6, n_awaiting_review=0)
check("LIVE cap: in progress 6 -> nothing launches", lp == [])
lp, _ = focus.launch_plan(rdy, 0, 5, n_awaiting_review=0)
check("LIVE cap: in progress 5 -> one launch", len(lp) == 1)
lp, _ = focus.launch_plan(rdy, 0, 3, n_awaiting_review=None)
check("LIVE gate: unknown review count -> no gate", len(lp) == 3)
focus.STAGE_LIMITS_APPROVED = False
lp, _ = focus.launch_plan(rdy, 0, 3, n_awaiting_review=4)
check("OFF: flag off -> review count ignored, builds launch", [j["id"] for j in lp] == ["B1", "REV-X", "B2"])
o = old("import focus as f; f.STAGE_LIMITS_APPROVED=True\n"
        "r=[{'id':'B1','type':'build'},{'id':'REV-X','type':'review'},{'id':'B2','type':'build'}]\n"
        "try:\n lp,_=f.launch_plan(r,0,3,n_awaiting_review=4); print(json.dumps([j['id'] for j in lp]))\n"
        "except TypeError:\n lp,_=f.launch_plan(r,0,3); print(json.dumps([j['id'] for j in lp]))")
check("LIVE known-bad: old launch_plan launches builds with 4 awaiting review", o is not None and "B1" in o, str(o))
focus.STAGE_LIMITS_APPROVED = True
m = {"live": True, "busy_pct": 100, "samples": 1, "render": {"done": 10, "total": 20}, "wip": 8, "wip_cap": 6,
     "stages": constraint_panel.stages(sreg), "ready": 2, "focus": ["U2"], "daily": None, "daily_age_min": 5, "headline": {"locked": 0}, "constraint": "Blender slot"}
try:
    wl = [x for x in constraint_panel.lines(m) if x.startswith("WIP:")]
except Exception as e:
    wl = [f"ERR {e}"]
check("LIVE strip: WIP line shows the three stages vs caps", wl == ["WIP: In progress 3/6 · Review 4/3 · Blender-waiting 1 · Ready 2"], str(wl))
dg = constraint_panel.diag(m)
check("LIVE strip diag: review 4 > 3 -> reviews-first order, no single-cap order", any("launch reviews" in d["change"] for d in dg)
      and not any("open in-focus jobs are" in d["change"] for d in dg), str([d["problem"] for d in dg]))
focus.STAGE_LIMITS_APPROVED = False
m["stages"] = constraint_panel.stages(sreg)
wl = [x for x in constraint_panel.lines(m) if x.startswith("WIP:")]
check("OFF strip: stages None -> single-cap WIP line", m["stages"] is None and wl == ["WIP: 8 started in-focus jobs (cap 6) · Ready 2"], str(wl))
o = old("import constraint_panel as c, focus as f; f.STAGE_LIMITS_APPROVED=True\n"
        "print(json.dumps(hasattr(c,'stages')))")
check("LIVE strip known-bad: old constraint_panel has no stage line", o is False, str(o))
# ---------- WIP-STAGES-LIVE-3: drift MIN3/MIX + critpath gated ----------
# Enumerated by order text (REV-WIP-STAGES-LIVE-2): at exactly 3 awaiting
# review, drift MIN3/MIX order no build (note only); at 2 they order builds;
# a ready review at 3 is ordered, builds beside it are not.
focus.STAGE_LIMITS_APPROVED = True
def _greg(n_rev, extra=()):
    return {"focus": {"allowed_units": ["U2"]}, "jobs":
            [{"id": f"c{i}", "unit": "U2", "status": "code-done", "type": "build"} for i in range(n_rev)] +
            [{"id": f"B-READY{i}", "unit": "U2", "status": "scheduled", "type": "build", "kind": "video"}
             for i in range(3)] + list(extra)}
_f3 = drift_check.r_wip({"reg": _greg(3)})
check("LIVE-3 MIN3: exactly 3 awaiting review, builds ready -> note, no launch order",
      [x["severity"] for x in _f3 if x["rule"] == "MIN3"] == ["note"]
      and not any("launch the ready" in x["order"] for x in _f3), str(_f3)[:200])
_f2 = drift_check.r_wip({"reg": _greg(2)})
check("LIVE-3 MIN3: 2 awaiting review -> build launch order stands",
      any(x["rule"] == "MIN3" and "launch the ready in-focus jobs (B-READY0" in x["order"] for x in _f2), str(_f2)[:200])
_m3 = drift_check.r_mix({"reg": _greg(3), "throughput": {}, "process_review": {}})
check("LIVE-3 MIX: exactly 3 awaiting review -> no video/system build launch order",
      not any("launch the ready" in x["order"] or "register and launch" in x["order"] for x in _m3)
      and any(x["severity"] == "note" and "review column full" in x["evidence"] for x in _m3), str(_m3)[:250])
_m2 = drift_check.r_mix({"reg": _greg(2), "throughput": {}, "process_review": {}})
check("LIVE-3 MIX: 2 awaiting review -> video build launch order stands",
      any("launch the ready video jobs (B-READY0" in x["order"] for x in _m2), str(_m2)[:200])
_mr = drift_check.r_mix({"reg": _greg(3, [{"id": "REV-READY", "unit": "U2", "status": "scheduled",
                                           "type": "review", "kind": "video"}]),
                         "throughput": {}, "process_review": {}})
check("LIVE-3 MIX: ready review at 3 ordered, builds beside it not named",
      any("launch the ready video jobs (REV-READY)" in x["order"] for x in _mr)
      and not any("B-READY" in x["order"] for x in _mr), str(_mr)[:250])
# Known-bad = reviewed 299c9d1 drift_check/focus at exactly 3.
_w3 = os.path.join(SCR, "wip3old"); os.makedirs(_w3)
for _f in ("focus.py", "drift_check.py", "critpath.py"):
    _src = subprocess.run(["git", "-C", OPS, "show", f"299c9d1:{_f}"], capture_output=True, text=True)
    open(os.path.join(_w3, _f), "w").write(_src.stdout)
def _wip3old(code):
    pre = f"import sys,json; sys.path.insert(0,{OPS!r}); sys.path.insert(0,{_w3!r})\n"
    p = subprocess.run([sys.executable, "-c", pre + code], capture_output=True, text=True, cwd=_w3, timeout=60)
    try:
        return json.loads(p.stdout.strip().splitlines()[-1])
    except Exception:
        return {"error": (p.stderr or p.stdout)[-300:]}
o = _wip3old("import drift_check as d, focus as f; f.STAGE_LIMITS_APPROVED=True\n"
             f"reg=json.loads({json.dumps(json.dumps(_greg(3)))})\n"
             "print(json.dumps([x['order'] for x in d.r_wip({'reg':reg})+d.r_mix({'reg':reg,'throughput':{},'process_review':{}})]))")
check("LIVE-3 known-bad: 299c9d1 MIN3/MIX order builds at exactly 3 awaiting review",
      isinstance(o, list) and any("launch the ready in-focus jobs (B-READY" in x for x in o)
      and any("launch the ready video jobs (B-READY" in x for x in o), str(o)[:250])
# critpath start/run orders use the same gate helper on blocks.
import critpath as _cp
check("LIVE-3 critpath gate: build block held at 3, review block may start, build free at 2",
      focus.gated_ready([{"id": "GG9", "type": "build"}], 3) == []
      and focus.gated_ready([{"id": "REV-BLK", "type": "review"}], 3) != []
      and focus.gated_ready([{"id": "GG9", "type": "build"}], 2) != []
      and "_may_start" in open(os.path.join(OPS, "critpath.py")).read())
o = _wip3old("import critpath as c; print(json.dumps('_may_start' in open(c.__file__).read()))")
check("LIVE-3 critpath known-bad: 299c9d1 critpath has no review gate", o is False, str(o))
# ---------- WIP-STAGES-LIVE-4: question-block + clear-blocker gated ----------
# Enumerated by done-when too (REV-WIP-STAGES-LIVE-3): "give it a research
# worker. Done when that worker is running" launched non-review work at
# exactly 3 awaiting review; the clear-blocker done-when ("a worker is
# running or the owner is named") was satisfiable the same way.
focus.STAGE_LIMITS_APPROVED = True
def _diag_orders(reg, plan, workers):
    saved = (_dash.load_jobs, _dash.slot_queued_job_ids)
    _dash.load_jobs = lambda: reg
    _dash.slot_queued_job_ids = lambda path=None: set()
    try:
        return [d["change"] for d in _dash.diagnose(
            plan, workers, [{"cpu_window_pct": 90, "cpu_live_pct": 90}], 1798180000.0)]
    finally:
        _dash.load_jobs, _dash.slot_queued_job_ids = saved
_qplan = {"blocks": [{"id": "Q1", "title": "question block", "type": "build", "units": ["U2"],
                      "status": "waiting", "depends_on": [], "question": "why?"}]}
_wrun = [{"name": "w1", "status": "running", "type": "ops"}]
_q3 = _diag_orders(_reg3, _qplan, _wrun)
check("LIVE-4 question gate: exactly 3 awaiting review -> register/schedule research, no research-worker launch",
      any("register and schedule a research job" in c for c in _q3)
      and not any("give it a research worker" in c for c in _q3), str(_q3)[:250])
_reg2 = {"focus": {"allowed_units": ["U2"]}, "requests": [], "jobs":
         [{"id": f"c{i}", "unit": "U2", "status": "code-done", "type": "build"} for i in range(2)]}
_q2 = _diag_orders(_reg2, _qplan, _wrun)
check("LIVE-4 question gate: 2 awaiting review -> research-worker order stands",
      any("give it a research worker. Done when that worker is running" in c for c in _q2), str(_q2)[:250])
_bplan = {"blocks": [{"id": "BLK1", "title": "blocked block", "type": "build", "units": ["U2"],
                      "status": "waiting", "depends_on": ["ZZZ"]}]}
_b3 = _diag_orders(_reg3, _bplan, [])
check("LIVE-4 blocker gate: exactly 3 awaiting review -> record owner, done-when not a new worker",
      any("record its owner" in c and "review worker is running" in c for c in _b3)
      and not any("clear the blocker" in c for c in _b3), str(_b3)[:250])
_b2 = _diag_orders(_reg2, _bplan, [])
check("LIVE-4 blocker gate: 2 awaiting review -> clear-the-blocker order stands",
      any("clear the blocker or record its owner" in c for c in _b2), str(_b2)[:250])
# Known-bad = reviewed 6b2d94f dashboard/focus at exactly 3.
_w4 = os.path.join(SCR, "wip4old"); os.makedirs(_w4)
for _f in ("focus.py", "dashboard.py"):
    _src = subprocess.run(["git", "-C", OPS, "show", f"6b2d94f:{_f}"], capture_output=True, text=True)
    open(os.path.join(_w4, _f), "w").write(_src.stdout)
def _wip4old(code):
    pre = f"import sys,json; sys.path.insert(0,{OPS!r}); sys.path.insert(0,{_w4!r})\n"
    p = subprocess.run([sys.executable, "-c", pre + code], capture_output=True, text=True, cwd=_w4, timeout=60)
    try:
        return json.loads(p.stdout.strip().splitlines()[-1])
    except Exception:
        return {"error": (p.stderr or p.stdout)[-300:]}
o = _wip4old("import dashboard as D, focus as f; f.STAGE_LIMITS_APPROVED=True\n"
             f"reg=json.loads({json.dumps(json.dumps(_reg3))}); plan=json.loads({json.dumps(json.dumps(_qplan))})\n"
             "D.load_jobs=lambda: reg; D.slot_queued_job_ids=lambda path=None: set()\n"
             "out=D.diagnose(plan,[{'name':'w1','status':'running','type':'ops'}],"
             "[{'cpu_window_pct':90,'cpu_live_pct':90}],1798180000.0)\n"
             "print(json.dumps([d['change'] for d in out]))")
check("LIVE-4 known-bad: 6b2d94f orders a research worker at exactly 3 awaiting review",
      isinstance(o, list) and any("give it a research worker" in c for c in o), str(o)[:250])
# ---------- WIP-STAGES-LIVE-5: critpath rule 6 gated + mechanical order table ----------
# REV-WIP-STAGES-LIVE-4: critpath rule 6 (side work) ordered "Done when a
# path block runs" at exactly 3 awaiting review. Root cause of the redo
# loop: builders enumerated launch paths they knew, reviewers found one
# more. The enumeration is now mechanical: every DO NOW order template in
# the live ops modules (AST-extracted, f-string/concatenation parts as {},
# docstrings excluded) must appear in ORDER_GATE_TABLE below, classified
# gated / review-launch / launch-nothing / slot-admission / register-only /
# no-launch (starts no worker). A new or reworded order template fails
# this test until it is classified — and a launch order may only be
# classified gated when its emission really passes the review gate.
focus.STAGE_LIMITS_APPROVED = True
ORDER_GATE_TABLE = {
    # gated
    'DO NOW: Ravi clear the blocker or record its owner. Done when a worker is running or the owner is named.': 'gated',
    'DO NOW: Ravi define atomic jobs for {} in jobs.json and launch or schedule them. Done when the request shows a running or scheduled job.': 'gated',
    'DO NOW: Ravi give it a research worker. Done when that worker is running.': 'gated',
    'DO NOW: Ravi give the slot to the critical path before any side job. Done when a path block runs.': 'gated',
    'DO NOW: Ravi launch a worker for {}. Done when that worker is running.': 'gated',
    'DO NOW: Ravi launch a {} worker for {} ({}). Done when its worker is running and jobs.json says running.': 'gated',
    'DO NOW: Ravi launch the ready in-focus jobs ({}), constraint-feeding first. Done when 3 in-focus workers run or no ready in-focus job remains.': 'gated',
    'DO NOW: Ravi launch the ready system jobs ({}). Done when {} system jobs run.': 'gated',
    'DO NOW: Ravi launch the ready video jobs ({}), render-feeding first. Done when {} video jobs run or no ready video job remains.': 'gated',
    'DO NOW: Ravi launch {} ({}). Done when its worker is running.': 'gated',
    'DO NOW: Ravi launch {}. Done when their workers are running.': 'gated',
    'DO NOW: Ravi register and launch one system job for "{}" (evidence: {}). Done when 2 system jobs run.': 'gated',
    'DO NOW: Ravi register any unregistered draft jobs in jobs.json and launch decision-free parallel work to restore 3 workers. Done when 3 workers run, or jobs.json records that no decision-free work exists.': 'gated',
    'DO NOW: Ravi run {} ({}) next in the slot; do diagnosis outside the slot. Done when its start file exists.': 'gated',
    'DO NOW: Ravi start ready block {} ({}). Done when its worker is running.': 'gated',
    'DO NOW: Ravi start {} ({}) in the {}. Done when its start file exists.': 'gated',
    'DO NOW: Ravi start {}; its wait on {} is ordering, not input. Done when it runs.': 'gated',
    'DO NOW: Ravi write the cause and the corrective action that stops {} recurring for "{}" into jobs.json (a job with cause and fix fields), then {} Done when the finding is absent on the next run.': 'gated',
    # review-launch
    'DO NOW: Ravi launch a method review worker for them. Done when a method review job is running in jobs.json.': 'review-launch',
    'DO NOW: Ravi launch a review worker for the running builds. Done when that review is running.': 'review-launch',
    'DO NOW: Ravi launch a review worker for {}. Done when that review is running.': 'review-launch',
    'DO NOW: Ravi launch reviews for the code-done jobs ({}) before any new build. Done when awaiting review is at or under {}.': 'review-launch',
    'DO NOW: Ravi send {} back to its reviewer to research until right way or shortcut. Done when its verdict is right way or shortcut.': 'review-launch',
    # launch-nothing
    'DO NOW: Ravi cut system jobs to the one aimed at the measured bottleneck ({}). Done when 1 system job runs.': 'launch-nothing',
    'DO NOW: Ravi cut system jobs to the one aimed at the measured bottleneck ({}); stop or hold the others with reason "THROUGHPUT flat 2 windows". Done when at most 1 system job runs and the next window\'s video_per_h or lead time is >10% better.': 'launch-nothing',
    'DO NOW: Ravi launch nothing new and finish started in-focus jobs, reviews of code-done jobs first. Done when started in-focus jobs are at or under the cap.': 'launch-nothing',
    'DO NOW: Ravi launch nothing new until running in-focus jobs finish. Done when in progress is at or under the cap.': 'launch-nothing',
    'DO NOW: Ravi run one render at a time and queue the rest. Done when one render runs.': 'launch-nothing',
    'DO NOW: Ravi start no new render until memory drops. Done when memory is under 90%.': 'launch-nothing',
    'DO NOW: Ravi stop launching new jobs and finish open ones. Done when open in-focus jobs are {} or fewer.': 'launch-nothing',
    'DO NOW: Ravi stop {} or set it held with its reason. Done when no running job is outside the focus.': 'launch-nothing',
    'DO NOW: Ravi stop the {} redo chain (hold any scheduled or running redo past the third shortcut) and write rescope_decision on a {} chain job through jobsdb, re-scoping the claim enumeration with Ravi\'s decision, before launching any further redo. Done when rescope_decision is recorded on the {} chain and drift shows no REDOCHAIN {}.': 'launch-nothing',
    # slot-admission
    'DO NOW: Ravi admit the next proven Blender session or render on the focus unit ({}). Done when a blender process is running.': 'slot-admission',
    'DO NOW: Ravi admit the next proven Blender session or render on the focus unit. Done when a blender process is running.': 'slot-admission',
    'Render {} DEAD:{} job {} is running in the register, {} of {} frames done, no blender process for {}.{} DO NOW: Ravi delete placeholder/partial PNGs (≤1000 bytes or fail decode) in {}{} — the no-overwrite+placeholder resume would skip them and leave holes in the film — then restart exactly: {}. Done when a blender process for {} is running and new frames appear.': 'slot-admission',
    # register-only
    'DO NOW: Ravi add a review block before publish. Done when the review block exists.': 'register-only',
    "DO NOW: Ravi complete {}'s claim_proof in jobs.json (scope class/single, finite boundary with out of scope, reference, known_bad, live_shape, and enumeration test for a class claim) before launching it. Done when gated_ready includes {} and jobsdb check passes.": 'register-only',
    'DO NOW: Ravi add the job for {} to jobs.json with its skills list. Done when the Skills panel counts it with skills.': 'register-only',
    'DO NOW: Ravi define atomic jobs for {} in jobs.json and schedule them; reviews launch before any new build while the review column is full. Done when the request shows a scheduled job.': 'register-only',
    'DO NOW: Ravi recheck those ledger rows: mark done with delivery evidence, or register the missing job. Done when no open row has only finished jobs.': 'register-only',
    'DO NOW: Ravi record its owner; reviews launch before any new build while the review column is full. Done when the owner is named or a review worker is running.': 'register-only',
    'DO NOW: Ravi register a job (or a held job with its unit turn) for each row and write its id in the ledger. Done when every open row names a live or held job.': 'register-only',
    'DO NOW: Ravi register a redo job (redo_of, method_source) for each. Done when every in-focus shortcut job has a redo job in jobs.json.': 'register-only',
    'DO NOW: Ravi register and schedule a job for {}; reviews launch before any new build while the review column is full. Done when that job is scheduled.': 'register-only',
    'DO NOW: Ravi register and schedule a research job for it; reviews launch before any new build while the review column is full. Done when that research job is scheduled.': 'register-only',
    'DO NOW: Ravi register any unregistered draft jobs in jobs.json and schedule them; reviews launch before any new build while the review column is full. Done when the draft jobs are scheduled.': 'register-only',
    'DO NOW: Ravi split {} into named blocks, each with its own estimate and done-when. Done when the dashboard shows each step.': 'register-only',
    'DO NOW: Ravi write hidden_files/ops/jobs.json mapping every request to jobs. Done when the Requests panel lists every request.': 'register-only',
    # no-launch
    'DO NOW: Ravi add the {} job ids to {} depends_on. Done when depends_on names them.': 'no-launch',
    'DO NOW: Ravi check its log now. Done when its state is reported.': 'no-launch',
    'DO NOW: Ravi copy the estimate from the brief into plan.json. Done when every running block has est_minutes set.': 'no-launch',
    "DO NOW: Ravi copy {}'s estimate from its brief into jobs.json. Done when every running job has est_min set.": 'no-launch',
    "DO NOW: Ravi copy {}'s verdict onto {} through jobsdb. Done when {} shows method_verdict.": 'no-launch',
    'DO NOW: Ravi create {}/SKILL.md before those jobs run. Done when the file exists.': 'no-launch',
    'DO NOW: Ravi deliver "{}" or tell Hadi the new time with a voice note. Done when promises.json marks it done with chat evidence.': 'no-launch',
    'DO NOW: Ravi fix constraint_panel.py and rerun the dashboard. Done when the Constraint strip draws.': 'no-launch',
    'DO NOW: Ravi fix critpath.py and rerun the dashboard. Done when the Status box shows the decomposition orders.': 'no-launch',
    'DO NOW: Ravi fix dashboard.py and rerun. Done when the dashboard draws without fault.': 'no-launch',
    'DO NOW: Ravi fix dashboard.py layout. Done when latest.png is at most 1080x2400.': 'no-launch',
    'DO NOW: Ravi fix drift_check.py, rerun test_drift.py and the dashboard. Done when the Drift strip draws.': 'no-launch',
    'DO NOW: Ravi fix method_panel.py and rerun the dashboard. Done when the Method line draws.': 'no-launch',
    'DO NOW: Ravi fix skills_panel.py and rerun the dashboard. Done when the Skills panel draws.': 'no-launch',
    'DO NOW: Ravi fix {} in drift_check.py and rerun test_drift.py. Done when tests pass.': 'no-launch',
    'DO NOW: Ravi fix the stale focus and slot order in one register edit through jobsdb: advance focus.unit off any locked unit and rewrite blender_slot_order so no entry names a job that is not running as running. Done when drift shows no STALEFOCUS.': 'no-launch',
    'DO NOW: Ravi get a checkpoint from {}: done, remains, and why. Done when the checkpoint is written in jobs.json.': 'no-launch',
    'DO NOW: Ravi give {} its skills in jobs.json and send them to the worker, or create the missing skill first. Done when the Skills panel counts it with skills.': 'no-launch',
    'DO NOW: Ravi give {} {} through jobsdb. Done when jobsdb check passes and the job lists them.': 'no-launch',
    'DO NOW: Ravi measure why {} overran and fix that cause. Done when cause and fix are written in jobs.json.': 'no-launch',
    'DO NOW: Ravi measure why {} overran and fix that cause. Done when cause and fix are written in plan.json.': 'no-launch',
    'DO NOW: Ravi measure why {} overran and write overrun_cause + overrun_fix. Done when both fields are in jobs.json.': 'no-launch',
    'DO NOW: Ravi merge their changes into one render pass. Done when one render covers both.': 'no-launch',
    'DO NOW: Ravi resend that reply to Hadi with its voice note. Done when the chat shows the voice note under it.': 'no-launch',
    "DO NOW: Ravi review {} against the newest standards and add a dated 'Last reviewed' line. Done when its age is under 24 h.": 'no-launch',
    'DO NOW: Ravi reword {}:{} to match the current rule ({}). Done when drift_check shows no CONTRA {} there.': 'no-launch',
    'DO NOW: Ravi send Hadi a preview of the latest changed stretch and log it in dailies.json. Done when the newest dailies entry is under 60 min old.': 'no-launch',
    'DO NOW: Ravi send Hadi a preview of the latest changed stretch and log it in dailies.json. Done when the newest dailies entry is under {} min old.': 'no-launch',
    'DO NOW: Ravi send {} to Hadi with the joined film from Unit 1 once its review passes. Done when it is in the chat.': 'no-launch',
    "DO NOW: Ravi set each job's status in jobs.json from its worker's real state. Done when running jobs match running workers.": 'no-launch',
    'DO NOW: Ravi set {} to one status from the fixed list through jobsdb. Done when jobsdb check passes.': 'no-launch',
    'DO NOW: Ravi slim a panel in dashboard.py. Done when latest.png is 1080 px wide.': 'no-launch',
    'DO NOW: Ravi stop before {} attempt {} and write the cause of the last failure in its block note. Done when the cause is recorded.': 'no-launch',
    'DO NOW: Ravi tell Hadi the corrected time (~{}, estimate) with a voice note and update told_finish in promises.json. Done when the chat shows the correction.': 'no-launch',
    'DO NOW: Ravi update {} with {}{}. Done when the Skills panel shows it current.': 'no-launch',
    "DO NOW: Ravi write {}'s held_reason. Done when it has one.": 'no-launch',
    "DO NOW: Ravi write {}'s unit field through jobsdb. Done when focus.py ranks it in focus or it is stopped.": 'no-launch',
    'Render {} contention: last 60 frames {} s/frame vs whole-run {} (+{}%), {} checks in a row; CPU pressure {}; competing: {}. DO NOW: Ravi stop or serialise those processes under render-slot/cpu.lock. Done when the 60-frame rate is within 25% of the mean.': 'no-launch',
}

def _order_templates(ops):
    import ast as _ast, glob as _glob
    mods = [p for p in _glob.glob(os.path.join(ops, "*.py")) + _glob.glob(os.path.join(ops, "roles", "*.py"))
            if not os.path.basename(p).startswith(("test_", "backup"))]
    found = {}
    for path in sorted(mods):
        tree = _ast.parse(open(path).read())
        doc = set()
        for n in _ast.walk(tree):
            if isinstance(n, (_ast.Module, _ast.ClassDef, _ast.FunctionDef, _ast.AsyncFunctionDef)):
                if n.body and isinstance(n.body[0], _ast.Expr) and isinstance(n.body[0].value, _ast.Constant):
                    doc.add(id(n.body[0].value))
        def flat(n):
            if isinstance(n, _ast.Constant) and isinstance(n.value, str):
                return n.value
            if isinstance(n, _ast.JoinedStr):
                return "".join(v.value if isinstance(v, _ast.Constant) else "{}" for v in n.values)
            if isinstance(n, _ast.BinOp) and isinstance(n.op, _ast.Add):
                return flat(n.left) + flat(n.right)
            return "{}"
        def visit(n):
            if isinstance(n, (_ast.BinOp, _ast.JoinedStr)) and not (
                    isinstance(n, _ast.BinOp) and not isinstance(n.op, _ast.Add)):
                s = flat(n)
                if "DO NOW" in s:
                    found.setdefault(re.sub(r"\s+", " ", s).strip(), []).append(os.path.relpath(path, ops))
                    return
            elif isinstance(n, _ast.Constant) and isinstance(n.value, str) \
                    and "DO NOW" in n.value and id(n) not in doc:
                found.setdefault(re.sub(r"\s+", " ", n.value).strip(), []).append(os.path.relpath(path, ops))
                return
            for c in _ast.iter_child_nodes(n):
                visit(c)
        visit(tree)
    return found

_extracted = _order_templates(OPS)
check("LIVE-5 order table: every DO NOW template in live ops modules is classified, none stale",
      set(_extracted) == set(ORDER_GATE_TABLE)
      and set(ORDER_GATE_TABLE.values()) <= {"gated", "review-launch", "launch-nothing",
                                             "slot-admission", "register-only", "no-launch"},
      f"unclassified={sorted(set(_extracted) - set(ORDER_GATE_TABLE))[:3]} "
      f"stale={sorted(set(ORDER_GATE_TABLE) - set(_extracted))[:3]} n={len(_extracted)}")
_newmod = os.path.join(SCR, "newmod"); os.makedirs(os.path.join(_newmod, "roles"))
open(os.path.join(_newmod, "newmod.py"), "w").write(
    'X = "DO NOW: Ravi launch a brand new thing. Done when it runs."\n')
check("LIVE-5 order table: a new unclassified DO NOW template is caught",
      set(_order_templates(_newmod)) - set(ORDER_GATE_TABLE) ==
      {"DO NOW: Ravi launch a brand new thing. Done when it runs."})
# critpath rule 6 behaviour at the boundary, on crafted evidence files.
import time as _time
def _cp_dir(n_rev, bid="B1", btype="build"):
    d = os.path.join(SCR, f"cp{n_rev}{bid}"); os.makedirs(d, exist_ok=True)
    ev = os.path.join(d, "ready.ev"); open(ev, "w").write("x")
    now = int(_time.time()); os.utime(ev, (now - 3600, now - 3600))
    json.dump({"delivery": "U2", "plan_blocks": [], "deliveries": [], "units": {},
               "blocks": [{"id": bid, "title": "path block", "type": btype, "unit": "U2",
                           "slot": "none", "ready_ev": ev}]},
              open(os.path.join(d, "critical-path.json"), "w"))
    json.dump({"focus": {"allowed_units": ["U2"]}, "jobs":
               [{"id": f"c{i}", "unit": "U2", "status": "code-done", "type": "build"}
                for i in range(n_rev)]}, open(os.path.join(d, "jobs.json"), "w"))
    json.dump({"workers": [{"name": "side", "status": "running", "blocks": ["SIDE"],
                            "started_at": now - 600}]}, open(os.path.join(d, "workers.json"), "w"))
    return d
def _cp_metrics(d):
    saved = _cp.OPS; _cp.OPS = d
    try:
        return _cp.metrics(now=int(_time.time()))
    finally:
        _cp.OPS = saved
_m3 = _cp_metrics(_cp_dir(3))
check("LIVE-5 critpath rule 6: exactly 3 awaiting review, build path block -> note, no side-work order",
      not any("give the slot to the critical path" in o for o in _m3["orders"])
      and any(l.startswith("6 Review column full") for l in _m3["lines"]), str(_m3["orders"])[:250])
_m2 = _cp_metrics(_cp_dir(2))
check("LIVE-5 critpath rule 6: 2 awaiting review -> side-work order stands",
      any("give the slot to the critical path" in o for o in _m2["orders"]), str(_m2["orders"])[:250])
_mr = _cp_metrics(_cp_dir(3, "REV-B1", "review"))
check("LIVE-5 critpath rule 6: exactly 3 awaiting review, review path block -> order stands",
      any("give the slot to the critical path" in o for o in _mr["orders"]), str(_mr["orders"])[:250])
# Known-bad = reviewed 1ea34ba critpath/focus at exactly 3.
_w5 = os.path.join(SCR, "wip5old"); os.makedirs(_w5)
for _f in ("focus.py", "critpath.py"):
    _src = subprocess.run(["git", "-C", OPS, "show", f"1ea34ba:{_f}"], capture_output=True, text=True)
    open(os.path.join(_w5, _f), "w").write(_src.stdout)
def _wip5old(code):
    pre = f"import sys,json; sys.path.insert(0,{_w5!r})\n"
    p = subprocess.run([sys.executable, "-c", pre + code], capture_output=True, text=True, cwd=_w5, timeout=60)
    try:
        return json.loads(p.stdout.strip().splitlines()[-1])
    except Exception:
        return {"error": (p.stderr or p.stdout)[-300:]}
o = _wip5old("import critpath as c, time; c._focus.STAGE_LIMITS_APPROVED=True\n"
             f"c.OPS={_cp_dir(3)!r}\n"
             "m=c.metrics(now=int(time.time())); print(json.dumps(m['orders']))")
check("LIVE-5 known-bad: 1ea34ba rule 6 orders a path block to run at exactly 3 awaiting review",
      isinstance(o, list) and any("give the slot to the critical path" in x for x in o), str(o)[:250])

# ---------- WIP-STAGES-LIVE-6: launch-nothing/no-launch at zero running ----------
# REV-WIP-STAGES-LIVE-5: throughput's cut_system order was classed
# launch-nothing but judge() emits it from past windows with no running
# count, so at exactly 3 awaiting review with 0 system jobs running its
# done-when ("1 system job runs") was satisfiable only by launching into
# the full review column. Whole class, not the one case: every template
# classed launch-nothing/no-launch whose done-when names an exact running
# state must be listed below with why zero running already satisfies it
# (at-most wording, universal/equality/no-running form) or which emission
# guard keeps it from firing at/below the done count. A new exact-state
# done-when in either class fails here until probed the same way.
focus.STAGE_LIMITS_APPROVED = True
_EXACT_STATE = {
    # at-most wording: 0 running satisfies it (throughput judge, unguarded)
    'DO NOW: Ravi cut system jobs to the one aimed at the measured bottleneck ({}); stop or hold the others with reason "THROUGHPUT flat 2 windows". Done when at most 1 system job runs and the next window\'s video_per_h or lead time is >10% better.': 'at-most',
    # guarded: drift r_mix emits only with >1 system jobs running (probed)
    'DO NOW: Ravi cut system jobs to the one aimed at the measured bottleneck ({}). Done when 1 system job runs.': 'guarded>1',
    # guarded: diagnose emits only with >=2 renders / 2 running same-unit
    # build blocks (probed); stopping/merging satisfies, never launching
    'DO NOW: Ravi run one render at a time and queue the rest. Done when one render runs.': 'guarded>=2',
    'DO NOW: Ravi merge their changes into one render pass. Done when one render covers both.': 'guarded>=2',
    # universal/equality/no-running forms: 0 running satisfies them as written
    'DO NOW: Ravi copy the estimate from the brief into plan.json. Done when every running block has est_minutes set.': 'zero-ok',
    "DO NOW: Ravi copy {}'s estimate from its brief into jobs.json. Done when every running job has est_min set.": 'zero-ok',
    "DO NOW: Ravi set each job's status in jobs.json from its worker's real state. Done when running jobs match running workers.": 'zero-ok',
    'DO NOW: Ravi stop {} or set it held with its reason. Done when no running job is outside the focus.': 'zero-ok',
}
_exact_re = re.compile(r"\b(?:one|\d+)\b[^.]*\b(?:runs|running|covers)\b"
                       r"|\bevery running\b|\brunning jobs match running workers\b"
                       r"|\bno running job\b|\bworker is running\b|\bworkers run\b|\bjobs run\b")
_flagged = {t for t, c in ORDER_GATE_TABLE.items()
            if c in ("launch-nothing", "no-launch")
            and _exact_re.search(t.split("Done when", 1)[-1])}
check("LIVE-6 whole class: every launch-nothing/no-launch exact-running-state done-when is probed-listed, none stale",
      _flagged == set(_EXACT_STATE)
      and sum(1 for c in ORDER_GATE_TABLE.values() if c in ("launch-nothing", "no-launch")) == 47,  # +1 REDOCHAIN stop order (SYS-REDO-CHAIN-CAP), +1 STALEFOCUS register order (SYS-FOCUS-ADVANCE), done-whens name no running state
      f"unlisted={sorted(_flagged - set(_EXACT_STATE))} stale={sorted(set(_EXACT_STATE) - _flagged)}")
# throughput judge at exactly 3 awaiting review: order fires from past
# windows regardless of current running count, so wording must be at-most.
def _judge_cur():
    return {"video_per_h": 1.0, "video_done": 2, "lead_med_min": None,
            "system_job_min": 30.0, "bottleneck": "slot", "awaiting_review": 3}
_hist = [{"video_per_h": 1.0, "video_done": 2, "lead_med_min": None,
          "system_job_min": 30.0, "vs_prev": "flat_or_worse"}]
_j = throughput.judge(_judge_cur(), [dict(_hist[0])])
check("LIVE-6 throughput cut: at 3 awaiting review done-when is at-most (0 system running satisfies it)",
      _j.get("verdict") == "cut_system" and "Done when at most 1 system job runs" in _j.get("order", "")
      and "Done when 1 system job runs" not in _j.get("order", ""), str(_j.get("order"))[:200])
_pr = open(os.path.join(OPS, "roles", "process-reviewer.md")).read()
check("LIVE-6 process-reviewer copy: same at-most wording, no exact-count copy left",
      "Done when at most 1 system job runs" in _pr and "Done when 1 system job runs" not in _pr)
# Known-bad = reviewed 15b3715 throughput judge at the same boundary.
_w6 = os.path.join(SCR, "wip6old"); os.makedirs(_w6)
for _f in ("focus.py", "drift_check.py", "throughput.py"):
    _src = subprocess.run(["git", "-C", OPS, "show", f"15b3715:{_f}"], capture_output=True, text=True)
    open(os.path.join(_w6, _f), "w").write(_src.stdout)
def _wip6old(code):
    pre = f"import sys,json; sys.path.insert(0,{OPS!r}); sys.path.insert(0,{_w6!r})\n"
    p = subprocess.run([sys.executable, "-c", pre + code], capture_output=True, text=True, cwd=_w6, timeout=60)
    try:
        return json.loads(p.stdout.strip().splitlines()[-1])
    except Exception:
        return {"error": (p.stderr or p.stdout)[-300:]}
o = _wip6old("import throughput as t\n"
             f"cur=json.loads({json.dumps(json.dumps(_judge_cur()))}); hist=json.loads({json.dumps(json.dumps(_hist))})\n"
             "print(json.dumps(t.judge(cur,hist).get('order','')))")
check("LIVE-6 known-bad: 15b3715 throughput order demands exactly 1 system job running",
      isinstance(o, str) and "Done when 1 system job runs" in o, str(o)[:200])
# drift cut twin: guarded to >1 system running, at exactly 3 awaiting review.
def _cut_orders(n_sys):
    reg = _greg(3, [{"id": f"SYS{i}", "unit": "U2", "status": "running", "type": "ops", "kind": "system"}
                    for i in range(n_sys)])
    return [x["order"] for x in drift_check.r_mix(
        {"reg": reg, "throughput": {"verdict": "cut_system", "bottleneck": "slot"},
         "process_review": {}})]
check("LIVE-6 drift cut guard: 0/1 system running at 3 awaiting review -> no cut order; 2 -> order",
      not any("cut system jobs" in x for x in _cut_orders(0))
      and not any("cut system jobs" in x for x in _cut_orders(1))
      and any("cut system jobs" in x for x in _cut_orders(2)),
      str(_cut_orders(0))[:200])
# dashboard render orders: guarded to >=2 renders / 2 running same-unit
# build blocks, at exactly 3 awaiting review and zero workers.
def _diag_hist(reg, plan, hist):
    saved = (_dash.load_jobs, _dash.slot_queued_job_ids)
    _dash.load_jobs = lambda: reg
    _dash.slot_queued_job_ids = lambda path=None: set()
    try:
        return [d["change"] for d in _dash.diagnose(plan, [], hist, 1798180000.0)]
    finally:
        _dash.load_jobs, _dash.slot_queued_job_ids = saved
_empty = {"blocks": []}
_h = lambda n: [{"cpu_window_pct": 90, "cpu_live_pct": 90, "blender_renders": n}]
check("LIVE-6 one-render guard: 0/1 renders at 3 awaiting review -> no order; 2 -> order",
      not any("run one render at a time" in c for c in _diag_hist(_reg3, _empty, _h(0)))
      and not any("run one render at a time" in c for c in _diag_hist(_reg3, _empty, _h(1)))
      and any("run one render at a time" in c for c in _diag_hist(_reg3, _empty, _h(2))))
_rb = lambda n: {"blocks": [{"id": f"RB{i}", "title": "render", "type": "build", "units": ["U2"],
                              "status": "running", "depends_on": []} for i in range(n)]}
check("LIVE-6 merge guard: 0/1 running same-unit build blocks at 3 awaiting review -> no order; 2 -> order",
      not any("merge their changes" in c for c in _diag_hist(_reg3, _rb(0), _h(0)))
      and not any("merge their changes" in c for c in _diag_hist(_reg3, _rb(1), _h(1)))
      and any("merge their changes" in c for c in _diag_hist(_reg3, _rb(2), _h(2))))

focus.STAGE_LIMITS_APPROVED = _stage_flag_live

shutil.rmtree(SCR, ignore_errors=True)
n = sum(1 for _, ok in R if ok)
print(f"\n{n}/{len(R)} PASS")
sys.exit(0 if n == len(R) else 1)
