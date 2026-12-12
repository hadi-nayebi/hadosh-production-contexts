---
id: N-639
beat: ALL
kind: DOC
status: done-unreviewed
owner: noema
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
gaps_closed: 0
duplicates: 0
updated: "2026-12-11 18:13 EST"
branch: muse/sz-jobs
---
# N-639 DOC audit: voice-swap hazards census

Read-only grep of `JOB*.md` in ravi-fix/ only (537 files); NEVER ran project code. ARC-tag: Ravi-only zero rule (zero Hadi clone, zero any other voice; one non-Ravi/unknown clip = hard FAIL, never conditional). Mention counts are hazard surface, not proof of a live defect; this census cannot PASS Ravi-only. Never self-review; reviewer ravi pending-review.

## CLAIMS (3, 0 duplicates)
1. **Hazard surface grew with corpus, not cleared.** Corpus 537 JOBs (vs 276 at N-378 hazard inventory): `voice` 353 files/773 lines, `Ravi-only` 157/244, `non-Ravi` 80/107, Hadi-clone/clone-voice 42/54, `fallback` 56/64, literal `voice-swap|swap-voice` only 23/25, `narration` 317/498, `.wav` 167/217, `voice[0-9]` 122/157. Searching only "swap" would miss ~93% of voice-mentioning files; census must key on identity/fallback/placeholder terms, not swap wording.
2. **Dominant hazard classes are placeholder + unproven identity, not named swaps.** Ranked files/lines: `placeholder` 90/111 (Ravi placeholder 71/90), unproven/unheard/identity-unproven 68/82, `voices.hadi|hadi:null|hadi variant` 56/74, `previous` variant 43/51, `unknown` 34/47, safe lock `voices:{hadi:null` only 24/27, fallback order `[ravi,hadi,previous]` 13/15, mislabel 10/11, Chatterbox (non-Ravi primary) 9/9. A placed `ravi-b0xx`/placeholder name is not identity proof; until each clip is proven Ravi and `hadi:null`+strict `order=[ravi]` in the authoritative copy, swap-in remains selectable wherever a non-strict copy rules.
3. **Swap side-effects are under-specified where swaps are named.** Of the 23 literal voice-swap files, 15 also mention placeholder, 9 pulse/retime, 5 unknown/unproven. Corpus-wide: pulse-retime/stale-pulse 12/13, exact/locked wording 13/16, slot/length-matched only 3/3. Acceptance per swapped clip (for Ravi verify, not claimed here): exact current wording, slot duration, pulse/word-cue retime measured on new wav (never carried over), `voices.ravi` present + `voices.hadi=null`, strict fail-closed root, clip-by-clip identity listen; any unknown/non-Ravi = hard FAIL. Live authoritative copy + player identity remain Ravi's check.

gaps_closed=0, duplicates=0, plan_ready=no, json_writes=0, effective=pending-review.

STATS: `N-639,ALL,DOC,18:12,18:13,1,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y`
