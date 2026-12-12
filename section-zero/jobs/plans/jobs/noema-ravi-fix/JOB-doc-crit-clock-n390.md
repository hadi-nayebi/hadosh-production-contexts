---
id: N-390
row: DOC-CRIT-CLOCK
beat: B049-B109
family: DOC
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:31 EST"
attempts: 1
report: JOB-doc-crit-clock-n390.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 2}
start: "17:29"
end: "17:31"
branch: muse/sz-jobs
---

# N-390 DOC critique of N-384 clock-ruling proposal (read-only grep/read, no code run)

ARC: cross-beat. Sources: `JOB-doc-clock-ruling-n384.md`, its sole source `JOB-doc-clocks-n377.md`, spot-check `JOB-ctx-code-b076-n336.md`. Verdict: do not sign as-is; amend per below. Never self-reviewed.

3 load-bearing claims, 0 duplicates:
1. **Claim 1's recommended rebase (a) is unproven and its hybrid is unspecified — highest risk.** N-384 recommends frag_new content +6.547s onto J0118 clock, yet neither N-384 nor N-377 compares the live root (both list it as a gap), so "keeps upstream/downstream absolute times valid" assumes J0118 is what live neighbours B082/B109-end actually sit on; if live already adopted frag_new, (a) creates the 6.547s splice break it claims to avoid. Content authority rests on one field (`voices:{hadi:null,…}`) — no diff proves frag_new's nodes/cues/labels aren't stale vs J0118 in other respects, so signing adopts an untested content×clock hybrid. And "+6.547s" never says which fields shift (beats, voice placements, cues, nodes, tracks): N-377's B050 −2.1333s node/track-only dual clock proves fields inside one file need not share a clock, so a blanket shift can double-shift or strand internal offsets. Fix: live-root clock check first, field-level shift list, and a content diff beyond the voice lock before Ravi signs.
2. **Claim 2 over-generalises +10.490s and collides with claim 1 at B109.** Evidence is B059 and B062–B064 only (N-377); N-384 extends it to "B059–B064" including unevidenced B060/B061, and treats J0107's −10.49s at B109 as the same clock family on numeric coincidence alone, with no provenance. B109 then has three clocks (J0118, frag_new −6.547, J0107 −10.49) and the proposal gives no precedence order or resulting total runtime, so two signed rows can both be "followed" and still disagree by 3.943s at the ending. "Verified per beat against placed voice" is also empty without placed word onsets (listed missing) or a tolerance. Fix: restrict the constant to evidenced beats, state B109 precedence + runtime explicitly, define verification tolerance/anchor.
3. **Claim 3's relative anchoring is not operational, and the ruling form can deadlock or false-pass.** "Anchor to placed Ravi voice/cues" presumes placed voice is itself on the canonical clock — N-336 B076 shows a staged voice shell (`UNKNOWN_PLACED_CLIP_unmoved_shell`, src null) ~10.8s off the sz-jobs clock, a conflict N-384's ranges never assign a canonical copy for (B065–B082 largely uncovered; fragment list also skips e.g. B100–B101). No anchor definition (clip start vs word onset), tolerance, or drift handling (0.269s B066–B071) is given, so two workers can both comply and land differently. The sign-off row (`range | file | origin | conversion | voice lock | splices checked`) has no version/hash, evidence link, checker≠owner, or expiry: a signed row silently survives later file changes, and "unsigned = blocked" with per-range granularity lets one missing signature stall beats that were never in conflict. Fix: per-beat rows with file hash + anchor + tolerance + evidence, coverage for B065–B082/B100–B101, and re-sign trigger on file change.

Gaps: live-root clock, frag_new-vs-J0118 content diff, placed word onsets, B109 precedence/runtime, plan_ready=no, gaps_closed=0, json_writes=0. Never self-reviewed; reviewer ravi pending-review.

STATS: `N-390,B049-B109,DOC,17:29,17:31,2,3,3,0,0,0,1,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
