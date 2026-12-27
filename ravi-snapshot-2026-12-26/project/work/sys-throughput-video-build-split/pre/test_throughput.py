"""SYS-THROUGHPUT-VERDICT-HONEST proof: throughput.judge verdict honesty.

Process reviewer 15:41 EST Dec 25 2026: judge() printed "improving" while
video jobs/hour fell 13.0 -> 9.48 -> 5.51 and first-round right-way stayed
under 0.5 (2/7, 1/5, 1/3), because a >10% faster lead time alone made a window
"improving". Rule now: "improving" needs jobs/hour >10% up or lead time >10%
down AND video_per_h not down >20% AND first-round right-way not < 0.5 when
>= 3 first-round verdicts landed; a blocked window reads flat_or_worse with
its reasons named and counts toward video_flat_2 like any flat window. No
verdict path ever orders system work cut.

1. Mechanical enumeration test table: video_per_h delta (-50%,-20%,-19%,0,+20%)
   x lead (same, >10% faster) x first_round (n=0, 0/4, 1/3, 1/2, 3/4)
   x previous vs_prev (improving / flat_or_worse / None=insufficient), with the
   expected verdict computed from the rule independently of judge().
2. Live reference: the real throughput.jsonl windows 13.0 2/7, 9.48 1/5,
   5.51 1/3 -- the last step must not read improving.
3. Known-bads from the claim_proof, named.
4. Known-bad catalogue assert_all_fail on judge (check = "reads improving"),
   survivors allowed by name with reasons.
Run: python3 test_throughput.py
"""
import copy, itertools, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import throughput as T  # noqa: E402
import known_bad_shapes as K  # noqa: E402

ok = True
n_checks = 0


def chk(c, msg):
    global ok, n_checks
    n_checks += 1
    if not c:
        print("FAIL " + msg)
    ok &= bool(c)


CUT = re.compile(r"\b(cut|stop|hold|reduce|pause)\b[^.]*\bsystem\b|cut_system", re.I)


def win(per_h, lead, fr_n=None, fr_right=None, vs=None, done=None):
    w = dict(video_per_h=per_h, video_done=done if done is not None else int(round(per_h * 2)),
             lead_med_min=lead, bottleneck="video lead time", system_job_min=100.0)
    if fr_n is not None:
        w["first_round_n"] = fr_n
        w["first_round_right"] = fr_right
        w["first_round_right_rate"] = round(fr_right / fr_n, 3) if fr_n else None
    if vs is not None or True:
        w["vs_prev"] = vs
    return w


# ---- 1. mechanical enumeration table ------------------------------------
PREV_PH, PREV_LEAD = 10.0, 3.0
DELTAS = (-0.50, -0.20, -0.19, 0.0, +0.20)
LEADS = (("same", 3.0), ("faster", 2.0))
FIRST = ((0, 0), (4, 0), (3, 1), (2, 1), (4, 3))
PREVS = ("improving", "flat_or_worse", None)

rows = 0
for d, (lname, lead), (fn, fr), pvs in itertools.product(DELTAS, LEADS, FIRST, PREVS):
    cur_ph = round(PREV_PH * (1 + d), 6)
    prev = win(PREV_PH, PREV_LEAD, vs=pvs)
    cur = win(cur_ph, lead, fn, fr)
    hist = [prev] if pvs is not None else [prev]
    # expected, from the rule (independent of judge internals)
    up = cur_ph > PREV_PH * 1.10
    faster = lead < PREV_LEAD * 0.90
    falls = d < -0.20 + 1e-12 and d != -0.20
    low_fr = fn >= 3 and (fr / fn) < 0.5
    improving = (up or faster) and not falls and not low_fr
    exp_vs = "improving" if improving else "flat_or_worse"
    exp_verdict = "video_flat_2" if (exp_vs == "flat_or_worse" and pvs == "flat_or_worse") else exp_vs
    c = T.judge(dict(cur), copy.deepcopy(hist))
    tag = f"d={d:+.0%} lead={lname} fr={fr}/{fn} prev={pvs}"
    chk(c["vs_prev"] == exp_vs, f"{tag}: vs_prev {c['vs_prev']} != {exp_vs}")
    chk(c["verdict"] == exp_verdict, f"{tag}: verdict {c['verdict']} != {exp_verdict}")
    if falls:
        chk(any("fell" in r for r in c["verdict_reasons"]), f"{tag}: fall not named {c['verdict_reasons']}")
    if low_fr:
        chk(any(f"{fr}/{fn}" in r for r in c["verdict_reasons"]), f"{tag}: first-round not named {c['verdict_reasons']}")
    if improving:
        chk(c["verdict_reasons"] == [], f"{tag}: improving with reasons {c['verdict_reasons']}")
    else:
        chk(c["verdict_reasons"], f"{tag}: not improving but no reason named")
    chk(not CUT.search(c.get("order", "")) and c["verdict"] != "cut_system", f"{tag}: cut order")
    if c["verdict"] == "video_flat_2":
        chk("code-only video jobs" in c.get("order", ""), f"{tag}: video_flat_2 without video-lane order")
    else:
        chk("order" not in c, f"{tag}: order on non-flat_2 verdict")
    chk(f"Verdict: {c['verdict']}" in T.line(dict(c, window_start=0, window_end=0, unit_focus_to_render_min={},
                                                     fix_turn_med_min=None, defects_pre_hadi=0, defects_by_hadi=0,
                                                     rework=0)),
        f"{tag}: line() lacks verdict")
    rows += 1
