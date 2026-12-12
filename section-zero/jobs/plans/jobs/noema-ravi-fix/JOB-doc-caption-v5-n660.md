---
id: N-660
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
updated: "2026-12-11 18:17 EST"
branch: muse/sz-jobs
---
# N-660 DOC audit: caption v5 merge packet

Read-only grep of `JOB*.md` in ravi-fix/ only (`JOB-v5-merge.md`, `JOB-v5-strict-captions.md`, `JOB-v5-pulses-chips-live.md`, `JOB-b015-token.md`, `JOB-captions-b001-035.md`); no project code run. ARC-tag: pipeline-integrity. Never self-review; reviewer ravi pending-review. Extends N-644/N-655/N-652 without repeating census, wiring, or rejected-register claims.

## CLAIMS (3, 0 duplicates)
1. **Packet contents are not auditable from the packet doc — 21 of 45 zip files are unaccounted.** `JOB-v5-merge.md` records Drive zip `muse-sz-noema-ravi-zero-v5.zip` (545,362B, 45 files, sha256 given) and names root + 7 fragments + `audio.js` + 14 chip webp + 1 token webp = 24 files; the remaining 21 are only "JOB docs", unnamed. No file list, per-file sha (except chip/token assets in root), or manifest exists in the corpus, so completeness/excess (stale fragments, old wavs — asserted absent, not listed) cannot be checked without downloading and diffing the zip. A merge packet whose inventory is a count + zip hash is a blob, not a reviewable packet; Ravi cannot confirm what he would integrate from the doc alone.
2. **Four concurrent workers wrote one shared tree with no ownership map, and the merge has no per-fragment provenance.** Strict/captions output went to `integrated-v5/section-zero/muse-polish/`, pulses/chips and token to `integrated-v5/section-zero/*.json` + a differently-named root (`section-zero-b001-035.final.json`); pulses worker never fetched b021-025 (1.15MB limit, labels unverified live) and did not touch root ("strict worker owns it"), token worker edited root assets. Collision already occurred: token node in b011-015 was overwritten by the pulses worker and reconstructed from the token job doc's box/time/pulse, not from a source diff. Merge verify (validator 41/41, `audio.js` check, captions 35, token present) records no per-fragment source (live copy vs muse-polish vs reconstructed), no post-merge semantic diff vs live `3f47149` — so the strict job's clean "captions + strict only" diff no longer describes the merged tree, and no doc enumerates the merged tree's actual total diff (captions+strict+pulses+chips+token, fragment by fragment). Integration from this packet requires re-deriving that diff; trusting the component docs understates it.
3. **Packet doc still reads as live work product with no superseded/quarantine marker.** `JOB-v5-merge.md` frontmatter: `status: done`, `branch: ?`, reviewer ok `?`; body ends with Drive zip + HQ n-021 and Ravi r-012 redirect, FAIL-open player verify, "not integrated live" — but no successor pointer. Later verdicts live only in other docs (r-013 rejected RAVI-ZERO v1–v5, strict/`audio.js` is Ravi's; see N-652). Anyone landing on the merge doc or zip first could re-propose integrating strict root + `audio.js` + captions as-is, re-litigating a rejected packet and risking overwrite of Ravi's live strict/player work. Fix owed (doc-only, Ravi to ratify): banner on `JOB-v5-merge.md` + zip description — REJECTED/SUPERSEDED per r-013, salvageable parts = caption text 35/35 + chip/token assets only, successor = Ravi strict/player job; do not integrate root/`audio.js`.

gaps_closed=0, duplicates=0, plan_ready=no, effective=pending-review.

STATS: `N-660,ALL,DOC,18:16,18:17,1,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y`
