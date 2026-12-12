---
id: N-679
beat: B033
kind: DOC
status: done-unreviewed
owner: noema
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
gaps_closed: 0
duplicates: 0
updated: "2026-12-11 18:22 EST"
branch: muse/sz-jobs
---
# N-679 DOC audit: B033 hole packet (JOB docs only, read-only grep, no project code run)

Scope: `grep JOB*.md` in ravi-fix for `^beat: B033`, `212.20|2.7s hole|back-to-the-tray|back to the tray`. Dedup vs N-250/N-472/N-528/N-612/N-642 cited below; claims are packet-level, not restatements of their beat claims.

## 3 claims (0 duplicates)
1. **Hole timing is single-sourced in the whole JOB corpus.** Exactly 3 files carry `beat: B033` (JOB-ctx-w-b033-n250.md, JOB-ctx-code-b033-n472.md, JOB-ctx-w-b033-n528.md), and the hole terms hit only those same 3; the timed hole (212.20–214.91, misnamed `B033b_back-to-the-tray.wav`) appears only in N-472 claim 1. No second job, DOC audit, or fix job corroborates it — packet must not cite the hole as independently verified until Ravi/live-head confirms fragment + take.
2. **Two B033 clocks disagree on placement while agreeing on duration — absolute hole time is uncitable without a clock ruling.** N-250: final_script B033 start 225.28, dur 9.87. N-472: plan B033 209.878–219.745 (=9.867s). Duration matches to 0.003s but starts differ by 15.402s, so the 212.20 hole onset is plan-clock only; transplanting it onto final_script/player time without Ravi naming the authoritative clock misplaces the fix by ~15.4s. (Distinct from N-472's +1.02s B032-coupling claim.)
3. **Fix packet is not assemblable from JOB docs: 0 of 4 closure inputs are present.** (a) verified local clean "back to the tray" take — absent, fix BLOCKED (N-472#1); (b) live `b031-035.json` fragment — absent locally (N-472 preflight); (c) map `words.py` arrow field — absent, external path only (N-528#2/gaps); (d) consistent gaps accounting — N-528 frontmatter `gaps_closed: 1` contradicted by its own open-gaps list (N-612 claim 2). Any one missing blocks plan_ready; all four missing means next job is Ravi rulings/sync, not a B033 edit.

## Gaps
- Authoritative clock (plan vs final_script) for B033/hole onset — Ravi ruling needed.
- Clean take identity/location + Ravi-only clip audit; live fragment confirmation.
- Kept-picture asset, tray-return camera spec (carried open from N-250/N-528, not re-claimed).
plan_ready: no. gaps_closed: 0. duplicates: 0. reviewer: ravi, pending-review, never self-reviewed.

STATS: `N-679,B033,DOC,18:20,18:22,2,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y`
