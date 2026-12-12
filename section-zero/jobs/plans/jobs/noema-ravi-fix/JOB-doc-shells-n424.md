---
id: N-424
row: DOC-SHELLS
beat: B066-B076
family: DOC
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:36 EST"
attempts: 1
report: JOB-doc-shells-n424.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 3}
start: "17:33"
end: "17:36"
branch: muse/sz-jobs
---

# N-424 DOC null-src shell remediation list B066–B076

ARC-9 house local map → shared direction → purpose kinds → house map (ARC-13ARROW throughout). Read-only grep/read of JOB-ctx-code-b066…b076 (N-326…N-336) + N-415 anchors; no code run, no player, json_writes=0. Remediation only — inventory already in N-415, not repeated as claims. Order = fix order; each item blocks PLAN/integrate for its beats until its acceptance check passes with checker ≠ owner.

## Remediation list (max 3)

1. **B066–B068, B071–B072 — splice placed Ravi voice into staged fragment, re-key, fix citations.** Defect: staged b066-072 `audio_runs voice-b066-072=[]`, beats `INFERRED_PROVISIONAL_do_not_key`, node keys film−2.1333; B066/B071/B072.md narration `src: none` (N-326/N-331/N-332). Fix: copy placed clips verbatim from sz-jobs JSON — B066 `ravi-b066` 450.351–456.631, B067 457.528–462.408, B068 463.304–468.385, B071 `ravi-b071` 469.282–474.973, B072 `ravi-b072` 475.869–483.269 (all +0.10, gain 0.861) — never invent/swap a take (Hadi takes noted-not-placed stay unplaced; one non-Ravi clip = hard FAIL); re-key every node/cue off film−2.1333 onto placed beat starts; rule B072's 2.20s gap (vs 0.90s elsewhere) fill-or-trim; correct B066–B072.md `src: none` → placed JSON citation + ARC-9 tag (B066/B072 missing). Accept: grep shows no `audio_runs …=[]`, no `INFERRED…do_not_key`, no `src: none` in B066–B072; measured word onsets recorded; Ravi-only clip audit 5/5.

2. **B069/B070 — make archive explicit, do not leave absence.** Defect: no beat, no zero-length shell, no B069/B070.md; fragment id `b066-072` jumps B068→B071, so archive ≡ accidental drop and plan §9.1 zero-length assert has nothing to check (N-326/N-330). Fix (Ravi's call, one of): add zero-length archived shells for B069+B070 in fragment + context dir with `status: archived`, or add explicit exclusion record in both places and rename/annotate fragment partial. Accept: dashboard/tooling reading fragment alone distinguishes archived from dropped; §9.1 check passes on a real record; no nodes/voice attached to either id.

3. **B073, B075, B076 — replace UNKNOWN/null voice shells with placed clips before any merge; B074 is the control case.** Defect: staged B073/B075/B076 `audio.voice: UNKNOWN_PLACED_CLIP_unmoved_shell`, `INFERRED…do_not_key`, estimated char-proportional cues; B076 asset `voice-shell-b076` src null `do_not_integrate_until_copied_verbatim`, staged beat 498.361–505.261 vs sz-jobs placed `ravi-b076`/`voice-b076` 509.301–515.570, beat 509.201–516.367, nodes `{}` (~10.8s off, N-336); B073 staged +3.816s vs plan, B075 +3.88s with no say-sport/say-transport cues (N-333/N-335). Fix: Ravi rules authoritative clock/copy first, then splice placed Ravi clips verbatim (B076 as above; B073/B075 placed equivalents to be named in ruling — do not key off 474.161/487.661), re-anchor all nodes/cues, replace estimated cues with measured onsets (B073 cutter ≥0.20s before "CUTter's", B075 labels 0.22s before sport/transport), fix B075/B076.md false `gaps_open: 0`. B074 needs no shell fix — placed `ravi-b074` placeholder 491.726–497.286, gain 0.861 (N-334) — but placeholder ≠ final take and P063 Hadi variant must stay unplaced. Accept: grep shows zero `UNKNOWN_PLACED_CLIP`, zero src-null voice assets, zero `do_not_key` in B073–B076; every beat has placed Ravi clip + measured cues; player check by checker ≠ owner before PASS.

Gaps: authoritative clock ruling (items 1+3), B069/B070 archive ruling (item 2), final non-placeholder Ravi takes, measured onsets, player verification, plan_ready=no. Never self-reviewed; reviewer ravi pending-review.

STATS: `N-424,B066-B076,DOC,17:33,17:36,3,3,3,0,0,0,1,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
