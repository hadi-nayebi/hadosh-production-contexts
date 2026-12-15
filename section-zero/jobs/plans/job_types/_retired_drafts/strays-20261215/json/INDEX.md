# JSON job types — INDEX (PROPOSAL)

Drafted by Ravi 2026-12-15 for Hadi's 00:22 ruling: each type is a fixed file here; a pending job is a copy with
instance front matter (unit / beat / scene / asset). Noema reviews this group while Ravi reviews her PDF group.
Nothing here is in use until Hadi approves the plan. Choreography (motion, pulses, camera moves, transitions) is
its own later group and is not in this one.

**14 types:** 11 atomic, 3 composite. Own minutes: [3, 4, 5, 5, 6, 6, 6, 8, 8, 8, 9, 10, 12, 15].
Minutes are targets: history has no producer minutes (review.minutes median 3, p90 7), so every instance stamps
claimed_at / done_at and the targets are revised from measured times.

| Type | Kind | Own min | Depends on | Why it exists |
|---|---|---:|---|---|
| JSON-UNIT | composite | 10 | TRANSCRIPT-LOCK | One parent per unit compartment, so the unit's audio layer has one visible state from empty file to staged. |
| JSON-BEAT | composite | 3 | JSON-UNIT | Hadi: beat jobs nest smaller jobs. One parent per beat keeps each beat's state visible and lets all beats of a unit run in parallel. |
| JSON-BEAT-SHELL | atomic | 5 | JSON-UNIT | The closed container everything in a beat anchors to. Pauses are values, never gaps in a timeline. |
| JSON-BEAT-AUDIO | atomic | 4 | JSON-BEAT-SHELL, AUD-TAKE, AUD-WORDS | Audio is the only stored time source. When a take is swapped, every visual re-times by calculation. |
| JSON-CAPTION | atomic | 5 | JSON-BEAT-AUDIO | Captions follow the words, never fixed times. Unit 7 captions were measured too fast on 10 of 13 beats, so reading speed is checked here. |
| JSON-UNIT-CHECK | atomic | 6 | JSON-BEAT, JSON-VISUAL-UNIT | Every timing is deterministically checkable, so a unit is only done at 0 findings. Done by a worker other than the maker. |
| JSON-STAGE | atomic | 6 | JSON-UNIT-CHECK | Queued is not landed. Historically many rows were 'done' while their change never reached staging. |
| JSON-ROOT-JOIN | atomic | 12 | JSON-STAGE | The whole film loads from one root holding the unit order and one include per unit, plus the video-level items (one music track, master loudness, shared assets). |
| JSON-VISUAL-UNIT | composite | 8 | PDF-FINAL100, JSON-UNIT | Pictures enter the film as JSON decisions pointing to assets, read from the approved PDF. One parent per unit keeps the visual layer's state visible. |
| JSON-SCENE-SPLIT | atomic | 9 | JSON-VISUAL-UNIT | Scene is the middle visual lens between unit (story) and beat (audio): a run of beats sharing one background and the assets/grammar that flip with it. (Depends on Hadi approving the scene layer; until then this writes the unit-level background slot.) |
| JSON-BACKGROUND | atomic | 8 | JSON-SCENE-SPLIT | The most basic visual layer, built first. The void is a decision (no background, or invisible), not an image asset (Hadi 2026-12-14 18:56). |
| JSON-ELEMENT-PLACE | atomic | 8 | JSON-SCENE-SPLIT, ASSET-REGISTER | Hadi: elements are added one per job. Placement is separate from motion, so the picture can be checked before choreography. |
| JSON-CARRY | atomic | 6 | JSON-ELEMENT-PLACE | Visuals carry from unit to unit. 23% of historical carry work needed redoing, so the contract is its own checked job. |
| JSON-SCHEMA-MIGRATE | atomic | 15 | HADI-SCHEMA-APPROVAL | Schema changes (for example wrapping beats into scenes) must not change the film. 64% of historical migration first passes failed, so the identity proof is part of the job, not a later review. |

## Information flow
locked transcript → (audio group: AUD-TAKE, AUD-WORDS) → **audio fill**: JSON-UNIT → JSON-BEAT ×n → check → stage → root
approved PDF (PDF-FINAL100) + registered assets (ASSET-REGISTER) → **visual fill**: JSON-VISUAL-UNIT → scenes → backgrounds + elements → carry → check → stage
→ choreography group (later).

## Dependency order for one unit

### A. Audio fill (starts as soon as the transcript is locked and takes exist; placeholder takes of the right length are enough)
1. JSON-UNIT opens (10 own; creates the empty unit file)
2. For every beat, in parallel: JSON-BEAT (3) → JSON-BEAT-SHELL (5) → JSON-BEAT-AUDIO (4, needs AUD-TAKE + AUD-WORDS) → JSON-CAPTION (5)
3. JSON-UNIT-CHECK (6, different worker)
4. JSON-STAGE (6)
5. JSON-ROOT-JOIN (12) when the unit is new to the root; otherwise the include already exists
6. JSON-UNIT closes

Wall clock ≈ 5 (open) + 14 (beats in parallel) + 6 + 6 + 5 (close) ≈ **36 min** (+12 when the root changes).

### B. Visual fill (starts when the unit's PDF is 100% approved)
1. JSON-VISUAL-UNIT opens (8)
2. JSON-SCENE-SPLIT (9)
3. In parallel: JSON-BACKGROUND per scene (8) · JSON-ELEMENT-PLACE per element (8, each waits for its ASSET-REGISTER; the void needs no asset)
4. JSON-CARRY (6)
5. JSON-UNIT-CHECK (6) → JSON-STAGE (6)
6. JSON-VISUAL-UNIT closes

Wall clock ≈ 6 + 9 + 8 + 6 + 6 + 6 + 2 ≈ **43 min**, excluding waits for assets.

### C. Schema change (only after Hadi approves a schema change, e.g. the scene layer)
JSON-SCHEMA-MIGRATE (15) per unit, all 14 in parallel → JSON-UNIT-CHECK → JSON-STAGE → JSON-ROOT-JOIN.

## What changed from catalog v2 groups 5 and 6
- UNIT-BUILD → JSON-UNIT (now also creates the empty unit file); BEAT-BUILD → JSON-BEAT.
- REV-CHECK-ALL inside the unit becomes JSON-UNIT-CHECK (shared by audio and visual fills); new JSON-STAGE because queued is not landed.
- VIS-ASSET-INGEST folded into JSON-ELEMENT-PLACE step 1 (the pointer is added at first use).
- New composite JSON-VISUAL-UNIT so the visual layer has one parent per unit.
- JSON-SCHEMA-LENS (design test) and PLAYER-CONTRACT (compiler feature) stay outside this production group: they are design/system jobs, not per-unit instances.

## Open questions
1. Scene layer: JSON-SCENE-SPLIT assumes Hadi approves video → unit → scene → beat. Without it, the split writes only the unit-level background.
2. Caption reading-speed standard: no written chars-per-second limit exists yet; JSON-CAPTION needs one number.
3. Lanes: production lanes are paused; `lane: dispatcher` is a placeholder until the plan assigns lanes.
4. Should JSON-SCHEMA-LENS and PLAYER-CONTRACT get their own small "system" group, or stay in JSON?
