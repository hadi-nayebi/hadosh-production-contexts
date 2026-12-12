---
id: N-644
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
updated: "2026-12-11 18:14 EST"
branch: muse/sz-jobs
---
# N-644 DOC audit: caption defects census

Read-only grep of `JOB*.md` in ravi-fix/ only (546 files at census); no project code run. ARC-tag: pipeline-integrity. Never self-review; reviewer ravi pending-review.

## CLAIMS (3, 0 duplicates)
1. **Caption coverage stops at B035; B036–B109 have no placed-caption audit at all.** Only 37/546 JOB files mention `caption` (79 mentions), and the only dedicated audit is `JOB-captions-b001-035.md`: `written.caption` added 35/35 in local integrated/v4/v5 packages, but `JOB-live-3f47149-audit.md` records live fragments with no `written.caption` field (caption=None all beats, fix NOT integrated) and `JOB-v5-merge.md` FAIL-open "not integrated live". Beyond B035 the corpus holds only scattered primary-SRT cue-segmentation notes (B049, B054, B056, B058, B059, B067, B085) and B089 explicitly has no audio/caption asset to time from — no file audits a placed caption field, timing, or render for any beat B036–B109. The ending packet still lists captions unwired with `on_screen_text:[]` placed (N-406). So ~2/3 of the film has caption state unknown-by-absence, not verified.
2. **Player wiring is the recurring unclosed defect, repeated in 6 files and closed in none.** `JOB-captions-b001-035.md` (no caption field existed; new field needs integrator confirmation it renders, timed to clips), `JOB-v5-strict-captions.md` ("player caption wiring + strict listen still owed"), `JOB-v5-merge.md` (player caption render verify FAIL-open), `JOB-live-3f47149-audit.md` (caption wiring in exact ask to Ravi), N-397/N-406 (caption state missing from finish criteria / unwired). No JOB file records a player actually rendering `written.caption`; every "35/35" claim is a JSON-text equality claim in an unintegrated package. Until Ravi wires/confirms the render path and one in-player check exists, caption PASS claims are text claims, not film claims.
3. **Text-divergence defects cluster exactly where wording changed, and caption==narration does not catch them.** Census of named defects: B015 caption said the old line while placed Ravi take spoke the changed line (21 caption mentions, the most-cited beat; fixed locally, not live per claim 1); B027/B030 caption matches placed old text but not expanded final_script (12 B030 mentions); B018 JSON narration/caption ("larger… Both moves…") ≠ primary alignment ("bigger… Either…"), canonical wording unruled; B003 transcript.txt vs motion-plan prose diverge so captions built from either mismatch the other; B049 caption cue end 15.780 vs word-timing end 15.64 (0.14s unreconciled); B032/B033 multi-clip beats have one beat-level caption, no per-clip split/timing; B001–B010/B032–B035 never ear/ASR-verified against spoken. Gate needed (per captions job's own lesson, still unimplemented in corpus): caption == placed take text == locked script, per voice mode, plus per-clip timing — identity validators pass while captions are wrong.

gaps_closed=0, duplicates=0, plan_ready=no, effective=pending-review.

STATS: `N-644,ALL,DOC,18:13,18:14,1,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y`
