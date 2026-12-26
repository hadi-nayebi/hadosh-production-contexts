"""REV-SYS-THROUGHPUT-VERDICT-HONEST independent probe (reviewer, Dec 25, 2026)."""
import copy, json, math, os, sys
OPS = os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
import throughput as T

def W(vph, done=None, lead=10.0, n=None, right=None, rate="auto", vs=None):
    w = {"video_per_h": vph, "video_done": done if done is not None else (int(vph * 2) if isinstance(vph, (int, float)) and not isinstance(vph, bool) and math.isfinite(vph) else 5), "lead_med_min": lead}
    if n is not None: w["first_round_n"] = n
    if right is not None: w["first_round_right"] = right
    if rate == "auto" and n and right is not None: w["first_round_right_rate"] = round(right / n, 3)
    elif rate != "auto": w["first_round_right_rate"] = rate
    if vs: w["vs_prev"] = vs
    return w

holes, rows = [], []
def case(name, cur, hist, want_verdict=None, not_improving=None, want_reason=None):
    r = T.judge(copy.deepcopy(cur), copy.deepcopy(hist))
    v = r["verdict"]; ok = True
    if want_verdict and v != want_verdict: ok = False
    if not_improving is True and v == "improving": ok = False
    if want_reason and not any(want_reason in s for s in r.get("verdict_reasons", [])): ok = False
    if "cut" in json.dumps(r).lower() and "system" in json.dumps(r).lower() and "cut" in (r.get("order") or "").lower(): ok = False
    rows.append((name, v, r.get("verdict_reasons"), r.get("verdict_unmeasured"), ok))
    if not ok: holes.append(name)

P = W(10.0, lead=10.0, vs="flat_or_worse")
# first-round boundaries
case("n=4 2/4 exactly 50% + lead faster -> improving", W(10, lead=8, n=4, right=2), [P], want_verdict="improving")
case("n=3 1/3 + lead faster -> blocked", W(10, lead=8, n=3, right=1), [P], not_improving=True, want_reason="first-round")
case("n=2 0/2 (<3) + lead faster -> improving (not judged)", W(10, lead=8, n=2, right=0), [P], want_verdict="improving")
case("n=3 rate only 0.333 no right -> blocked", W(10, lead=8, n=3, rate=0.333), [P], not_improving=True)
case("n=3 right only 1 no rate -> blocked", {**W(10, lead=8), "first_round_n": 3, "first_round_right": 1}, [P], not_improving=True)
case("n='3' text -> not measured blocks", {**W(10, lead=8), "first_round_n": "3", "first_round_right": 1}, [P], not_improving=True)
case("n=True -> blocks", {**W(10, lead=8), "first_round_n": True, "first_round_right": 0}, [P], not_improving=True)
case("n=3.5 fractional -> blocks", {**W(10, lead=8), "first_round_n": 3.5, "first_round_right": 1}, [P], not_improving=True)
case("rate 1.5 out of range -> blocks", W(10, lead=8, n=4, right=4, rate=1.5), [P], not_improving=True)
case("rate disagrees 0.9 vs 1/4 -> blocks", W(10, lead=8, n=4, right=1, rate=0.9), [P], not_improving=True)
case("rate NaN -> blocks", W(10, lead=8, n=4, right=3, rate=float("nan")), [P], not_improving=True)
case("right > n -> blocks", W(10, lead=8, n=4, right=9, rate=None), [P], not_improving=True)
# video/h fall boundaries with lead faster
case("fall -25% lead faster -> blocked", W(7.5, lead=8), [P], not_improving=True, want_reason="fell")
case("fall exactly -20% lead faster -> improving (rule says >20%)", W(8.0, lead=8), [P], want_verdict="improving")
case("fall -21% lead faster -> blocked", W(7.9, lead=8), [P], not_improving=True)
case("prev 0 cur 5 -> improving", W(5, lead=8), [W(0.0, done=0, lead=10, vs="flat_or_worse")], want_verdict="improving")
case("prev vph None -> blocks", W(12, lead=8), [{"lead_med_min": 10, "vs_prev": "flat_or_worse"}], not_improving=True)
case("cur vph inf -> blocks", W(float("inf"), done=5, lead=8), [P], not_improving=True)
case("cur vph huge int -> no crash", W(10**400, done=5, lead=8), [P])
case("cur vph bool True -> blocks", W(True, done=5, lead=8), [P], not_improving=True)
case("no history -> insufficient", W(12, lead=8), [], want_verdict="insufficient")
# jobs/h up while lead worse
case("jobs/h +20% lead worse -> improving (rule)", W(12, lead=15), [P], want_verdict="improving")
# blocked twice -> video_flat_2, no cut-system
case("blocked after flat -> video_flat_2", W(7, lead=8), [P], want_verdict="video_flat_2")
case("video_flat_2 bottleneck missing no crash", W(7, lead=8), [P], want_verdict="video_flat_2")
# live reference replay
live = [json.loads(l) for l in open(os.path.join(OPS, "throughput.jsonl")) if l.strip()]
cur = copy.deepcopy(live[-1]); hist = live[:-1]
case("live 9.48->5.51 1/3 not improving", cur, hist, not_improving=True, want_reason="fell")
# silent improving with 15-19% fall (flag only)
r = T.judge(W(8.3, lead=8), [P]); silent_fall = (r["verdict"] == "improving" and not r["verdict_reasons"])

for n_, v, rs, um, ok in rows:
    print(("OK  " if ok else "HOLE"), n_, "|", v, "|", rs, "|", um)
print("FLAG 17% fall with lead faster reads improving with no reason named:", silent_fall)
print(f"{len(holes)} holes of {len(rows)}")
