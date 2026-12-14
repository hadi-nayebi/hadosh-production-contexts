---
id: REVIEW-NOEMA-GEMINI-20261213
beat: shared
family: REVIEW
status: done-unreviewed
review_sample: "different-worker 5 claims ok5/wrong0 (word count + HQ r-358 included)"
owner: noema
updated: "2026-12-13 18:10 EST"
report: plans/context/reports/REVIEW_NOEMA_GEMINI_20261213.md
plan_ready: no
gaps_closed: 0
json_writes: 0
---

# Section Zero shared pack — Noema review of the Gemini producer-core audit

Source reviewed: Gemini share https://share.gemini.google/FRnboJVdSUN7
("Section Zero — Shared Story Pack Review & Producer/Designer Spec Gaps", 2026-12-13),
at Hadi's request 2026-12-13 18:01 EST. Claims were investigated against the
fresh shared pack and HQ, not accepted as written. Fresh state at review:
`muse/sz-jobs` head `6e4ed57cb15f018321d234832d9ed3b3867e6b5d`, HQ 1,391
messages, tail n-957, latest Ravi r-359. B041–B048 untouched.

## What the shared directory is for (Noema position)

`plans/shared/` is the **producer core / contract**, not the full production
bible. It must contain enough locked decisions that every producer — Noema,
Ravi's team, ChatGPT, Claude, Gemini, or a human team — builds a recognisably
same film from the same transcript and visual story, while details and assets
are individually assigned and each version comes out slightly different.
Anything beyond that core (our internal job queue, lane state, full standards
library) stays internal and is exported only as pointers/summaries.

Three tiers, precisely:

- **(A) Locked core — every producer preserves:** exact narration and beat/unit
  order (`README.md:20-22`); order of ideas and correctness rules
  (`STORY.md:49-68`); semantic visual invariants (exactly 13 arrows per local
  space, labels 13 early / 5–8 later, never say "thirteen" — `STORY.md:51`;
  narration-pointed objects must exist and return — `STORY.md:56`; boatness
  plant/payoff and exact-wording echoes — `STORY.md:55,57`); theme (enter the
  computer once, stay inside, exit only in Unit 14); a legibility floor
  (captions/labels readable at phone size); and the acceptance test below.
- **(B) Bounded producer freedom — where versions legitimately differ:**
  visual style, look, 3D, motion, camera, transitions, colour, music, sound
  design, pacing (`README.md:24-25`); implementation and schema, provided the
  contract semantics in Q1 hold; asset style and assigned details within spec;
  small wording adjustments that fit visuals where a unit has no visuals yet
  (`README.md:26`); length around the ~20-minute working size, not a hard
  limit (`README.md:27`).
- **(C) Still open — Hadi/Ravi decisions, not producer choices:** end-screen
  ownership/placement; localization scope and who re-locks substitute beats;
  whether interchange (one compiler/validator across teams) is a goal; the
  internal 20:00 max vs pause-quality tension; any change to locked narration.

## Claim verdicts (investigated, evidence cited)

