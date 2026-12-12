---
id: N-407
row: DOC-RULING-V2
beat: ALL
family: DOC
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:34 EST"
attempts: 1
report: JOB-doc-ruling-v2-n407.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 4}
start: "17:30"
end: "17:34"
branch: muse/sz-jobs
plan_ready: no
---

# N-407 DOC ruling packet v2 — N-398 amended by critiques N-390..N-397

Read-only synthesis, no code run, decides nothing. Supersedes N-398 as signable text: critiques show v1 lines unsafe/incomplete as written. Tick/sign/amend each line separately (unbundled per N-395 — clock must not stall gate/denominator); unsigned = blocked as stated. Max 3 claims, 0 duplicates. Never self-review; reviewer ravi pending-review.

## 1. RAVI SIGN — clock/authoritative copy + Ravi-only lock, amended (N-390, N-391)
- [ ] Clock: do NOT sign N-398 §1 rebase yet. First: live-root clock check (if live already frag_new, +6.547s creates the splice break), frag_new-vs-J0118 content diff beyond `voices:{hadi:null,…}`, and field-level shift list (beats/voice/cues/nodes/tracks — cf. B050 dual clock). Then rule B083–B109: (a) frag_new content rebased +6.547s onto J0118 or (b) frag_new clock canonical + B082→B083/B109-end recheck.
- [ ] Restrict +10.490s to evidenced B059, B062–B064 (B060/B061 unevidenced); state B109 precedence among its three clocks (J0118 / frag_new −6.547 / J0107 −10.49, spread 3.943s) + total runtime. Cover uncovered B065–B082, B100–B101 (incl. B076 staged shell ~10.8s off). Per-beat ruling rows only: `beat | file+hash | clock origin | conversion | anchor (clip-start vs word-onset) | tolerance | evidence | checker≠owner`; re-sign on file change; unsigned blocks only that beat. Relative anchoring valid only to voice proven on canonical clock; plan/final_script absolute times never imported.
- [ ] Ravi-only lock: root `order=["ravi"]`, `strict=true`, fail-closed at build/compile (runtime silence+error only as backstop; scope narration beats, define music/placeholder exemptions). Lock selection, not data: keep hadi/previous pointers for comparison, `ravi` mode unable to select them; prose `voice_mode` banned as selection. Sequenced behind Ravi naming authoritative copy/clock per beat.
- [ ] Gate: validator non-Ravi=0 AND unknown=0 AND strict root, where identity is content-based (Ravi-confirmed take manifest+hashes, ear spot-check), not filename/key labels; acceptance = negative test on live tree (remove/rename one Ravi take in scratch copy → hard FAIL naming beat) + positive 0/0, not root excerpt alone. Hadi listen outputs signed clip log (beat, resolved file, hash, heard-Ravi y/n). One non-Ravi/unknown = hard FAIL, no conditional pass.

## 2. HADI PICK — ending B108/B109, amended (N-397; packet recommends nothing)
- [ ] No pick from packet alone until table added: exact full wording + measured/labelled-estimate seconds + total runtime vs 15:00 cap per option (placed default-proposal, A, B, C; A/B/C plan/draft only). Or state pick happens in P096 docs. Until picked, placed JSON = default-proposal only.
- [ ] Wording ratification (incl. B108 split), picture language (threads-only vs 13-arrow local-space, sentence order visible), exit shot (source plate/move, end pose, music settle) — plus new lines: voice-mode (Ravi-only vs Hadi take; B109 Ravi placeholder, no Hadi take), caption state, end-pose acceptance check, default-if-no-pick.
- [ ] Caveat inline: "zero picture" rests on placed fragment; `muse/sz-b108-109` picture unverified. Ravi-side regardless: B108/U09 ID collision, three clocks (§1 precedence), picture unimplemented for every option — clear before PLAN/integrate.

## 3. RAVI ADOPT/REJECT — process gates + next work, amended (N-392..N-396)
- [ ] Gate split, fixed: no new `job_done` duplicating `status:` — normalise status (`done|partial|blocked|skip|pending`, `-unreviewed` until Ravi signs), report done only with gaps_closed/effective; SKIP/fake-effective never counts as done. `beat_plan_ready` computed in one beat ledger as AND across required families (each signed, wrong=0, blockers []), never hand-written per-job; ALL/? rows excluded by rule; `n/a` only after Ravi/Hadi rules retired/phantom list (B069/B070 open) + blocker vocabulary. Sequence: ruling → backfill blockers only near sign-off (`[unenumerated]` elsewhere) → STATS column after backfill reconciles. Falsifier: first 9 Ravi-signed beats; none ready ⇒ name binding blocker per beat in HQ. Delete batch-signing 237 pending-review (N-395).
- [ ] Preflight, fixed before required: Gate 0 terminal-first, disjoint sets, one verdict+reason/row (test B070/B110/B111/retired); `checked` carries base+timestamp/hash, PASS expires on base change, owner named (dispatcher vs worker), skip re-check on recorded sync/ruling id; partial_missing capped (missing primary package = skip), existing-JOB dedup gate, pilot with reject-example + SKIP-rediscovery metric. Hard checks need evidence tuples (`checked:[path@offset]`, `inherits:[node-ids]`, `anchor:{onset,measured_delta,tolerance}`), negative tests (visible frame, per-clip voice audit) over keyword/literal-`{}` greps; ≤3 claims, 0 duplicates, gaps_closed≥1 or decision-changed, reviewer≠owner. Report check-pass separately from verified/effective with oldest pending-review age.
- [ ] STATS backfill, fixed: open-ended watermark rule (every job appends own conforming 24-col row, or named single-writer), missing-set to watermark incl. post-N-371 DOC rows, acceptance "0 missing at watermark T"; per-field source precedence, source values preserved with provenance, full field diff reviewer≠owner, `?`-row counting stated. N-113: Ravi rules with both docs' reference counts (SYNC row earlier); alias/history row in csv, reference scope enumerated; composite key only with acceptance+dashboard keys rewritten same change. Next work unbundled/quantified in beats not JOBs: resolve B070 phantom-vs-sync first, located-source inventory (host+path+hash) before ranking primary sync, one named pilot beat for measurement bundle; STATS repair is precondition for trusting recounts.

Gaps: all signatures/picks OPEN; live-root clock, content diff, placed onsets, ending table, retired list, package sync unclosed. plan_ready=no, gaps_closed=0, json_writes=0.

STATS: `N-407,ALL,DOC,17:30,17:34,4,3,3,0,0,0,1,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
