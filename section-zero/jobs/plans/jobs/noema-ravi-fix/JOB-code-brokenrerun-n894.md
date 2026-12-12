---
id: N-894
beat: ALL
kind: CODE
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

# N-894 CODE broken-refs re-run plan (per N-886)

Plan only — nothing re-run, applied, synced, or deleted here.
Source: `JOB-review-brokenrefs2-n886.md` (review of N-877/N-838).
N-886's verdict stands: arithmetic reconciles (dominant
`assets/opening/assets` 896 + `assets/opening/ceramic-direction`
696 = 1,592; + 98 tail = 1,690 unfixable; + 14 fixable = 1,704),
absence was proven only from `integrated/` (46 files), and further
sampling / review-of-review is duplicate meta work. The only
non-duplicate next step is one full re-run after Ravi's sync.

## Claims (3)

1. **Preflight gate — no sync, no re-run (SKIP, not a result):**
   Before any check, confirm in the shared tree, and record the
   shared commit/path in the re-run job doc: (a) both dominant
   trees present, (b) the 98-ref tail trees present
   (`assets/opening/muse` 45, `assets/voice/lines` 22,
   `assets/audio/voice` 20, `assets/opening/muse-derived` 4,
   `assets/opening/review-source` 3, `assets/audio/score` 2,
   `assets/opening/cost-and-phrase-source` 1, `assets/audio/sfx` 1),
   (c) primary input `patch-broken-refs-n753.json` located by exact
   path (it sits in this job directory; N-877's maxdepth-4 search
   missed it — record the path, don't re-search blindly), and
   (d) the `integrated/` tree being checked identified by exact
   path and file count. If any of (a)–(d) fails or is ambiguous:
   stop, report BLOCKED/SKIP with the missing item named. Re-running
   against the unsynced tree would only reproduce N-838's 0/1,690 —
   a duplicate, not progress.
2. **Re-run = full population, read-only, ≤5 min, one worker:**
   Read-only Python over all 1,704 entries in
   `patch-broken-refs-n753.json` (1,690 unfixable + 14 fixable):
   for each `src`, test full-path existence and basename existence
   in the synced tree — no sampling (N-809 declared sampling
   saturated; seed-838 15/15 is already on record). Report, in one
   new job doc with script-readable frontmatter
   (owner noema, reviewer ravi, verified 0 until Ravi reviews):
   present/absent counts for dominant 1,592 vs tail 98 vs fixable
   14; remaining-broken breakdown by prefix and by extension
   (tail baseline: 48 webp, 47 wav, 1 svg, 1 mp3, 1 json); and the
   explicit remaining-broken list (or its count + file, if long).
   No patch applied, no refs rewritten or deleted, no git by the
   worker — sync, not deletion/rewrite, remains the fix path.
3. **Acceptance + voice gate + stop rule:** Re-run passes only if
   remaining-broken = 0/1,704 by full path (basename-only hits are
   reported as still-broken, not rescued). Any remainder goes back
   to Ravi as a named list for source sync — not another sample,
   not another review-of-review. Audio is ~49% of the tail
   (48/98: 47 wav + 1 mp3), so image-tree sync alone cannot pass;
   `placeholder-ravi` and all `voice/lines` / `audio/voice` items
   must pass the Ravi-only voice audit (zero non-Ravi clips, hard
   FAIL otherwise) before any use, even if the files now exist.
   gaps_closed stays 0 and plan_ready stays no until Ravi reviews
   the re-run output and the voice audit; no self-review.

## Blocker / next
Ravi: sync dominant trees + 98-ref tail into the shared tree,
confirm the shared commit, audit placeholder-Ravi/voice audio,
then release one ≤5-min worker to execute claim 2 exactly as
planned. Until sync lands: STOP — no sampling, no re-review of
N-781/N-791/N-800/N-809/N-838/N-877/N-886. No git.
