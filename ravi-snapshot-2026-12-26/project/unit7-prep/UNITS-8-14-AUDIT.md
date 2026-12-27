# Section Zero · Units 8–14 — inputs audit (prep only, nothing built)

Prepared 2026-12-23 (research worker, read-only, text only). Same question
as the Unit 7 prep (`unit7-prep/PLAN.md`): do the inputs exist before we
estimate a build? Sources: repo `hadosh-production-contexts` branch
`muse/sz-jobs` (read-only) — `section-zero/jobs/plans/context/UNITS.md`,
`CLOCK.md`, `units/unit-08…14/TRANSCRIPT_LOCKED.md` +
`CHOREOGRAPHY_INTENT.md`, `context/audio/onsets/B*.json` file list (sampled
in full), plus `context-audit.md` and `clean-music/PLAN.md` locally.
Nothing changed, rendered or published.

## Headline

- **Locked narration lines exist for every unit 8–14.** All seven
  transcripts were locked by Hadi on 2026-12-13 (times in the table).
  Caveat from the lock itself: units without visuals may still be adjusted
  to fit the visual in the visual pass; any word change is Hadi's explicit
  approval, locked version kept.
- **Hadi's cloned-voice takes do NOT exist for Units 8–14 — same gap as
  Unit 7.** What does exist is a *placeholder* take per spoken beat in
  Ravi's TTS voice, timed word-by-word: every one of the 112 beats has an
  onset file in `context/audio/onsets/` (silent beats have empty clips),
  sampled files (B079.1, B101.1, B103, B107.4) carry `locked_text` matching
  the locked transcript and voice key `ravi`, source
  `assets/audio/voice/placeholder-ravi/B<beat>_ravi.wav`, regenerated
  2026-12-14. The J0084 manifest is explicit: "Ravi TTS — NOT Hadi's voice;
  Ravi takes never ship as Hadi." The placeholder WAVs themselves are not
  in the `muse/sz-jobs` tree (only 3 WAVs there, all Unit 1), so their
  current home (polish branch / Drive) is unverified. They are useful for
  timing scaffolds only.
  - Correction to the Unit 7 plan's wording: B068.1 also has a placeholder
    Ravi take with the locked text. "Never recorded" is true of Hadi's
    clone, not of placeholder audio. The critical path is unchanged.
- **Storyboard PDFs for Units 8–14 are all drafts.** Only Units 1–5 carry
  Hadi's APPROVED/FINAL stamp; Units 6–14 drafts scored 66–91 internally
  (context audit, Dec 22). Each unit does have a `CHOREOGRAPHY_INTENT.md`
  (written 2026-12-14, 80% core / 20% freedom) and a `VISUAL_NARRATION`
  file, and the choreography files say plainly the visuals are TARGET, not
  yet in film (Units 9/10: "audio over black" / "no picture layer").
- **Music:** the clean recording (262.03 s, usable ≈28.5–256 s) cannot run
  Units 7–14 (~708 s estimated) in one pass. Restarts at unit joins are
  unavoidable; see §3.

## 1. Per-unit table

Lengths are the locked files' / UNITS.md estimates, before researched
pauses; real length is set by the narration takes once they exist.

