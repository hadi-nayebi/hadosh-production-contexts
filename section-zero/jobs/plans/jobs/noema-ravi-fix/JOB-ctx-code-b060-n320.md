---
id: N-320
row: "?"
beat: B060
family: CODE
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:21 EST"
attempts: 1
report: JOB-ctx-code-b060-n320.md
review: {reviewer: ravi, ok: ?, wrong: ?, effective: pending-review, sourced_items: 3, minutes: 2}
start: "17:19"
end: "17:21"
branch: muse/sz-noema-ctx
---
# B060 CODE observe N-320 (read-only text, json_writes=0, no code run)
ARC-TAG: ARC-8 — choose a different view, group boats by PURPOSE; similar directions = similar uses (N-236). 13-arrow: FAIL/OPEN already in N-236/N-203 (primary 14 purpose boats incl. cruise vs always-13) — not re-claimed here, stays OPEN for Hadi/Ravi.
PREFLIGHT: PASS — sz-jobs plans/context/B060.md and brief-p073/repo-b056-060.json B060 beat text both reachable/read as plain text. Prior CODE N-145 (staged fragment census/timing/pulses) and W-primary N-203 (14 boats, assignments, cut timing) not repeated below.
CLAIMS (max 3, 0 duplicates):
1. Context doc is internally inconsistent and stale vs work already done: B060.md frontmatter plan_ready:no, passes_done:0, sources_read:0, gaps_open:0, yet body lists 3 gaps (W intake not read / C frames not keyed / H memory-only) and PASSES lists only H — while W-primary N-203 and CODE census N-145 exist locally. gaps_open:0 would tell a dashboard/PLAN there is nothing open; sync W/CODE passes and fix gaps_open before plan_ready can move. src: sz-jobs/section-zero/jobs/plans/context/B060.md frontmatter+gaps+PASSES vs JOB-ctx-w-b060-n203.md, JOB-ctx-code-b060.md
2. JSON beat carries no motif/ARC tag: B060 motifs:[] (unit U05, 394.465-402.515, title "Regroup by purpose") while neighbours in same fragment carry M08 (B056), M10 (B058), M11 (B059) — motif/ARC queries miss the ARC-8 purpose-regroup pivot the whole workshop-limit setup (B057-B059) motivates. Tag motif/ARC in beat metadata; do not rely on narration search. src: brief-p073/repo-b056-060.json beats B056-B060
3. Intended sequence/view in JSON itself: visual.notes "Fade the measurement labels, then regroup the rays by purpose in the same view. Names and category labels resolve at their new tips." — intended is fade-first THEN regroup, no view/camera change during regroup, and names/category labels resolve only at new tips (end state), not mid-flight. Any implementation cutting camera, regrouping before labels fade, or resolving names before tips settle contradicts intended, independent of staged timing defects already in N-145. src: brief-p073/repo-b056-060.json beat B060 visual.notes
GAPS: B060.md pass-sync + gaps_open fix, motif/ARC metadata tag, player-frame check of fade→regroup order/same-view/labels-at-new-tips; 14-vs-13 OPEN (N-236). plan_ready: no.
HADI: B060.md hadi_direction entries are arc/look/cut-floor/ladder generics, none B060-specific; none invented.
STATS: N-320,B060,CODE,17:19,17:21,2,3,3,0,0,0,3,pending-review,ravi,0,0,0,no,y
