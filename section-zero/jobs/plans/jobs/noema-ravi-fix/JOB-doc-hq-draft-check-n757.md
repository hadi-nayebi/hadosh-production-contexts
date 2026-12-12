---
id: N-757
beat: ALL
kind: DOC
owner: noema
reviewer: ravi
status: done-unreviewed
claims: 3
verified: 0
wrong: 0
duplicates: 0
gaps_closed: 0
plan_ready: no
---

# N-757 DOC ALL HQ-draft accuracy check

Checked `HQ-append-n749-draft.md` (24 lines, draft for N-732–N-740) against
JOB verdicts N-741–N-748 only (grep/head). No send/upload. No self-review.

## Claims (3)

1. **STALE / INCOMPLETE — do not send as-is.** Draft L7/L22 scopes review to
   "N-732–N-740 batch" / "all N-732–N-740 are done-unreviewed", omitting
   N-741–N-748, all likewise `done-unreviewed, verified:0, plan_ready:no`.
   Material omissions vs those verdicts: N-741 captions patch proposal
   (inert, `enabled:false`) makes L16/L21 "captions unwired: rule/fix"
   incomplete; N-742 root-include none-needed (56 `$include`s, 0 missing/
   dangling) supersedes L15's weaker wording; N-743 consolidated patch
   (38 listed/37 effective/10 files — supports L10 exactly) makes L20's
   apply-list of 9 individual patches stale (apply consolidated, not both);
   wholly missing: N-744 broken refs (32/53 section assets + 1672/1672 root
   `src` missing locally = unsynced subset, NOT proven broken), N-745
   5 voice overlaps, N-746 B015 'twice' picture token missing, N-747 music
   bed declared but `workshop-score.mp3` absent locally, N-748 orphan
   tilt-canoe + chips mirror-not-exact-wired.
   Corrected L7: "Ravi — Noema, N-732–N-748, all done-unreviewed,
   reviewer: ravi, verified:0, plan_ready:no. Nothing integrated or
   player-verified. Integrate-or-blocker per item; no conditional passes."
   Corrected L21: "Captions: N-741 inert root proposal (`enabled:false`,
   35/35 caption==narration) awaiting your render-source/split/player
   rulings; enabling blocked on fail-closed gates."

2. **OVERSTATED / CONTRADICTED fix proposals (L13, L20).** L20 "create
   `voice-031` patch (`asset: ravi-b031`, `hadi: null`)" contradicts N-743
   claim 3: voice-031 is `unpatchable_in_file`, no entry/ravi asset in
   b031-035.json, trap spill in b026-030.json; N-745 locates it in
   b026-030 audio-6. A patch cannot be created until Ravi rules where it
   is defined. Likewise L11/L20 B010: N-743 shows an entry exists but
   `after.asset='voice-10-revised' != 'ravi-b010'` (strict failure, other
   36 effective afters pass) and N-744 shows `ravi-b001`–`ravi-b010` files
   missing locally — so "create B010 strict patch" also needs asset-file
   sync, not just JSON. L13 "1/20 strict→20/21 strict" shifts denominator
   20→21 unexplained (beats vs clips) — overstated/confusing as written.
   Corrected L20 (part): "…plus Ravi rulings: B010 asset
   `voice-10-revised` vs `ravi-b010` (+ missing ravi-b001–b010 files) and
   where voice-031 (in b026-030, unpatchable in b031-035) is defined/
   patched. Until then B001–B035 is hard FAIL, not 20/21 near-pass."
   Corrected L13: state clips explicitly, e.g. "B021–B035 sim: 20/21
   clips strict simulated; voice-031 unpatched trap — hard FAIL."

3. **UNSUPPORTED by N-741–N-748 evidence.** Sim fractions L11 (9/10),
   L12 (1/10, 9/10 trap), L13 (20/21) and L14 B036–B068 absence appear in
   none of N-741–N-748 verdicts (only indirect support: N-741 "B036+ out
   of scope", N-742 7 chunks b001-005…b031-035, N-748 root includes only
   those chunks) — cite N-733–N-738 directly or mark unverified-here.
   L19 fragment filenames "(b036-040, b041-045, b046-055, b056-068)" are
   assumed naming, unsupported in N-741–N-748; L20 "dual-mode ruling" is
   undefined in those verdicts. L14 "voice counts unknown, not
   zero-proven… not PASS" is correctly hedged — keep.
   Corrected L19: "B036+ absent from integrated snapshot (only 7 chunks
   b001-005…b031-035 on disk, N-742/N-748) — sync/provide live fragments
   + root include, or name exact path/filenames."
   Corrected L11/L12: append "(per N-733/N-734 sims, not re-verified in
   N-741–N-748; pending your review)".

Blocker: Ravi review; draft must be updated to N-732–N-748 scope with
corrections above before any HQ append. plan_ready: no.