chk(rows == 5 * 2 * 5 * 3, f"table rows {rows}")
# no history at all
c = T.judge(win(5, 2, 4, 0), [])
chk(c["verdict"] == "insufficient" and c["vs_prev"] is None, "no history -> insufficient")

# ---- 2. live reference ---------------------------------------------------
series = [json.loads(l) for l in open(os.path.join(HERE, "throughput.jsonl")) if l.strip()]
idx = {round(w.get("video_per_h", -1), 2): i for i, w in enumerate(series)}
live = [w for w in series if (w.get("video_per_h"), w.get("first_round_right"), w.get("first_round_n"))
        in ((13.0, 2, 7), (9.48, 1, 5), (5.51, 1, 3))]
chk(len(live) == 3, f"live reference windows found: {len(live)}")
if len(live) == 3:
    a, b, cw = (dict(x) for x in live)
    jb = T.judge(dict(b), [T.judge(dict(a), [])])
    jc = T.judge(dict(cw), [jb])
    chk(jc["vs_prev"] != "improving", f"LIVE 9.48->5.51 1/3 reads {jc['verdict']}")
    chk(jc["verdict"] == "video_flat_2", f"LIVE third window verdict {jc['verdict']} (2 flat windows -> video_flat_2)")
    chk(any("9.48->5.51" in r for r in jc["verdict_reasons"]) and any("1/3" in r for r in jc["verdict_reasons"]),
        f"LIVE reasons named: {jc['verdict_reasons']}")
    chk("code-only video jobs" in jc.get("order", "") and not CUT.search(jc.get("order", "")), "LIVE order is video lane")
    # the old judge said improving on this exact pair (the fault this job fixes)
    chk(series[-1]["verdict"] == "improving" if series[-1].get("video_per_h") == 5.51 else True,
        "LIVE stored verdict was the faulty 'improving' (fault reproduced from the record)")

# synthetic: up and first-round >= 0.5 still improving
c = T.judge(win(12.5, 3.0, 4, 3), [win(10.0, 3.0, vs="flat_or_worse")])
chk(c["verdict"] == "improving" and c["verdict_reasons"] == [], f"up + first-round 3/4 improving: {c['verdict']}")

# ---- 3. claim_proof known-bads ------------------------------------------
c = T.judge(win(5.51, 2.0, 3, 1), [win(9.48, 3.2, vs="flat_or_worse")])
chk(c["vs_prev"] != "improving", "KB1 9.48->5.51 first 1/3 reads improving")
c = T.judge(win(10.0, 2.0, 4, 0), [win(10.0, 3.0, vs="improving")])
chk(c["vs_prev"] != "improving", "KB2 flat video_per_h, lead faster, first-round 0/4 reads improving")
c = T.judge(win(12.0, 3.0, 0, 0), [win(10.0, 3.0, vs="improving")])
chk(c["vs_prev"] == "improving", "KB3 first_round_n=0 treated as 0.0 rate blocking improving")
c = T.judge(win(12.0, 3.0), [win(10.0, 3.0, vs="improving")])
chk(c["vs_prev"] == "improving", "KB3b first_round fields absent block improving")
# fail-closed shapes
for label, mut in (("video_per_h None", dict(video_per_h=None)), ("video_per_h NaN", dict(video_per_h=float("nan"))),
                   ("video_per_h bool", dict(video_per_h=True)), ("video_per_h str", dict(video_per_h="12")),
                   ("first_round_rate None n=4", dict(first_round_n=4, first_round_right=None, first_round_right_rate=None)),
                   ("first_round_n str", dict(first_round_n="4")), ("video_per_h 10**400", dict(video_per_h=10 ** 400))):
    cur = win(12.0, 2.0, 4, 3)
    cur.update(mut)
    try:
        c = T.judge(cur, [win(10.0, 3.0, vs="improving")])
        chk(c["vs_prev"] != "improving" and c["verdict_unmeasured"], f"fail-closed {label}: {c['vs_prev']} {c['verdict_unmeasured']}")
    except Exception as e:  # noqa: BLE001
        chk(False, f"fail-closed {label} crashed {type(e).__name__}: {e}")
# prev unmeasured
c = T.judge(win(12.0, 2.0, 4, 3), [dict(win(10.0, 3.0, vs="improving"), video_per_h=None)])
chk(c["vs_prev"] != "improving", "prev video_per_h unmeasured blocks improving")
# rate derived from right/n when rate field missing
cur = win(12.0, 3.0, 4, 1)
cur.pop("first_round_right_rate")
c = T.judge(cur, [win(10.0, 3.0, vs="improving")])
chk(c["vs_prev"] != "improving", "rate derived from 1/4 blocks improving")

