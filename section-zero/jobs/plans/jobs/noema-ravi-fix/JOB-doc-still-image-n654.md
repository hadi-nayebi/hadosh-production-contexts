---
id: N-654
beat: ALL
kind: DOC
status: done-unreviewed
owner: noema
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
gaps_closed: 0
duplicates: 0
updated: "2026-12-11 18:15 EST"
branch: muse/sz-jobs
---
# N-654 DOC audit still-image defects packet B054/B059/B062 (read-only grep of JOB*.md in ravi-fix/, no project code run)

Bounds: this packets prior per-beat findings into one triage decision; it does not re-prove them, run code, or check the player. Mention in a job doc ≠ live-film defect.

## CLAIMS (3, 0 duplicates)
1. **Severity is not equal — B062 first, then B059, then B054:** B062 is the only quantified >3s still-gap candidate FAIL (411.07–414.38, picture static except draw-in + 2 pulses; `JOB-ctx-code-b062.md:34`). B059 has the longest frozen element (fan-ray x/y hold 386.427–392.767, 6.34s) but chips/pulses/starfield still move (`JOB-ctx-code-b059.md:30`). B054's 6.87s hold has only opacity keys on 6 wire-* groups in-window (fan tracks=null) yet wire procession + starfield drift remain (`JOB-ctx-code-b054.md:29`). Fix/verify in that order; do not batch them as one uniform "add motion" job.
2. **Intentionality splits the packet — camera drift is the wrong fix for two of three:** B054 primary intent is a held wide comparison (tips vs shaft length, before naming the mean) with slow continuous camera, not a freeze (`JOB-ctx-w-b054-n197.md:28`, `JOB-ctx-w-b054-n547.md:21`); B059 primary intent is a frozen teaching hold (poses 53a=54=77.4), so the >3s rule must be met by pulses/label life or a Hadi ruling, not invented drift (`JOB-ctx-w-b059-n202.md:25`). B062 is the opposite: primary wants the dashed step drawn and both endpoints emphasised before the turn, and the static hold contradicts it — fix there is step-draw timing + endpoint pulses (`JOB-ctx-w-b062-n205.md:29`).
3. **One shared blocker gates all three — no player frame-diff exists for any of them:** B054 gap "player frame-diff still check 350.1-357.0" (`JOB-ctx-code-b054.md:33`), B059 "player stillness/frame check" (`JOB-ctx-code-b059.md:33`), B062 "player frames" (`JOB-ctx-code-b062.md:35`). Packet action: a single frame-diff pass over exactly those three windows (B054 350.1–357.0, B059 386.427–392.767, B062 411.07–414.38) against the >3s still bar, before any motion edit — code/doc grep alone cannot prove or clear stillness. Reviewer ravi pending-review; never self-review; plan_ready no.

STATS: `N-654,ALL,DOC,18:15,18:15,0,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y`
