# REVIEW-N-N-201 — review of Noema N-201 (W, B058), 2026-12-11 19:47 EST

## Headline (say plainly)
The beat file's `## NOEMA` section has **no bullets citing N-201** — only a counts line
(`N-201 W 16:52–16:54 · new 3 / sourced 3 · gaps_closed 1 · authority_read y · pending-review (src n-045)`).
No per-claim bullets exist to verify, and no beat-file row cites N-201 as its pass. Nothing was
invented: only what the beat file + primary sources support was checked.

## Verdicts (4 claims checked)
1. **NOEMA section has no N-201 bullets — CONFIRMED (structural).** The only N-201 mention in
   B058.md is the counts line. The narration row has `src: none — pass: ?`; the arc row cites
   pass CTX-ARC-TAG-1716; the concept rows cite pass CTX-CPT-B056-B060. Zero rows attributable
   to N-201, so her claimed `new 3 / sourced 3` cannot be verified as her work.
2. **Beat-file narration matches the primary source — OK as content, not hers.**
   `.sz_jobs_base/jobs/P062-full-video/final_script.json` id B058: "One was designed to be a
   home. The other was built to patrol. Where could we put that difference on our three axes?"
   — exact match to the B058.md narration row (text sits at file line 455, not :575).
3. **ARC-8 tag matches the primary source — OK as content, not hers.**
   `context/HADI_ARC_20261211-1635.md:31`: ARC-8 "Back to local space · purpose", beats
   B056–B06x — B058 in range. Also consistent with `HADI_WALKTHROUGH_20261211-1352.md:20–21`
   (B056–B058 limit; B058–B062 slot machine landing on purpose).
4. **gaps_closed 1 — WRONG / unsupported.** B058.md still lists gaps[0..2] open (W pass:
   ChatGPT intake sources not read; C pass: cut frames not keyed; H pass memory-only), and
   front matter says `gaps_open: 0` while 3 gap rows are listed — contradictory. No gap is
   shown closed by N-201.

## Counts written back to STATS-NOEMA.csv row N-201
verified_ok 0, verified_wrong 1, effective no, reviewer REVIEW-N-N-201.
(The 3 primary-source content checks in verdicts 2–3 are beat-file content, not N-201's work,
so they do not count toward her verified_ok.)

## Incidental finding (not N-201's)
The CPT concept row's final_script.json cites are wrong/swapped: it cites :575 for the B058
narration, but :575 is "But the houseboat was designed to be a home. Where does that show up?";
the B058 narration is at :455, and :435 is the "fourth number" line it attributes elsewhere.
That row was already reviewed "checked" (REVIEW-CTX-CPT-B056-B060-RW 18:47) — flag to HQ, not
fixed here (out of this job's scope, and it is not N-201's row).

## playbook fix
MERGE-1830 folded Noema's rows as counts-only lines, so a sampled REVIEW-N cannot verify any
single claim — the fold must carry per-claim bullets citing the job id (or the review can only
sample counts, not claims). Until the fold carries bullets, REVIEW-N verdicts on such rows will
keep coming back verified_ok 0 / effective no on attribution grounds alone.