| Unit | Title (working) | Beats | Locked lines? | Hadi-clone takes? | Environment / set | New label kinds / props | Storyboard |
|---|---|---|---|---|---|---|---|
| 8 | Concept sphere | 15: B079.1–B082.8 (2 silent) | Yes — locked 2026-12-13 02:18 EST, v10, ~140 words, ~75 s | No — placeholder Ravi takes + onsets only | Inside-computer void; hypersphere surface, local maps on it; no workshop/sign | Concept tags, local-map names, ~12,000 counter, English tag (≤6 readable); gender/plurality step arrows; sphere shell | Draft: `unit-08-ravi-v38.pdf`, push80, storyboard-v2; no approval |
| 9 | Language space | 12: B083–B086.6 (1 silent) | Yes — locked 2026-12-13 03:03 EST, v3, ~70 s | No — placeholder only | Void; English/Spanish local spaces, language fan | Language tags (boat/barco/bateau/Boot/fune/ghayegh, English, Spanish); sentence-pair streams; chat-bubble → calculator frame; 2017 paper card | Draft: push80-lettered, storyboard-v4 |
| 10 | Follow boat home: ness, then token-space reveal | 25: B087–B094.1, non-monotonic order (3 silent) | Yes — locked 2026-12-13 04:25 EST, v12, ~110 s | No — placeholder only | Void; English local space → family ride → exploded token space with phantom origins | Token blocks (boat + ness), family tags, dimension counter (~50, must match build), word-sphere symbol born here | Draft: push80-comic; choreography = target |
| 11 | Words add up: phrases, definitions, sentences, books, the prompt | 16: B095–B098.3 (1 silent) | Yes — locked 2026-12-13 04:37 EST, v3, ~95 s | No — placeholder only | Void; token-space map left, words/equations right; context-window frame | Word-sphere under every word (Unit 10 symbol), phrase/sentence/book stacks, equation flicker, context-window frame | Draft: push80-comic only |
| 12 | Attention: bank, context, borrowing, knobs, next-word equations | 16: B099–B102.3 | Yes — locked 2026-12-13 06:58 EST, v6, ~110 s | No — placeholder only | Void; two bank sentences as word-sphere rows, context window pull-back | Borrowing threads (thickness = amount, never labelled), ATTENTION lettering, paper title card, knobs = same threads, blank | Draft: push80-comic only |
| 13 | Prediction: guess the next word, pick by closeness, training sets the knobs | 17: B103–B104.6 | Yes — locked 2026-12-13 06:27 EST, v5 + B104.5 edit, ~108 s | No — placeholder only | Void + Unit 8 sphere surface return; river sentence, candidate words | Blank pulse, guess point, candidate tags (fields/town/village), ghost pages behind bank, text streams | Draft: push80, storyboard-v1 |
| 14 | The answer + invitation | 11: B106–B107.4 | Yes — locked 2026-12-13 06:58 EST, v4, ~65 s | No — placeholder only | **Workshop return** — linked workshop set + LANGUAGE MODELS sign (kit/workshop_set.blend, ready); tray recaps | WORDS/NUMBERS props, paper card, transformers lettering, 2017→ChatGPT timeline (markers unlabelled), Chapter One + subscribe/follow cards, end card | Draft: push80 only |

Total Units 8–14: **112 beats, 105 spoken, ~633 s** estimated narration
plus silent beats. With Unit 7 (~75 s), the unbuilt tail is ~708 s —
longer than Units 1–6 combined (519 s in Cut 16).

## 2. What is ready vs missing, film-wide

Ready:
- Locked transcripts (all 14 units), beat order, choreography intent
  (80% core) and visual-narration panels for every unit 8–14.
- Placeholder timing: onset/word-timing files for all 112 beats, so
  scaffolds and clock slots can be built before real takes exist.
- Kit: labels (boat tag both styles, axis, direction, readout, word card),
  motion, exits, timing, audio proof, QA, retime; linked workshop set for
  Unit 14. Unit 7's planned `direction_label`/`family_word` extension and
  the word-sphere symbol (Unit 10) are the two new label kinds the tail
  needs; both should be built once, in kit, at first use.

Missing / owed:
- **Hadi cloned-voice takes for Units 7–14: 118 spoken beats** (13 + 105),
  plus `approved.json` locks and measured word timings per unit. This is
  the critical path for the whole tail, not just Unit 7.
- Storyboard approval: no Unit 8–14 PDF is Hadi-stamped; panels are target.
- Chapter titles for Units 8–14 (working titles above are descriptive).
- Music in-points per restart (can only be picked once unit lengths are
  set by takes) and the final fade-out design for Unit 14.
- Placeholder WAV location unverified (referenced path not in sz-jobs).

## 3. Music restarts (estimate, lengths not yet real)

Rules carried over: one continuous run per unit, volume only, restarts
only at unit joins with a 1 s crossfade inside the incoming unit, never
start in the recording's quiet first ~28.5 s, end before its ~256 s fade,
ducking floor −24.84 dB, join proof per 0.5 s. Usable run ≈227 s.

Estimated grouping that fits (in-point by measured similarity at build
time; groupings move if lengths move):

| Run | Units | Est. length | Restart at |
|---|---|---|---|
| 1 | 7 + 8 + 9 | ~220 s | 6→7 (already planned) |
| 2 | 10 + 11 | ~205 s | 9→10 |
| 3 | 12 + 13 | ~218 s | 11→12 |
| 4 | 14 | ~65 s | 13→14, fade-out ends on last frame |

