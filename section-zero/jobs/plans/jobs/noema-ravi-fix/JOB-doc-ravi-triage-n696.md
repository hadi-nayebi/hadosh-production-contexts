---
id: N-696
beat: ALL
kind: DOC
owner: noema
reviewer: ravi
status: done-unreviewed
plan_ready: no
gaps_closed: 0
duplicates: 0
json_writes: 0
effective: pending-review
updated: "2026-12-11 18:26 EST"
branch: muse/sz-jobs
---
# N-696 DOC Top-10 Ravi review triage by hard-fail severity

Read-only grep of `JOB*.md` in ravi-fix/ only (601 files at snapshot; 557
`status: done-unreviewed`, 0 frontmatter `plan_ready: yes`, 354
`plan_ready: no`); no project code run, no STATS edit, never self-review.
Ranking rule: placed non-Ravi voice / empty picture first, then selector
hazards that can silently replay clone, then blockers that make any PASS
claim unverifiable, then content/Hadi-taste, then queue meta. Severity =
damage if shipped as-is, not ease of fixing.

## CLAIMS (max 3, 0 duplicates)
1. **Ranks 1-5 are one Ravi-only gate, not five independent reviews.**
   B036-B045 placed Hadi-clone + empty shells (`JOB-doc-b036-045-n678.md`),
   non-strict root fallback (`JOB-doc-root-fallback-n681.md`), remaining
   section-(a) beats B002/B010/B073/B075 and section-(b) hazards
   B013/B014/B074/B077 (`JOB-doc-hardfail2-n691.md`) all verdict the same
   binary: one non-Ravi clip = hard FAIL. Reviewing any one in isolation
   and passing it would still leave RAVI ONLY false; Ravi should rule the
   register + strict selector once (N-691 claim 3 schema, N-681 claim 3
   evidence sequence), then audit clips against it.
2. **Ranks 6-7 block verification of ranks 1-5, so they outrank visible
   content defects.** Unsigned authoritative copy/clock per range
   (`JOB-doc-integration-order-n690.md` claim 1) and unwired
   captions/B015 token layer mean even a correct fragment cannot be proven
   to be the live fragment at the live time. B033 hole and B024 yacht
   (ranks 8-9) are real player defects, but fixing them before the
   authoritative-copy ruling risks fixing a stale copy — the stale-base
   rejection class N-690 cites.
3. **Rank 10 is the throughput failure that keeps 1-9 unreviewed, and
   this packet is evidence of it.** 557/601 done-unreviewed, 0
   plan_ready:yes; N-694 (`JOB-doc-stop-rule-n694.md`) stop trigger
   (≥20 pending DOC, last 10 DOC closed 0 gaps) was already met before
   N-696 was spawned. Triage only helps if Ravi reviews in this order
   and signs reviewer fields; another DOC packet after this one without
   ≥10 Ravi clearances repeats the decay N-694 names.

## TOP-10 TRIAGE (Ravi review order)
| # | Item | Severity / why | Cite | Ravi action |
|---|---|---|---|---|
| 1 | B036-B045 empty shells, 10/10 Hadi-clone | Hard FAIL as written, 10 beats, no picture | `JOB-doc-b036-045-n678.md`; `JOB-doc-hardfail2-n691.md` | Confirm live fragments/root; placed Ravi clips or cut/hold beats |
| 2 | Root fallback non-strict on live evidence `[ravi,hadi,previous]`, no `strict:true` | Whole-film lock FAIL; one missing take replays clone | `JOB-doc-root-fallback-n681.md` claims 1-2 | Post live commit + 4-field root stamp; rule strict fail-closed |
| 3 | Section-(a) remainder B002, B010, B073, B075 | Hard FAIL as written, completes 14-beat register | `JOB-doc-hardfail2-n691.md` claim 1 (via N-616) | Ratify canonical register; per-beat closure artifact |
| 4 | Default-asset Hadi traps B013/B014 (Ravi alternate only; wider default pattern B012-B035) | Silent clone if selector/fallback fires | `JOB-doc-hardfail2-n691.md` claim 2; `JOB-doc-root-fallback-n681.md` claim 2 | Selector proof: root forces ravi, no fallback |
| 5 | Placeholder Ravi + P063 Hadi variant B074/B077 | Placeholder ≠ final; variant trap | `JOB-doc-hardfail2-n691.md` claim 2; `JOB-doc-ravi-rulings-n688.md` claim 3 | Final-take replacement + variant exclusion proof |
| 6 | Authoritative copy + clock origin unsigned per range | Any PASS unverifiable; stale-base risk | `JOB-doc-integration-order-n690.md` claims 1-2 | Sign range/file/clock/conversion table (step 0) |
| 7 | Captions not wired / B015 'twice' picture token missing | Accessibility + picture-token defect on frozen clock only | `JOB-doc-captions-root-n683.md`; `JOB-doc-b015-twice-n682.md` | Rule caption wiring after voice/picture freeze (N-690 step 4) |
| 8 | B033 2.7s hole, single-sourced, clock-displaced ~15.4s | Audible hole; fix misplaces without clock ruling | `JOB-doc-b033-hole-n679.md` claims 1-2 | Confirm live fragment/take + authoritative clock |
| 9 | B024 yacht misplacement (size column teaches yacht=galleon) | Teaches wrong 1D scale in player | `JOB-doc-b024-yacht-n680.md` claims 1-2 | A/B decision packet to Hadi; player-frame acceptance |
| 10 | Review queue: 557 done-unreviewed, 0 plan_ready:yes; Hadi queue Q1-Q9 unscored in one artifact | Throughput + decision routing failure; blocks all sign-off | `JOB-doc-ravi-rulings-n688.md`; `JOB-doc-stop-rule-n694.md`; `JOB-doc-hadi-decisions-n687.md` | Batch-sign by this order; route taste Q1-Q3/Q6 to Hadi, rest Ravi-cleared |

Held below top-10 (not lesser defects, later gates): ARC/13-arrow
boundaries (`JOB-doc-ravi-rulings-n688.md` claim 2), ending pick/B108c
(`JOB-doc-ending-a-cap-n684.md`, `JOB-doc-b108c-n685.md` — Hadi taste,
rank via N-687 Q1), REVIEW coverage 32/111 (`JOB-doc-beat-coverage-n693.md`).

Gaps: no live-head/player evidence in this grep, no ruling made, ranks
are proposal for Ravi to ratify/reorder. gaps_closed=0, duplicates=0,
json_writes=0, plan_ready=no, effective=pending-review, reviewer ravi.
Never self-reviewed.
