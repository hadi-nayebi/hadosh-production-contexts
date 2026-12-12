---
id: N-684
beat: B108-B111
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
# N-684 DOC audit — ending-A trim / 15:00 cap packet (decides nothing)

Read-only grep/read of `JOB*.md` in ravi-fix/ (582 files); no project code run; no OPEN item resolved; never self-reviewed. Prior packet: JOB-doc-ending-v2-n406.md (runtime table, wording), JOB-doc-ending-packet-n622.md (supersession/OPEN stack), JOB-doc-crit-ending-n397.md (packet-completeness critique). Baseline numbers cited, not re-derived: A extended 903.1s/910.2s over 900s cap both readings; A-TRIM (−17.3s est.) 885.8s/892.9s ≈14:46/14:53, stricter margin 7.1s (N-406:23).

CLAIMS (3, 0 duplicates vs N-397/N-406/N-622):
1. **A-TRIM's cap margin is smaller than the known clock uncertainty, so "under cap" is not robust even on its own estimates:** stricter margin 7.1s (N-406:23) < placed-clock disagreement 10.49s (J0107 vs J0118, N-406:23). Same test: B's stricter margin is 900−889.9=10.1s, also <10.49s; only C (900−849.7=50.3s) clears the uncertainty band. A-TRIM/B cap compliance therefore flips within already-documented clock error; C's does not. (New margin-vs-uncertainty comparison; N-406 claim 1 / N-622 claim 3 state only general estimate/clock dependence.)
2. **The actual trim cuts are absent from the JOB packet:** `A-TRIM` occurs in only 2 of 582 JOB docs (N-406, N-622), and neither reproduces the cuts — N-406:27 gives full untrimmed A wording, then only "(A-TRIM rewords B109b and cuts elsewhere — see pack §2)". Hadi cannot approve *which lines* the −17.3s removes, or judge the B109b reword by ear, from JOB docs alone; the morning-decision-pack §2 text must be pulled into the packet verbatim before a trim pick. (Extends N-397 claim 2, which flagged missing A/B/C wording/length generally, to the still-missing trim-specific diff.)
3. **Unplaced tail costs eat a fifth-plus of the remaining margin before B110/B111 are even counted:** A-doc music settle 1.5–2s is "neither placed" (N-406:32); adding it to the stricter A-TRIM total leaves 5.1–5.6s margin (7.1−2.0 to 7.1−1.5), before exit-shot move, caption state, or any B110/B111 content — neither B110 nor B111 is mentioned anywhere in N-406/N-622 (grep: no hits). Cap table is narration-estimate-only, not a finished-film total.

GAPS: Hadi pick (A/A-TRIM/B/C/placed/ARC-END) + trim-cut approval, pack §2 verbatim in packet, ARC v1.2/ARC-END sync (N-622: N-406 scope superseded, ~15:28 vs ~13:18), authoritative clock + measured re-sum, placed music settle/exit shot/captions, B110/B111 scope, voice mode, plan_ready=no, json_writes=0, gaps_closed=0. Reviewer ravi, pending-review; never self-reviewed.
STATS: N-684,B108-B111,DOC,18:20,18:22,2,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y