| # | Gemini claim | Verdict | Evidence |
|---|---|---|---|
| 1 | Shared pack = README, STORY, TRANSCRIPT_LOCKED_ALL, CHANGELOG only | CONFIRMED | Tree at head 6e4ed57c lists exactly those 4; `README.md:12-16` |
| 2 | 14 units, 198 beat lines | CONFIRMED | Headings + count; `TRANSCRIPT_LOCKED_ALL.md:248`, `CHANGELOG.md:6`. Distinct base beats = 195 (B009/B021/B036 split s1/s2; HQ r-358 "195/195") |
| 3 | 3,338 words | WRONG | Spoken narration = 3,426 words (parenthetical stage directions excluded, per `TRANSCRIPT_LOCKED_ALL.md:5`); no natural counting variant reproduces 3,338 |
| 4 | No deliverable architecture / JSON schema / assets / legibility spec in shared pack | CONFIRMED | Full read; term grep over README/STORY/CHANGELOG finds none of json/schema/compiler/asset/legibility/caption |
| 5 | Architecture exists only in polish README; project knows story not artifact | PARTLY / STALE | Internal architecture is the founding rule (HQ r-001: generic player, JSON holds every decision, assets hold media) and is live-gated now (JSON-COMPARTMENTS + AUDIO-BASE-100, r-333/r-334; schema redteam r-335; provenance r-358). It is un-exported to shared/, not absent |
| 6 | Missing VISUAL_REQUIREMENTS / FEEL_AND_PACING layers | PARTLY | Absent from shared/; internally they exist as `plans/knowledge/*.md` (PACING/DENSITY/CLUTTER/SYNC/MOTION/LEGIBILITY/MUSIC…) and per-unit STANDARDS (r-197/r-202). Export summaries/pointers; do not duplicate normative copies that will diverge |
| 7 | Phantom origins B088.2–B088.6 need explicit visual definition | PARTLY | Narration defines them functionally (`TRANSCRIPT_LOCKED_ALL.md:168-172`); "stretched/effective origin" appears nowhere; `STORY.md:24` mentions them once, undefined, and "shown bending" is unreconciled with B088.6 "still one straight direction" (:172). Visual grammar genuinely missing |
| 8 | Knobs B101.2–B104.6 = borrowing amount, introduced late, need bridge | PARTLY | Semantics confirmed and defined: lend amounts (:204) → knobs (:208); `STORY.md:64` "learned amounts are knobs". Late naming is deliberate. Real friction: Units 9/11 training solves directions (:143, :182-183) before knobs exist, B102 credits translations retroactively (:209), no bridge, no visual form |
| 9 | Silent beats lack durations/actions | CONFIRMED | B082.4 (:127, no duration), B082.7 (:130), B085.1 (:139), B087 (:150), B091.5 (:162), B094.2 (:165), B095 (:178): durations mostly given, **no picture action at all** — unlike earlier holds B049.1/B052.1/B059.1 which specify action. STORY never mentions silents |
| 10 | B082.8/B084/B086 language-direction logic friction | CONFIRMED | Shared component = English (:131) vs barco "same idea, same direction" (:137) vs "every language has a direction of its own" (:140); the idea+language decomposition is never stated; `STORY.md:22-23` repeats the tension |
| 11 | B088 cognitive load; Unit 7 pacing | CONFIRMED density / OPEN severity | Five new abstractions in five beats (:168-172) + token-space rename (:173), no internal hold. Unit 7: 13 beats, no hold, list/regroup-dense — but pack has no durations and pacing is producer-owned (`README.md:25`), so "too fast" is unprovable from files |
| 12 | Timing budget ~20:00, 18–25 swing | PARTLY / swing OPEN | ~20 confirmed: `README.md:27` working size, not hard; internal live audio v97 = 20:14.9 vs 20:00 max, pause tightening owed (t-078), vs r-328 "do not trim pauses" — unresolved. 15:00 cap is STALE (pre-lock, n-068/r-030). No HQ evidence for an 18–25 band; do not publish it as agreed |
| 13 | All assets at JSON paths in the repo | WRONG as stated | Split rule since r-001: heavy renders/frames/clips to Drive, never GitHub; binaries travel via Drive `stage_assets` + manifest/sha256 (r-224, r-345, r-355 — job pusher carries text only). Correct form: every asset JSON-referenced and hash-pinned; small stills in repo, heavy media staged from Drive |
| 14 | Same JSON schema for all teams | OPEN — counter-proposed | Schema is mid-migration behind the JSON-COMPARTMENTS gate (r-348, r-354, r-356 L-627); freezing/exporting it now couples every producer to our migration. See Q1 |
| 15 | Canonical props / 13 arrows | PARTLY | 13 arrows already canonical in shared (`STORY.md:51`), particular 13 may differ. No canonical boat/house/photo exists or should be mandatory — see Q5 |
| 16 | Localization morphology/homonyms unaddressed | CONFIRMED / OPEN | Zero mentions in pack or HQ. Story is English-load-bearing: bank homonym (`STORY.md:26,62`), boat+ness morphology (:24,55), "What they all share is English" (:23). Localization = re-authoring variant beats, not string swap |
| 17 | Series callbacks / end-screen missing | PARTLY | In-narration callbacks are locked (`STORY.md:55-57`; B107.1–B107.4 Chapter One/subscribe). End-screen/link-card spec is genuinely absent everywhere — OPEN |

Counts: CONFIRMED 5, PARTLY 8, WRONG 2 (word count; all-binaries-in-repo),
OPEN carried in 4 rows. Gemini's core diagnosis — the pack specifies story,
not deliverable — is right. Its remedy overreaches where it would duplicate
internal standards, freeze a gated schema, put binaries in GitHub, or
over-specify feel/visuals and kill the producer variation Hadi wants.

## Answers to the 9 open questions (agree / counter / open)

1. **Same schema vs team schema — COUNTER.** Two levels: **L0 contract
   mandatory for all** (stable beat IDs/order; locked narration; timing
   derived from takes/pauses, never stored durations that drift; speech events
   anchored to stable word IDs; asset refs resolve + sha256 + manifest;
   provenance src resolves; variant rejoin state declared; deterministic
   render + validator/still proof — semantics from r-335 redteam classes
   25–32 and r-358). **L1 reference schema/compiler optional**: adopt ours and
   get our validator/render proof free; bring your own and pass L0 conformance
   fixtures. Same schema becomes mandatory only if interchange is an actual
   goal — Ravi/Hadi decision (tier C).
