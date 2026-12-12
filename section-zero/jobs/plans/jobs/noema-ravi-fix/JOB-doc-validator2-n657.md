---
id: N-657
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
# N-657 DOC audit: validator blind-spots packet (seeded-defect tests)

Read-only grep of `JOB*.md` in ravi-fix/ only (555 files at snapshot); no project code run, validator not executed. ARC-tag: cross-cutting verification gate. Builds on N-648 census without repeating its claims: this is the executable test packet. Never self-review; reviewer ravi pending-review.

## CLAIMS (3, 0 duplicates)
1. **Audio-level quality is manual per-batch, absent from the gate.** `loudness` 0/555 files, `clipping` 1/555, validator+loudness/clipping co-occur in 0 files; yet LUFS appears in 15 files and true-peak/dBTP in only 3, as hand-run batch checks (target ≈-20.1 LUFS, TP ≤-2.46..-2.81, silence-trim, 48k mono) with inconsistent encodings recorded (pcm_s16le in one batch, pcm_s24le in another). A silent, clipped, off-loudness, or wrong-rate take passes every recorded validator check.
2. **Referential integrity is discussed, never gated as a set.** Missing/dangling/broken-ref in 42 files, duplicate-id/job in 37, stale-base in 15, frontmatter in 112 — but validator co-occurs with frontmatter in only 3 files and aspect/fps in 2. The one recorded referential rule is narrow (hard-fail narration clip missing `voices.ravi`); no file records a gate rejecting a dangling asset path, duplicate job/clip id, stale base, or bad frontmatter type as a class.
3. **No seeded-defect run is on record.** `seeded|mutation|inject defect` in only 2/555 files, `negative test` in 8 as requirement, while `hard FAIL` rhetoric spans 86. Packet below is therefore unproven until each row is run on a scratch copy and the FAIL output (naming beat/clip) is pasted into a job doc; a validator that has never been seen to fail certifies nothing. plan_ready=no until then.

## PACKET — seed each defect on a scratch copy; expected: hard FAIL naming beat/clip, exit≠0, no PASS line
| # | Seeded defect | Blind spot closed |
|---|---|---|
| T1 | Rename a Hadi take to `ravi-b0xx` (hash mismatch vs manifest) | label-only identity |
| T2 | Delete one `voices.ravi` / point clip at nonexistent asset path | dangling ref |
| T3 | Take duration > slot by 0.5s (cf. B027 11.40s vs 3.265s) | slot-duration/truncation |
| T4 | Caption text ≠ take text by one word (cf. B015) | caption==take |
| T5 | Silent take; clipped take (TP >-1 dBTP); take at -30 LUFS; 44.1kHz take | loudness/peak/silence/rate (claim 1) |
| T6 | Duplicate clip id + duplicate job id; frontmatter `plan_ready: "no"` as string / wrong type | referential/frontmatter (claim 2) |
| T7 | Zero-size label parent box; on_screen_text token absent from inventory | geometry/text inventory |
| T8 | Root voice order includes non-Ravi fallback; stale base commit | strict-root/stale-base |

Pass criterion for the packet: 8/8 seeded defects FAIL with beat named, clean tree still PASSes, outputs recorded. Anything less = blind spot remains open, reported as such, never conditional pass.

gaps_closed=0, duplicates=0, plan_ready=no, effective=pending-review.

STATS: `N-657,ALL,DOC,18:15,18:16,1,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y`
