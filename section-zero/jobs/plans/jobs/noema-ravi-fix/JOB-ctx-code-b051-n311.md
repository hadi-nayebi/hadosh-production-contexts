---
id: N-311
row: CTX-CODE-B051
beat: B051
family: CODE
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:19 EST"
attempts: 1
report: JOB-ctx-code-b051-n311.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 2}
start: "17:17"
end: "17:19"
branch: muse/sz-jobs
---

# N-311 CODE B051 observe — context doc vs b051 JSON text vs intended/ARC (read-only, no code run)

ARC: ARC-5→6 transition (three properties tell boats apart → where is the common part?), 13 arrows in force; boatness/average must not leak early (ARC-7). Tag src: JOB-arc-tag-b049-068-n236.md B051 row; arc iterating, conflicts OPEN, never worker-resolved.

Preflight PASS (not SKIP): `sz-jobs/section-zero/jobs/plans/context/B051.md` and b051 JSON text (`hidden_files/p072-exec/b051.json`, fragment b051-055) both reachable and read as text only. No JSON writes, no self-review — reviewer ravi, pending-review.

3 load-bearing claims, 0 duplicates (checked vs JOB-ctx-code-b051.md N-135 staged-build claims and N-236 ARC row; none repeated):
1. **Context doc metadata is internally inconsistent, so it cannot gate CODE.** B051.md frontmatter: `plan_ready: no, passes_done: 0, gaps_open: 0, sources_read: 0`, yet body lists gaps[0..2] (W intake unread, C frames unkeyed, H memory-only) and a PASSES H entry (CTX-H-later, 4 Hadi decisions). Decision: treat B051 context as raw/unchecked; a dashboard reading gaps_open/passes_done would falsely show no gaps. Fix counts before any plan_ready flip.
2. **Narration agrees, intended picture is uninventoried in both texts.** B051.md narration = JSON `beats[B051].written.narration` verbatim ("Those three properties…have in common?"), but JSON `on_screen_text: []` with note "draft: needs Hadi…not frame-verified; other labels not inventoried", `purpose` "draft: needs Hadi", status "Hadi comment #20 recall feels off — rewritten, close after Hadi agrees"; B051.md carries only generic hadi_direction (ARC-LOCK/LOOK/MATERIAL/CUT-FLOOR), no beat-specific Size/History/Speed plaque, pulse, or group-exit spec. CODE labels built from these two texts alone would be invented, not sourced.
3. **Recede timing conflict OPEN between JSON visual note and intended sequence.** JSON B051 visual: "Recall size, history and speed on their reference axes. The cues recede while the narrator asks what the boats share." Intended P072 sequence (sz-jobs J0139-p072-b051-055/P072-job.md): recall plaques, pulse on "three", group-exit axes/plaques/plane/houseboat label after the question, origin recede is B052 ("move the shared starting point farther back"). If cues/origin recede during B051's question, B052's spoken move is pre-empted and ARC-5→6 loses its setup→move causality. Ravi to rule: hold fan through B051, exit/recede on B052, or amend JSON note.

Gaps: live-player frame check not done (text only per task); Hadi agreement on comment #20 rewrite still open per JSON status; plan_ready=no, gaps_closed=0, json_writes=0.

STATS: `N-311,B051,CODE,17:17,17:19,2,3,3,0,0,0,1,pending-review,ravi,0,0,1,no,y`
