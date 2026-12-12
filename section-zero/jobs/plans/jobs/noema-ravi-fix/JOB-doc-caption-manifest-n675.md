---
id: N-675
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
updated: "2026-12-11 18:18 EST"
branch: muse/sz-jobs
---
# N-675 DOC audit: caption manifest packet

Read-only grep of `JOB*.md` in ravi-fix/ only; no project code run. ARC-tag: pipeline-integrity. Never self-review; reviewer ravi pending-review. Extends N-644/N-655/N-660 without repeating census, wiring, or v5-zip claims.

## CLAIMS (3, 0 duplicates)
1. **No caption manifest exists — caption proof is borrowed from four heterogeneous voice-take manifests covering only B011–B031.** `JOB-captions-b001-035.md` is the sole doc joining captions to manifests, citing `manifest-B011-015`, `assets/manifest-B016-020`, `manifest-B021-025`, and `overflow-fix-B026-031` (not even named a manifest; elsewhere the same range is generic `manifest.json`). B001–B010 and B032–B035 explicitly have "no local take-text manifest," so 14/35 beats' caption-vs-spoken claim rests on narration==final_script, and B036+ has no manifest entry at all. There is no single packet a reviewer can open to see, per beat, caption text vs placed take text vs locked script.
2. **The borrowed manifests cannot carry a caption verdict — their schema is voice identity, not captions.** Per JOB-B011-015/B016-020/B021-025/B026-031 the manifests record sha256/duration/LUFS/slot/exact take text for Ravi-zero identity; no doc records a caption field, caption-text hash, per-clip caption timing/split, or render source in any manifest. So a caption edited, overwritten in a merge, or drifted from the take after manifest generation changes no manifest hash and fails no manifest check — the packet certifies the audio file, silently implying the caption that was compared to it once, in prose, in another doc.
3. **No manifest binds a caption set to a tree/base, so stale and current caption packets are indistinguishable by manifest.** The B011–B031 manifests belong to the pre-live integrated tree; live `3f47149` then expanded B027/B030 narration, and `JOB-v5-strict-captions.md` rebased captions to live narration 35/35 — but no manifest entry, version, or fragment-sha list was created for that caption set (grep `caption.*manifest|manifest.*caption` finds only validator/seeded-defect requirements, no caption manifest). An integrator holding v4 fragments, v5 fragments, and the four voice manifests cannot tell from any manifest which caption text matches which base. Fix owed (Ravi to ratify): one caption manifest per integration candidate — beat, caption text+hash, placed take id+hash, locked-script line, base commit, fragment file+sha — generated from the candidate tree, not hand-copied; absent that, caption PASS stays a prose claim.

gaps_closed=0, duplicates=0, plan_ready=no, effective=pending-review.

STATS: `N-675,ALL,DOC,18:17,18:18,1,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y`
