---
id: N-303
row: CTX-W-B106
beat: B106
family: W
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:18 EST"
attempts: 1
report: JOB-ctx-w-b106-n303.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 0, minutes: 2}
start: "17:16"
end: "17:18"
branch: muse/sz-jobs
---

# N-303 W B106 primary observe — SKIP (primary unreachable, beat not retired)

ARC: ARC-16 stay-inside → Attention (B105–B107; bank example: attention makes clear which bank), src: hadi-chat 2026-12-11 16:35 ARC-16 (HADI_ARC_20261211-1635.md ARC table row 16), OPEN vs locked river/bank-outside ending (ibid OPEN gap 4); 13-arrow rule IN FORCE, src: hadi-chat 2026-12-11 16:47 ARC-13ARROW.

Preflight (text only, no code run): FAIL primary reachable, so 0 claims, 0 duplicates, no fake observe. B106 is not retired: ARC-LOCK cuts B100/B101/B103/B104, keeps B102 (plans/context/B106.md hadi_direction[0]), and B106 sits in ARC-16 B105–B107. W primary for B092–B107 per plans/context/SOURCE_MAP.md (B092–B107 row) = `grounded/takes/voice80–93` + `five/five/assets/092,098,103.wav` + `continuity/rel/story.py + timeline.json`, INTAKE.md L280–297; INTAKE_MAP.md grounded line: voice80–93 = B093–B107 ex B098/B102/B103, so B106's take is in that unsynced set. On this machine `assets-intake/` contains only computer/, glaze/, oned/ (+ tarballs/logs) — grounded/, five/, continuity/, review/, INTAKE.md all absent. Allowed packages cannot substitute: oned/ = B001–B020, glaze/ = B034–B038, computer/ voice46–voice69 (INTAKE_MAP.md), none covers B106. Secondary only: B106.md narration raw/src:none ("Take the word bank…"), not in live video, gaps[0] W unread, gaps[1] C unkeyed, gaps[2] H memory-only, plan_ready=no — restating it would be duplicate/fake, not primary observe.

Claims: 0 (SKIP; max-3 cap unused, 0 duplicates).

Gaps: sync grounded/ (voice80–93) + continuity/rel/ + INTAKE.md L280–297, then re-run W; ARC-16 stay-inside vs locked ending OPEN for Ravi/Hadi, C frames unkeyed, placed Ravi onsets unmeasured, plan_ready=no, json_writes=0.

STATS: `N-303,B106,W,17:16,17:18,2,0,0,0,0,0,1,pending-review,ravi,0,0,1,no,y`
