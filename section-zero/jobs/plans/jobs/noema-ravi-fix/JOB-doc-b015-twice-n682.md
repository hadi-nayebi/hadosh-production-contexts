---
id: N-682
beat: B015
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

# N-682 DOC audit B015 'twice' picture-token missing packet (R-V12d)

Read-only grep of `JOB*.md` in ravi-fix/ only; no project code run, json_writes=0. Prior cited, not repeated: token asset/node/pulse spec + static verify (`JOB-b015-token.md`), live missing-token flag (`JOB-live-3f47149-audit.md:31,42,52`), copy-vs-live timing divergence + unratified second sentence (N-454 claims 2–3), merge overwrite/rejection (N-660 claims 2–3). Never self-review; reviewer ravi, pending-review.

## Claims (max 3, 0 duplicates)

1. **No doc attests the film properties R-V12d actually needs — only static spec + presence.** Token verify covers cap 35px, contrast 15.1:1 on its own cream, 0 overlaps, JSON parse (`JOB-b015-token.md` Verify), explicitly not in-player onset or tray contrast in situ; merge verify adds only "token in root+fragment" (`JOB-v5-merge.md` Verify). So closure gate for Ravi is exactly three player checks no packet doc records: (a) fade 78.85–79.00 lands on spoken quoted "twice", (b) plaque legible against actual tray at display size, (c) pulse peak 79.00 reads as emphasis, not flicker. Until recorded, R-V12d stays open regardless of asset existence.
2. **Packet gives only absolute times on a stale base; the portable relative spec is absent.** Node time [78.85, 83.412], pulse at 78.85 were anchored to live-at-3f47149 voice-15 75.037–80.986 (`JOB-b015-token.md` Observe/Execute), while the integrated copy's voice-15 runs 74.912–83.032 (N-454 claim 2). Derived relative spec Ravi must re-anchor to current live take, not transplant absolutes: fade start = voice_start + 3.813s, pulse peak = voice_start + 3.963s (onset−20ms), hold extends 2.426s past voice end to beat end 83.412. Any retimed live fragment silently breaks all three absolutes; no doc states these offsets.
3. **Grouping was never checked, only non-overlap — geometry associates the token with neither numbers nor "anything" clearly.** Box [525,150,230,68] ends y218; anything stone starts y305 (87px gap), brass rule y436 (218px gap), numerals y473 (`JOB-b015-token.md` Observe/Verify). Verify proves 0 overlaps, but the teaching claim "twice belongs to the numbers" needs visual grouping with rule/numerals, and the token sits nearer the anything stone than the numbers it supposedly belongs to. Ravi player/eye check owed: does placement read as attached to numbers, floating label, or attached to anything? Fix direction if floating: move toward rule band or add connector — decision Ravi/Hadi, not made here.

## Gaps
- Player onset/legibility/pulse/grouping evidence: absent (claim 1, 3).
- Current live-head voice-15 timing to re-anchor offsets against: absent from JOB corpus (claim 2).
- Ravi review/integration verdict on token asset itself (sha e6d8543c… in `JOB-b015-token.md`): absent; frontmatter there still review ok `?`, effective no, branch `?`.

gaps_closed=0, duplicates=0, plan_ready=no, effective=pending-review.

STATS: `N-682,B015,DOC,18:20,18:22,2,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y`
