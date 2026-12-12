---
id: N-877
beat: ALL
kind: REVIEW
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

# N-877 REVIEW broken-refs N-838

Reviewed: `JOB-code-broken-n838.md` (98-ref tail after dominant
`assets/opening/assets` 896 + `assets/opening/ceramic-direction` 696).
Internal-consistency review only; primary `patch-broken-refs-n753.json`
was not located under `~/workspace/section-zero` (maxdepth-4 search),
so no independent re-run — verified stays 0, reviewer: ravi.

## Claims (3)

1. **Arithmetic reconciles, no internal contradiction:** prefix split
   45+22+20+4+3+2+1+1=98; extensions 48+47+1+1+1=98; audio 47 wav +
   1 mp3 = 48/98; muse+muse-derived = 49; 1,592+98=1,690 and
   1,690+14 fixable=1,704. Seed-838 sample lists exactly 15 items,
   consistent with 15/15 absent. Nothing found wrong.
2. **Scope is correctly bounded, not overclaimed:** full-population
   path+basename check on all 98 (stronger than the prior saturated
   samples N-791/N-800/N-809) proves absence only from `integrated/`
   (46 files), and the job says exactly that ("unfixable-from-
   integrated"). It does not prove absence from Ravi/shared source —
   hence sync, not deletion/rewrite, is the right next step. Correctly
   flags placeholder-Ravi audio in tail for Ravi-only voice audit
   before any use; syncing it blind would risk the zero-non-Ravi rule.
3. **No progress claimed, correctly:** gaps_closed 0, plan_ready no,
   duplicates 0 (tail analysis is new vs. prior image-tree samples;
   ~49% audio tail is the load-bearing new fact — image-tree sync
   alone leaves all 98 broken). Further sampling would be duplicate
   work; stop until Ravi syncs dominant trees + 98 tail and reviews
   N-781/N-791/N-800/N-809/N-838.

## Blocker / next
Ravi: sync source trees + 98-ref tail (incl. voice/lines,
placeholder-ravi — audit voices first), then re-run broken-refs
check against synced tree. No apply, no self-review. No git.