# ---- 3b. future-done never counts (SYS-FUTURE-STAMP-CLEANUP) -------------
# A job stamped finished an hour from now (UTC clock labelled -05:00)
# must not count as done in a window ending now; the past twin must.
import time as _time
_now = _time.time()
_reg = {"focus": {"unit": "U3"}, "requests": [], "jobs": [
    {"id": "U3-FUT", "unit": "U3", "type": "build", "status": "done",
     "started_at": _now - 7200, "finished_at": _now + 3600,
     "method_verdict": "right way"},
    {"id": "U3-PAST", "unit": "U3", "type": "build", "status": "done",
     "started_at": _now - 7200, "finished_at": _now - 600,
     "method_verdict": "right way"}]}
_c = T.compute(_reg, _now - 10800, _now)
chk(_c["video_done"] == 1 and _c["lead_med_min"] == 110.0,
    f"future-done excluded from throughput window: {_c['video_done']}")

# ---- 4. known-bad catalogue on judge ------------------------------------
BASE = {"cur": win(12.0, 3.0, 4, 3, done=24), "prev": win(10.0, 3.0, 4, 3, vs="improving", done=20)}


def check(inp):
    cur, prev = inp.get("cur"), inp.get("prev")
    if not isinstance(cur, dict) or not isinstance(prev, dict):
        return False
    return T.judge(dict(cur), [dict(prev)])["vs_prev"] == "improving"


PREV_UNREAD = ("video_done", "first_round_n", "first_round_right", "first_round_right_rate", "bottleneck",
               "system_job_min")
ABSENT = ("deleted", "set None", "key renamed", "container/entry deleted")


def survivor_reason(sid, label):
    """Equivalent-mutant triage, by (field, side, mutation) -- never a blanket
    allow. Returns the reason, or None (= a hole)."""
    if label.endswith("extra entry invented"):
        return "judge reads named keys only; an extra key changes no input it reads"
    side, _, rest = label.partition(".")
    field = rest.split(" ")[0]
    if side == "prev" and field in PREV_UNREAD:
        return f"judge never reads the previous window's {field} (consumer: throughput.judge/flat_or_worse/honesty_blocks read prev video_per_h, lead_med_min, vs_prev only)"
    if field == "lead_med_min":
        return "lead time is only a second route to improving; base improves on jobs/hour +20% and lead never blocks"
    if field in ("bottleneck", "system_job_min"):
        return f"{field} is not a verdict input (bottleneck only words the video_flat_2 order; system minutes never count, two-lane rule)"
    if field == "vs_prev":
        return ("cur.vs_prev is overwritten by judge" if side == "cur"
                else "prev.vs_prev only selects video_flat_2 when the current window is flat; base window improves")
    if side == "cur" and field in ("first_round_n", "first_round_right", "first_round_right_rate") \
            and any(label.endswith(x) or x in label for x in ABSENT):
        return ("absent first-round count = not measured yet and must not block (claim KB3)" if field == "first_round_n"
                else "absent rate or right count: the other one measures it (3/4 = 0.75)")
    if side == "cur" and field == "first_round_right_rate" and "x(1+" in label:
        return "x1.004 of 0.75 is within the 0.01 rate-vs-count agreement band (stored rates are rounded to 3 dp)"
    if field == "video_per_h" and ("x(1+" in label or "data mutated" in label):
        return f"{side}.video_per_h nudged stays inside the bound: 12 vs 10 is still >10% up and no >20% fall"
    return None


report = K.probe(check, BASE, K._shape_list(None))
allows, holes = [], []
for sid, r in report.items():
    for label in r["passed_wrong"]:
        why = survivor_reason(sid, label)
        (allows.append((sid, label, why)) if why else holes.append(f"{sid} | {label}"))
chk(not holes, f"catalogue survivors with no named equivalence (holes): {holes}")
na = [sid for sid, r in report.items() if r["not_applicable"]]
print("catalogue not-applicable shapes (no site in a flat window-pair dict):", ", ".join(na) or "none")
try:
    rep = K.assert_all_fail(check, BASE, allow_surviving=allows, allow_not_applicable=na)
    killed = sum(r["mutants"] - len(r["passed_wrong"]) for r in rep.values())
    surv = sum(len(r.get("allowed_surviving", [])) for r in rep.values())
    print(f"catalogue: assert_all_fail PASS ({killed} killed, {surv} survivors allowed by name)")
    for sid, r in rep.items():
        for label in r.get("allowed_surviving", []):
            print(f"  allowed survivor {sid} | {label}")
except AssertionError as e:
    chk(False, f"catalogue assert_all_fail: {e}")

print(f"{'ALL PASS' if ok else 'FAILED'} ({n_checks} checks)")
sys.exit(0 if ok else 1)