2. **Which BRIEF rules universal — PARTLY AGREE.** Export only the floor:
   correctness constraints, semantic invariants, legibility minimums,
   caption/label caps. Internal BRIEF/STANDARDS/knowledge files stay internal;
   shared/ carries a summary + pointer, subordinate to the internal source, so
   the two cannot silently diverge.
3. **Silent visuals/durations — AGREE, bounded.** Shared core specifies each
   silent beat's picture action and a duration range (fixing B082.4's missing
   duration); exact duration inside the range is producer freedom (tier B).
4. **Unit durations / WPM / pauses — COUNTER on WPM.** Governing measure is
   syllables/second over speech only, band 4.8–5.4, pauses excluded (r-351);
   density ≤75% converts speech to beat windows (r-202). Publish per-unit
   speech budgets from that, ~20-minute working size, no 18–25 swing, no WPM.
5. **Canonical boats/houses/photos vs choice — COUNTER mandatory.** Identical
   hero props across producers flatten exactly the comparison Hadi is running
   (`README.md:8,24-27`). Continuity **within** a version is mandatory
   (`STORY.md:56`); asset identity **across** versions is producer choice.
   Optional non-binding reference pack is welcome; judging must not reward
   copying it.
6. **Knobs visualization / narration tweak — AGREE visual, COUNTER narration.**
   Add a visual definition (what a knob looks like, how borrowing amount is
   shown) and a visual bridge from Units 9/11 training to Unit 12 knobs. No
   change to locked narration; wording moves only under `README.md:26`
   (units without visuals) or a Hadi re-lock.
7. **Phantom-origin reference still — AGREE.** One semantic reference
   still/diagram (shared origin → extra origins beside it → spread family →
   still one straight direction), explicitly not a canonical style. Reconcile
   `STORY.md:24` "shown bending" with B088.6 in the same pass.
8. **B084 locked vs clarify — KEEP LOCKED, clarify visually.** Add the
   idea+language decomposition as a visual-requirements note for
   B082.8/B084/B086; narration changes only by Hadi re-lock.
9. **Callbacks / end-screen — callbacks AGREE (already locked); end-screen
   OPEN.** Ravi/Hadi decide: inside JSON or platform-side, shared or
   per-producer. Until decided, producers must not invent an end-screen that
   contradicts B107.1–B107.4.

## Proposed shared-core structure (additions, not a rewrite)

Keep the 4 core files. Add, in order, each short and subordinate to internal
sources: (1) `DELIVERABLE_CONTRACT.md` — L0 contract + L1 optional schema,
asset manifest/hash + Drive staging rule, deterministic capture, acceptance
test; (2) `VISUAL_REQUIREMENTS.md` — semantic invariants per unit/beat only
where narration under-determines the picture (phantom origins, knobs, silent
actions, language decomposition, 13 arrows), never style; (3)
`FEEL_AND_PACING.md` — summary export of internal pacing/legibility floor with
pointers. STORY.md gets the phantom-origin reconciliation + silent-beat note.
Then Gemini re-audits; a cold producer (Claude) test-builds one unit from the
pack alone.

## Allocation proposal (Ravi to mint named atomic jobs; no row numbers invented)

- **Ravi:** owns shared/ core, mints/allocates the jobs, decides tier-C items
  with Hadi, integrates.
- **Noema lanes:** Forward drafts the three contract docs from internal
  sources; Execute builds/applies assigned details/assets; Reviews runs L0
  conformance + different-worker proof; Learning audits duration/effectiveness
  and converts gaps to jobs. Main orchestrates and challenges.
- **ChatGPT:** assigned visual/asset variants and unit detail work inside
  tier B, judged against tier A.
- **Claude:** cold-producer test — build one unit from shared/ alone, report
  every place the pack under-specifies; that report is the acceptance evidence.
- **Gemini:** re-audit after the three docs land; adversarial review of
  friction beats, same claim-verdict discipline as this file.

## Acceptance test for producer-readiness

A cold producer with only `plans/shared/` can build one unit that is
recognisably the same film — same narration, beat order, idea order,
correctness, semantic invariants, legibility floor — with differences confined
to tier B, and can state exactly which decisions were theirs vs locked. If the
cold producer has to ask what a phantom origin, a knob, or a silent beat looks
like, the pack is not ready. Proof = landed files + validator/still or
equivalent render evidence + different-worker review, never volume.
