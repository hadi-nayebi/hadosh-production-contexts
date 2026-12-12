---
id: N-399
row: DOC-CLOCK-V2
beat: B049-B109
family: DOC
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:33 EST"
attempts: 1
report: JOB-doc-clock-v2-n399.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 3}
start: "17:30"
end: "17:33"
branch: muse/sz-jobs
---

# N-399 DOC amended clock ruling v2 — fixes N-390 critique of N-384 (read-only grep/read, no code run)

ARC: cross-beat. Supersedes N-384 proposal; sources N-390 (critique), N-384, N-377, N-336. Still a proposal: Ravi signs/amends. Until the claim-1 precondition gate passes, no absolute-time copying between copies and no PLAN/integrate on affected beats. Never self-reviewed.

3 load-bearing claims, 0 duplicates:
1. **B083–B109: no rebase is recommended until a precondition gate passes — live-root clock, field-level shift list, content diff (fixes N-390 claim 1).** N-384's recommended (a) is withdrawn as unproven. Gate, in order: (i) read live root's B082 end / B083 start / B109 end + total runtime and state which clock live neighbours actually sit on (J0118, frag_new = J0118 −6.547s, or neither); (ii) content diff frag_new vs J0118 normalised by −6.547s across nodes/cues/labels/tracks/voice ids — the `voices:{hadi:null,…}` lock alone no longer carries content authority, and every non-voice-lock difference is listed for Ravi adjudication, not silently adopted into a content×clock hybrid; (iii) field-level shift list per fragment (`b083-086a`, `b086b-087`, `b088-092b`, `b093-094d`+`b094e-094j`, `b095-099`, `b102-107`): only absolute-time fields shift (beat start/end, voice placements, cue times, node times, track times), durations and internal relative offsets must be provably unchanged, and any field on its own internal clock (B050 −2.1333s node/track-only lesson, N-377) is named and handled separately — no blanket +6.547s. Decision tree after the gate: live = J0118 → rebase frag_new content +6.547s per the field list; live = frag_new → declare frag_new clock canonical, shift nothing, re-check B082→B083 splice + total runtime; live = neither → BLOCKED, escalate to Ravi, no worker invents a third conversion.
2. **+10.490s is restricted to evidenced beats only, and B109 gets an explicit precedence order (fixes N-390 claim 2).** The constant applies solely where evidenced (N-377): B059 and B062–B064 staged→J0118. B060/B061 are excluded — unevidenced, no extrapolation across the gap; each needs its own staged-vs-J0118 comparison before any conversion. At B109 precedence is: (1) the claim-1 gate outcome (J0118 clock or frag_new clock, whichever live root proves), (2) nothing else. J0107's −10.49s at B109 is treated as numeric coincidence with unproven provenance, is non-authoritative, and its timeline values are rejected at B109 — never +10.49s-rebased there, so the 3.943s three-clock disagreement cannot be produced by following two signed rows. The signed B109 row must state resulting total runtime explicitly (value comes from the claim-1 live-root read; not asserted here). Verification is now defined, as a proposal for Ravi to sign: anchor = placed Ravi voice clip start in the canonical fragment; a conversion passes only if every converted cue/node preserves (time − anchor) within ±0.05s and beat duration is unchanged; word-onset sync remains unverifiable until placed word onsets exist and is not claimed.
3. **Relative anchoring is operationalised per beat, with full coverage and a non-deadlocking sign-off form (fixes N-390 claim 3).** Anchor definition: a placed Ravi voice clip with non-null src already on the canonical clock for that beat; clip start is the anchor point. A staged shell is never an anchor — B076's `UNKNOWN_PLACED_CLIP_unmoved_shell` (src null, ~10.8s off sz-jobs clock, N-336) makes B076 BLOCKED-no-anchor until a real placed clip exists, not anchorable to shell/plan/final_script times. Drift is not interpolated: the B066–B071 0.269s scene→JSON drift means conversion is measured per beat, never extrapolated from neighbours. Coverage is explicit for every beat B049–B109, including previously uncovered B065–B082 and B100–B101; beats with no clock conflict get an explicit `no-conflict` row rather than silence. Sign-off form, one row per beat (not per range): `beat | authoritative file + hash/version | clock origin | conversion to canonical | anchor clip id + start | tolerance | voice lock (hadi:null?) | splice neighbours checked | evidence link | checker (≠owner) | signed date`. Any file-hash change voids that beat's row and triggers re-sign; an unsigned/void row blocks integrate for that beat only, never its neighbours.

Gaps: claim-1 gate not yet run (live-root clock, frag_new-vs-J0118 content diff, field-level shift lists), B060/B061 offset evidence, placed word onsets, B076 real placed clip, total runtime value, Ravi signature/amendment, plan_ready=no, gaps_closed=0, json_writes=0. Never self-reviewed; reviewer ravi pending-review.

STATS: `N-399,B049-B109,DOC,17:30,17:33,3,3,3,0,0,0,1,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
