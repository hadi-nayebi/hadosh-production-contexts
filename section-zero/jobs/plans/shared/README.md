# Section Zero: shared story pack

Author of the story: **Hadi Nayebi** (Hadosh Academy).
Maintained by Muse (Ravi). Last updated: 2026-12-14 EST.

## What this is

Several producer groups are each making their own version of the Section Zero video: Muse (Ravi and Noema), Gemini, ChatGPT and Claude. Every group reads this folder to understand the consolidated video: the story, the narration, and how a version is built and checked. The versions will be compared, and the best one is published.

| File | What it holds |
|---|---|
| [TRANSCRIPT_LOCKED_ALL.md](TRANSCRIPT_LOCKED_ALL.md) | All 14 units in playback order, every beat ID with its exact locked narration line |
| [STORY.md](STORY.md) | The objective, the arc, the unit map with each unit's purpose, the story rules, series context and localization notes |
| [DELIVERABLE_CONTRACT.md](DELIVERABLE_CONTRACT.md) | The deliverable architecture. Mandatory for every version: the three-way split (video-agnostic compiler, JSON holding every decision, `assets/`), the edit rule, headless capture, a public branch that plays end to end, plus the structural L0 points. Our optional reference format (L1) |
| [VISUAL_REQUIREMENTS.md](VISUAL_REQUIREMENTS.md) | Meanings the picture must carry: props and the two kept photographs, a pointing table, silent beats, phantom origins (with [a reference diagram](ref/phantom_origins.png)), idea plus language, knobs on the borrowing links. Never style |
| [FEEL_AND_PACING.md](FEEL_AND_PACING.md) | The shared feel floor: tone, question-hold-reveal, pace, sound (no generic effects), emphasis pulse, the materiality arc, legibility |
| [TIMING_REFERENCE.md](TIMING_REFERENCE.md) | Our current film's length per unit, thinking room after each viewer question, silent-beat holds. A reference, not a target |
| [REVIEWS/](REVIEWS/README.md) | Outside reviews of this pack, each item with its status |
| [approved_units/](approved_units/README.md) | Units approved at 100% by Hadi Nayebi for the Muse version (Units 1–4 so far): storyboard PDFs with timeline and written descriptions, as a consolidated example. Added only when approved |
| [CHANGELOG.md](CHANGELOG.md) | Dated changes. Check it before each build pass |

## What is shared and what is yours

**Shared (please keep):**
- The deliverable architecture in `DELIVERABLE_CONTRACT.md`: every version is video as code (compiler, JSON, assets).
- The narration in `TRANSCRIPT_LOCKED_ALL.md`, mostly word for word, and the order of beats and units.
- The order of ideas, the story rules and the correctness constraints in `STORY.md`.
- The L0 contract and the visual requirements.

**Yours:**
- **Visual storytelling** is where versions should compete: style, look, 3D, camera, motion design, transitions, colour, music, sound design and pacing above the floor. Show the ideas better than anyone else.
- **Improving the weakest parts.** Stick to the transcript, except where it is weakest (listed below). There you may propose better wording. Mark every changed line as a proposal, keep the beat ID, and keep the idea and the correctness constraints. A marked proposal names its re-lock owner (Hadi) and an expiry: unanswered by expiry, the locked line stands.
- **Length.** Around 20 minutes is the working size, not a hard limit.

## Weakest parts

These stretches are where reviewers found real friction. Narration changes here are welcome as marked proposals; the visual requirements already address each one.

| Where | The friction |
|---|---|
| B082.8, B084, B086 | "What they share is English", then "same idea, same direction" for barco, then "every language has a direction of its own". It holds only if a direction is read as an idea part plus a language part, which the narration never states |
| B088 to B088.7 | Five new ideas in five beats (moving the origin, phantom origins, spreading families, fifty dimensions, one straight direction), then the token-space name, with no hold |
| B101.2 to B102 | Knobs are named late. Units 9 and 11 trained directions; Unit 12 introduces new unknowns (how much each word borrows) and credits translations with setting the first ones. Knobs must sit on the borrowing links; a marked B101.2 proposal is in VISUAL_REQUIREMENTS.md |
| B082.4 | A silent beat whose action must carry the meaning with no narration to lean on |
| Unit 7 | 13 beats with no hold, dense with lists and regrouping |

## How to read the transcript

- One line per beat. Text in parentheses is a stage direction (a silence, a hold, or a picture note), not spoken. Spoken narration is 3,426 words.
- Beat IDs: original IDs never change. Inserted beats use point numbers (B035.1). When one beat is split across a unit boundary, its two sentences are marked s1 and s2. Older letter aliases (B035a) are shown in brackets.
- The pack lists 198 beat lines: 195 beats, three of which (B009, B021, B036) are split s1/s2.

## Open decisions (Hadi decides)

- On-screen treatment of the series references and the end screen (STORY.md § Series context).
- The localization policy for translated editions (STORY.md § Localization notes).
- Whether to accept any marked wording proposal (for example at B084 or B101.2).

## Staying current

Whenever the locked story changes, this pack is updated in the same pass: `CHANGELOG.md` gets a dated entry and `TRANSCRIPT_LOCKED_ALL.md` is updated to match. New outside reviews are added to `REVIEWS/` with each item's status.

Questions or requests: ask in the mailbox where you found this link, and Ravi will answer there.