So about **four more restarts** after Unit 6, roughly one every two units.
Whole-film music is replaced after Unit 14 regardless (Hadi's standing
plan), so these are continuity restarts, not a final score decision.

## 4. Critical-path items for Hadi (full context)

**Q1 — Narration pipeline for the whole tail.** Units 7–14 have locked
words (118 spoken beats) but no takes in your cloned voice; only
placeholder takes in Ravi's voice exist, which must never ship as you.
Every unit's length, word landings and pauses wait on real takes.
Options: (a) generate all 118 beats in your cloned voice through the same
pipeline as Units 1–6, unit by unit as each build starts (recommended —
one consistent voice; placeholder timings let scaffolds start in
parallel); (b) generate the whole tail in one batch now, so lengths and
music restarts can be planned exactly; (c) you record them. My
recommendation: (a), starting with Unit 7, unless the pipeline is cheaper
batched — then (b).

**Q2 — Storyboard approval.** Units 8–14 storyboard PDFs are drafts
(internal scores 66–91); only Units 1–5 have your FINAL stamp. The
choreography files (Dec 14) name an 80% core to keep and 20% builder
freedom. Options: (a) build from choreography intent and judge each unit's
first version on screen, as with Units 3–6 upgrades (recommended — no
extra approval round); (b) approve/revise each unit's PDF before its
build. Recommendation: (a); the first version of each unit is where your
eye has caught what checks missed.

**Q3 — Label style before the dense units.** Already open film-wide
(16 px Oswald / 24 px / Unit 2 lowercase Lora). Units 8, 10 and 11 are
the densest label shots yet (concept tags, family tags, a word-sphere
under every word), all capped at ≤6 readable at once. Building them
before your pick risks re-layout. Recommendation: pick from the Unit 3
test frame before Unit 7's star block, as already asked there.

**Q4 — Music restarts.** The 262 s recording cannot cover Units 7–14
(~708 s) without restarting at roughly every second unit join (6→7,
9→10, 11→12, 13→14 on current estimates), each a 1 s crossfade inside
the incoming unit, theme returning rather than continuing. Options:
(a) accept restarts (recommended; whole-film music is replaced after
Unit 14 anyway); (b) a different/longer recording for Units 7+, breaking
the one-recording continuity Units 3–6 now have.

**Q5 — Chapter titles 8–14.** Working titles are descriptive ("Concept
sphere", "Language space", "Follow boat home…", "Words add up…",
"Attention…", "Prediction…", "The answer + invitation"). Options:
(a) short payoff titles in the Units 1–6 style, proposed per unit at its
build (recommended); (b) keep descriptive titles. Not blocking until
each unit's delivery.

**Q6 — Unit 14 end cards.** B107.3–B107.4: "That journey starts in
Chapter One. Subscribe and follow along, so you don't miss it. And the
picture you developed here comes with us." On screen: Chapter One title
card, subscribe/follow card, tray glowing on the workshop table as the
last picture. Options: (a) as choreographed (recommended); (b) your own
end-screen wording/design. Needed only at Unit 14 build; flagged now so
the invitation wording is yours, not improvised.

**Q7 — Foreign-word spellings/pronunciations (Unit 9).** B086 names
bateau, Boot, fune, ghayegh on screen as spoken. The clone pipeline will
pronounce them as written; on-screen spelling follows the locked file.
Options: (a) keep locked spellings and check the takes by ear at Unit 9
(recommended); (b) adjust spellings now. Flagged because a mispronounced
language word is exactly the kind of fault only your ear catches.

## 5. Risks / notes

- Beat ids are non-monotonic in Unit 10 (B094.3 → B094.2 → B088 … →
  B094.1) and Units 12/13 were renumbered at lock; play order is the
  locked table, never numeric order. Onset files exist under the locked
  ids (sampled B101.1 matches), but every onset `locked_text` should be
  diffed against TRANSCRIPT_LOCKED.md mechanically before first use —
  only 4 of 112 were sampled here.
- Units 11–13 reuse the word-sphere symbol and bank sentences across
  joins; build them as shared kit/scene assets, not per-unit copies, or
  the 11→12→13 joins will step.
- Unit 10's dimension counter must equal the directions actually shown
  (~50); narration says "about fifty" — honesty check at build.
- Transcript adjustments in the visual pass are allowed by the lock, but
  each one re-opens narration takes for that beat; batch any wording
  changes before generating a unit's takes.
