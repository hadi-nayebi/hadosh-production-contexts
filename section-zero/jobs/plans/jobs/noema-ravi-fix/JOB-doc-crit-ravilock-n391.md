---
id: N-391
row: DOC-CRIT-RAVILOCK
beat: B011-B109
family: DOC
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:29 EST"
attempts: 1
report: JOB-doc-crit-ravilock-n391.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 3}
start: "17:29"
end: "17:32"
branch: muse/sz-jobs
json_writes: 0
plan_ready: no
---

# N-391 DOC critique of N-385 Ravi-lock proposal (read-only, no code run)

Target: `JOB-doc-ravi-lock-n385.md` (itself from N-378 hazard inventory, pending-review). Verdict: direction right (fail-closed, zero tolerance), but as written it is not yet integrable — 3 load-bearing defects, 0 duplicates:

1. **Claim 1's fail mode is underspecified and its acceptance proves too little.** "Throws (silence + visible error)" at pick time in the player turns one missing Ravi take into a broken film for the viewer, and N-385 never scopes the throw to narration beats only — music-only/no-narration beats and placeholder beats (its own claim 2 lists B108/B109 Ravi placeholder only) would either trip the lock or need exemptions it doesn't define. Fail-closed belongs at build/compile validation, with runtime throw only as backstop. Worse, acceptance = "Ravi posts live commit + root excerpt showing `order=["ravi"]` strict" proves config text, not behaviour: a strict root excerpt is compatible with a player that ignores `strict`, caches an old bundle, or resolves `voices.ravi` to a mislabelled file. Acceptance must be a negative test on the live tree: remove/rename one Ravi take in a scratch copy and show hard FAIL naming the beat, plus the positive 0/0 count — excerpt alone is the same paper-pass pattern that let 21/41 non-Ravi ship under fallback-by-design.
2. **Claim 2 nulls the data instead of locking the mode, and its "reversible" claim is false as specified.** Writing `hadi:null, previous:null` into the one authoritative copy for B001–B109 destroys the Hadi-mode comparison the Ravi-only cut exists to be compared against; "reversible only by explicit non-Ravi-only mode" is empty if the takes' pointers were overwritten — reversal then means archaeology across stale copies, exactly the authoritative-copy mess N-378 flagged. Lock selection, not data: keep variant pointers, make `ravi` mode unable to select them (claim 1's order), and let other modes remain explicit. Claim 2 is also unactionable until its own precondition lands: it says "Ravi names authoritative JSON copy/clock per beat, then…" — until Ravi does, nobody can apply or verify the dict, so this claim closes no gap and should be sequenced as blocked-on-Ravi, not presented as a parallel proposal step.
3. **Claim 3's gate is circular on identity and unloggable on the listen.** A validator "counts every narration clip's resolved voice identity" — resolved from what? If from filename/key (`ravi-b0xx`, `voices.ravi`), it certifies labels, not voices; a Hadi take renamed `ravi-b015` passes 0/0, and "unknown=0" is undefined (unknown to the filename scheme?). Identity needs at least one content check independent of naming (e.g. Ravi-confirmed take manifest with hashes from generation, spot-checked by ear per beat), or the gate must honestly state it verifies labelling only. Likewise "Hadi listen start-to-end is final gate" has no artifact: no per-beat timestamp/clip log, so a later dispute (B015 wording already flagged) cannot be re-checked without re-listening to everything. Require a signed clip log (beat, resolved file, hash, heard-Ravi yes/no) as the listen's output; without it plan_ready stays no — which N-385 correctly carries, but then its gate as written can never flip it to yes.

Net: keep zero-tolerance and root strictness; fix fail-scope + negative-test acceptance, lock mode not data, sequence claim 2 behind Ravi naming the authoritative copy, and make identity content-based with a listen log. Never self-reviewed; reviewer ravi pending-review.

STATS: `N-391,DOC-CRIT-RAVILOCK,DOC,17:29,17:32,3,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
