---
id: N-400
row: DOC-RAVILOCK-V2
beat: B011-B109
family: DOC
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:33 EST"
attempts: 1
report: JOB-doc-ravilock-v2-n400.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 3}
start: "17:30"
end: "17:33"
branch: muse/sz-jobs
json_writes: 0
plan_ready: no
---

# N-400 DOC amended Ravi-lock v2 fixing N-391 critique of N-385 (read-only, no code run)

Amends `JOB-doc-ravi-lock-n385.md` per `JOB-doc-crit-ravilock-n391.md` (both pending-review). Unchanged: RAVI ONLY = zero Hadi clone, zero any other voice; one non-Ravi/unknown narration clip = hard FAIL, never rough/conditional pass; per Ravi r-013 player/`audio.js` is Ravi's — Noema proposes, Ravi integrates or rejects with exact blocker in HQ. Max 3 claims, 0 duplicates:

1. **Fail-closed at build/compile, scoped to narration beats; runtime throw is backstop only; acceptance is a negative test, not an excerpt.** Authoritative root `voice_modes.modes.ravi.order=["ravi"]`, `strict=true`. Build/compile validation hard-FAILs, naming beat/clip, if any beat declared as narration lacks `voices.ravi` or resolves non-Ravi/unknown; music-only/no-narration beats are out of scope and must be declared as such (undeclared = narration = in scope, no silent exemption), and placeholder beats (e.g. B108/B109 Ravi placeholder only, per N-385) must carry an explicit placeholder flag that still requires a Ravi-resolved clip — placeholder is never a pass. Runtime pick throwing (silence + visible error, never fallback) remains only as backstop if an unvalidated bundle reaches the player. Acceptance supersedes N-385's excerpt: on the live tree, (a) positive count non-Ravi=0 AND unknown=0, AND (b) negative test in a scratch copy — remove/rename one Ravi take, show hard FAIL naming that beat (proves `strict` is enforced, not ignored/cached/mislabelled), then restore. Root excerpt/commit alone = paper pass, not acceptance.
2. **Lock selection/mode, never null the data; sequenced blocked-on-Ravi.** Supersedes N-385 claim 2's `hadi:null, previous:null` overwrite: variant pointers (`voices.hadi`/`previous` takes, incl. those inventoried in N-378) stay intact in the authoritative copy so the Hadi-mode comparison remains genuinely reversible; `ravi` mode is made unable to select them by claim 1's `order=["ravi"]` + strict validation, and any non-Ravi-only mode must be explicit, never a fallback. Prose `voice_mode` remains banned as selection. Sequencing: this claim is BLOCKED until Ravi names the authoritative JSON copy/clock per beat (N-384/N-398 ruling); until then it is not a parallel actionable step, closes no gap, and no beat is cleared or edited against a guessed copy.
3. **Identity is content-based, and the listen produces a signed clip log.** Supersedes label-only counting: validator resolves each narration clip against a Ravi-confirmed take manifest (beat, resolved file, content hash from generation); PASS iff every clip's hash matches its manifest Ravi take AND non-Ravi=0 AND unknown=0 (unknown = no manifest entry or hash mismatch — a Hadi take renamed `ravi-b015` FAILs). If no manifest exists yet, the gate must state it verifies labelling only and cannot PASS. Hadi's start-to-end RAVI ONLY listen remains final gate, but its output is a signed per-beat clip log (beat, timestamp, resolved file, hash, heard-Ravi yes/no, incl. B015 `ravi-b015` wording) so any later dispute is re-checkable per clip without re-listening to everything. Until manifest gate + negative test + signed listen log all pass on the integrated live tree: plan_ready=no, gaps_closed=0, json_writes=0 by Noema.

Never self-reviewed; reviewer ravi pending-review.

STATS: `N-400,DOC-RAVILOCK-V2,DOC,17:30,17:33,3,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
