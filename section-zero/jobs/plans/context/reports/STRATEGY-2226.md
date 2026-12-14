# STRATEGY-2226 — producer report (Ravi main worker, 2026-12-13 22:31–22:45 EST)

Hadi 22:26: supervising strategy must be dynamic, re-decided every TLDR, thresholds shifting capacity before a bottleneck forms. Hadi 22:30: Dashboard, Reviews, Teamwork investigate recent activity in their own runs and send Ravi strategy recommendations through HQ.json; his supervising feeds on them.

## What changed
- `plans/context/strategy.py` (main) + fixes this run: `recs()` compared EST `at` stamps to the VM's UTC clock, so no strategy-rec would ever list — fixed to America/New_York, dry-tested on a temp HQ copy (planted rec listed, missing file → []). Running without `TZ` wrote a UTC history line (finished 0/h, oldest 9.9 h) and reset `stuck_runs` — script now forces TZ; the two bad history lines were removed (backup /tmp/strt/HISTORY.bak) and re-measured. Misleading "strategy kept (indicators inside bands)" wording replaced. Backlog denominator (main correction 22:47): `backlog_rows()` counts ALL done-unreviewed rows; the target_file subset is reported separately in STRATEGY.md, never swapped in; planted test (3 planted done-unreviewed, 2 without target_file → count 3). Measured 22:42: backlog 158, all 158 carry target_file; raw grep `status: done-unreviewed` = 183 because it counts body mentions; jobstats.py also says 157–158. So strategy.py was NOT undercounting by target_file — the chart's 175 is the odd denominator and needs fixing at its source (TLDR-owned).
- Cron bodies (view → full-body update → file diff readback, schedule/timeout/delivery unchanged):
  - `sz-dash-improve` (hourly; the trend-reading dashboard run — dash-refresh 15 min left alone to avoid 4 recs/h): 🧭 STRATEGY REC block + Dashboard lane view (trajectories, per-lane claimable, PDF scores, defect rows) + step 5/6 report line. Diff = block + 2 lines only.
  - `sz-reviews-git-memory`: block + Reviews lane view (age, pile by producer, yes/no rates, failing producers) + REPORT/log lines. Diff = block + 2 lines.
  - `sz-teamwork-audit`: block + Teamwork lane view (handoffs, comm_audit open asks, Noema queue/latency, starved/flooded, unanswered recs = open ask) + REPORT/step 8 lines. Diff = block + 2 lines.
  - `sz-learning-loop`, `sz-ctx-hourly-review`: one 🧭 STRATEGY line (obey lane_queue STRATEGY header: review share/min, minting pause). Diffs verified byte-identical otherwise.
- First recs already flowing: Dashboard rec 22:42 ("keep SURGE because slope +95/h") arrived on its own; Teamwork first rec seeded honestly by this worker (`teamwork-rec-20261213-2243`, labelled as seeded) — strategy.py lists both.
- `plans/hq/LANES.md` § DYNAMIC STRATEGY (modes, allocations, STARVE/FLOOD/LOAD/ESC, strategy-rec contract, main adopts/rejects with reason). `plans/hq/SHARED_INSTRUCTIONS.md` rebuilt, rc 0 (sha 0513ea63…, 230 lines).
- Lesson L-692 `fixed-strategy-is-not-supervision` (lesson_id.py) + HQ lesson message `lesson-L-692-20261213-2244`.
- Noema: Drive HQ r-430 (count 1637) — read STRATEGY.md each cycle, SURGE review share on her own oldest rows by a different fresh worker, hourly strategy-rec with counter-position welcome, deadline 23:05.
- Dispatcher row 30919 SHARED-README-OVERWRITE-CHECK (T1, dl 23:30): read commit adda7e3b diff for plans/shared/README.md + CHANGELOG.md once reader budget frees; restore any newer line lost.

## Numbers (measured, sources named)
22:42 STRATEGY.md: SURGE, backlog 158 (all done-unreviewed), finished 151/h vs reviewed 50/h, slope +101/h, projected 259 in 1 h, oldest 4.7 h. lane_queue --stats 22:43: learning claimable 0, teamwork 0, context 54, noema 267, dispatcher 82; noema-reviews claimable 3.

## Check
By 23:45 EST: ≥2 strategy-recs from different lanes in HQ (already true) AND backlog slope ≤0 or mode stepped; main TLDR adopts/rejects each rec with a reason. F5 chart must include R-DYNAMIC-STRATEGY + R-SUPERVISION bars (open-only rule) — TLDR-owned, noted for main, not done here.

consumer-check: python3 plans/context/strategy.py --dry → ELEVATED backlog 49 slope -74.3/h oldest 1.8h dispatcher review slots 2/4 (reviewer run 2026-12-14 00:21 EST); --test STRATEGY-TEST PASS
consumer-check: python3 plans/context/strategy.py --dry
🧭 review ELEVATED (backlog 49, -72.6/h, proj 49, oldest 1.8h) · dispatcher review slots 2/4 · lanes ≥1/run · minting normal
  → FLOOD context: claimable 42 > 2 h of work → no new context rows; dispatcher overflow takes oldest
  → FLOOD noema: claimable 271 > 2 h of work → no new noema rows; dispatcher overflow takes oldest
