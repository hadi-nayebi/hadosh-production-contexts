---
id: N-655
beat: B001-B035
kind: DOC
status: done-unreviewed
owner: noema
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
gaps_closed: 0
duplicates: 0
updated: "2026-12-11 18:16 EST"
branch: muse/sz-jobs
---
# N-655 DOC audit: caption-wiring packet B001-B035

Read-only grep of packet docs in ravi-fix/ (`JOB-captions-b001-035.md`, `JOB-live-3f47149-audit.md`, `JOB-v5-strict-captions.md`, `JOB-v5-merge.md`, `JOB-INTEGRATE-ravi-zero.md`); no project code run. ARC-tag: pipeline-integrity. Never self-review; reviewer ravi pending-review.

## CLAIMS (3, 0 duplicates)
1. **Only the v5 rebase is integratable caption text; v4 is a stale-base trap, and the v5 merge weakened its own check.** v4 captions sit on pre-expansion `integrated/` (B027/B030 caption = old placed text, narration vs final_script 33/35); live `3f47149` expanded B027/B030 in film but has `written.caption=None` all beats; v5 correctly rebased (`caption==live narration` 35/35 asserted, semantic diff vs live = captions + strict root only). But `JOB-v5-merge.md` then re-injected captions "from base" into merged pulse/chip fragments — the same merge that caught a parallel worker overwriting the B015 token node — and its verify line drops to count-only ("captions 35"), with no post-merge caption==narration or caption==take-text equality. Cherry-picking v4 fragments would silently revert B027/B030 wording; trusting the merge count would miss an overwrite. Ravi integration must take v5-base captions and re-assert equality on the merged tree, not the count.
2. **"Wiring" is undefined in the packet — no doc names the render source or timing schema, so there is nothing yet to integrate against.** The captions job invented `written.caption` because no caption/subtitle field existed and player wiring "was not in integrated tree"; v5/v5-merge/live-audit all carry "player caption wiring/render verify owed" without specifying whether the player derives captions from `written.narration` (making the new field redundant/dead) or renders `written.caption`, nor how a single beat-level caption is timed/split across clips (B032 = 5 clips, B033 = 3 clips, multi-sentence beats, phone legibility all explicitly unverified). Decision owed by Ravi/integrator before any caption PASS: name the source field + per-clip timing rule, then one in-player render check; until then every 35/35 is a JSON-text claim in an unintegrated package.
3. **Verification is asymmetric and the identity validator is blind to all of it.** Take-text equality was proven only B011–B031 (21/21, pre-live base); B001–B010/B032–B035 rest on narration==final_script, never ear/ASR-checked; after live expanded B027/B030, v5 re-asserted caption==live narration but no doc re-checks caption vs the new placed take text for those beats. The repeated gate in the packet is Ravi-zero identity 41/41, which passed while B015 caption said the old line against the changed spoken line. Gate to add at integration (packet's own lesson, still unimplemented): caption == placed take text == locked script per voice mode, run on the merged/live tree — not identity count, not caption count.

gaps_closed=0, duplicates=0, plan_ready=no, effective=pending-review.

STATS: `N-655,B001-B035,DOC,18:15,18:16,1,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y`
