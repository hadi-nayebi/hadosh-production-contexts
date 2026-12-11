# P096 — ending alternates B105–B109 (OBSERVE)

Phase: OBSERVE only. Worker released after this document; no plan variants written yet, no build, no HQ write, no message to Hadi by this worker.

## PENDING objective (50–100 words)

Write two or three alternate versions of the ending, beats B105–B109 — same word in changing context, bank by the river, attention, then stepping back out of the computer — each as a plan document with full lines that do not starve the audience, a visual story, and timing that can feed the generic alternates player (P095) and later ending builds. Hadi expects, by morning, a video over fifteen minutes with multiple alternate endings, so each version must state its duration honestly against the current runtime.

## OBSERVE timing

- Start: 2026-12-11 05:13:54 EST (America/New_York)
- End: 2026-12-11 05:15:04 EST for evidence gathering; document written immediately after
- Sources downloaded to `hidden_files/brief-p096/`; sizes verified against Drive metadata (see table). `final_script.json` is the known exception: Drive 29,748 B, CLI printed content to stdout, captured 27,271 B, parses as a 124-row list.

## Sources read

Drive brief folder verified by listing: `Section Zero/hq/brief/` id `1Rdby9kNCsd71VLejiDKZ6pCeqZViwjH_`, containing ALLOCATION, B046-050, B051-055, DISPATCH, final_script.json, MATERIAL_PROGRESSION, NOEMA_GUIDE, P071–P074, P095, P096, P097, PLN-P062-full-video, STANDARDS, and `playbooks/`.

| Source | Drive size | Captured | What it establishes |
|---|---:|---:|---|
| `P096.md` | 387 | 387 | Assignment: 2–3 versions of B105–B109 (context/bank → attention → step out); examples A bank-then-attention, B attention-first, C shorter; lines + visual story + timing; feeds P095 + P085/P089 builds |
| `P095.md` | 489 | 489 | Generic JSON `alternates` on a beat range/node group, named A/B, default in JSON, player selector, `?alt=<section>:<name>`; each alternate declares its own duration, later beats shift, validator checks every alternate; first use = two ending variants (P096) |
| `PLN-P062-full-video.md` | 29,175 | 29,175 | Full-video plan: runtime target ≤15:00, estimate ≈13:54 for B001–B107 (122 beats), rough-pass bar, build jobs P069–P085, contiguous-prefix `playUntil` rule |
| `final_script.json` | 29,748 | 27,271 | 124 rows B001–B109 including new B108/B109 ending-attention rows; see runtime math |
| `STANDARDS.md` | 28,102 | 28,102 | Pulses, pacing/gaps, labels ≥34 px cap at 720p, contrast ≥4.5:1, no still >3 s, music/voice rules |
| `MATERIAL_PROGRESSION.md` | 11,962 | 11,962 | Inside-computer stage B049–B107; B100–B105 concept map; B106–B107 low-poly room/river, no Muse-side model yet |
| `NOEMA_GUIDE.md` | 4,679 | 4,679 | Ravi supervision, three-way JSON/assets/player split, phase pipeline, quality bar, HQ reporting |
| `DISPATCH.md` | 24,719 | 24,719 | Document pipeline, locks, one branch per stretch, render lanes, pause-and-release |
| `ALLOCATION.md` | 2,541 | 2,541 | 9 slots; forward-plan lane writes alternates near the end; waiting >2 min = pause and release |

Playbooks present in `brief/playbooks/` (listed, not all read in OBSERVE): ASSET-ADD, ASSET-FLIP, ASSET-REMOVE, ASSET-SWAP, ATOMIC_MEDIANS, AUD-M, AUD-V, BL-S, BL-SEQ, COMMON, COMPOSITE, CONDENSED, CUE-RETIME, IMG-C, IMG-T, JSON-1, JSON-M, JSON-P, LABEL-EDIT, OBSERVE, PLAN, PULSE-ADD, PUSH-INTEGRATE, REVIEW, RND-R.

## Current ending in the script (final_script.json)

Rows B090–B109 present are B092, B092a, B092b, B093, B094, B094a–B094j, B095, B096, B097, B097a, B099, B102, B105, B106, B107, B108, B109. There are no B090, B091, B098, B100, B101, B103, or B104 rows; IDs are stable with gaps, not a continuous count.

Ending rows, estimate/cut clock:

- B102 start 804.86, dur 8.9: wooden boat borrows from boat and wood directions.
- B105 start 813.76, dur 5.1, changed/est: “Hear the same word twice. If the words around it change, could its direction change too?”
- B106 start 818.86, dur 6.5, tight/cut: “Take the word bank. On its own, you might picture a place where you keep your money.”
- B107 start 825.36, dur 8.4, same/cut: “Meet me at the bank. If you heard that here by the river, where would you go?”
- B108 dur 8.4, no start/speech fields, status `new-ending-attention`: “So a word's direction is never quite pure. The model has also learned an attention space: how much of every earlier word each new word should carry.”
- B109 dur 8.4, no start/speech fields, status `new-ending-attention`: “It learned that the same way it learned everything else, by getting a little better, again and again, at predicting the next word. To see how, let's step back out of the computer.”

B105–B109 total duration in script: 36.8 s. B102–B109: 45.7 s. B095–B109 rows present: 87.5 s.

## Runtime math for >15:00 (900 s) — the hard problem

Three different clocks must not be conflated:

1. **Script estimate clock** (`final_script.json` + PLN-P062): PLN-P062 (02:58 EST) targeted ≤15:00, estimated ≈13:54 (833.8 s) for B001–B107, 122 beats. The current `final_script.json` has 124 rows; sum of all `dur` fields = **850.56 s = 14:10.6**. Last row with a start is B107 at 825.36 + 8.4 = 833.76, then B108+B109 add 16.8 s with no starts, giving the same 850.56 s total. **That is 49.44 s short of 900 s**, before any alternate replaces anything.
2. **Placed beat clock** (live fragments, P068 voice placement): verified for B046–B050 in P071 OBSERVE (beats 296.985–329.091 vs script estimate 312.39–347.29 for the same beats — placed is roughly 15–19 s earlier per beat, no single offset). Placed ending beats were **not** verified in this phase (see GitHub blocker below), so no placed total runtime is claimed here.
3. **Actually built visuals / playable prefix**: PLN-P062 contiguous-prefix rule says live `integration.playUntil` stops at the last verified contiguous stretch. Built fragments b001–b035 are large (91–1,137 KB); every fragment from b036-040 onward in the live listing is 4–13 KB, consistent with beat/voice shells, not built visuals. So “video length” by morning depends on forward builds merging contiguously, not only on script duration.

Consequence, stated plainly (not yes-man): **alternate endings alone do not get this video over 15:00 unless they are much longer than the current ending.** Replacing B105–B109 (36.8 s) with an alternate must add more than 49.44 s net on the script clock, i.e. the alternate ending itself must run **over ~86.2 s**, or earlier sections must grow (transcript adjustments / new beats / longer holds within standards), or the placed clock must turn out longer than the script clock. A “shorter” alternate C, as suggested in P096.md, moves runtime the wrong way for Hadi's >15:00 expectation unless it is explicitly a short option alongside a long default. PLAN must give each alternate a duration and a resulting total, with the arithmetic shown, and must not claim >15:00 from alternates that sum to less.

Also note the direction change: PLN-P062 was written to Hadi's earlier “up to 15 minutes” request; Hadi's newer expectation is **more than** 15 minutes. The old ≤15:00 target in PLN-P062 is superseded for planning purposes and Ravi should confirm the new target range (e.g. 15:00–16:00) so PLAN does not pad.

## Live repo state (GitHub, read-only, partial)

- Repo `hadi-nayebi/hadosh-production-contexts`, live branch `muse/section-zero-polish` head at observe time: `fca64fb2ce9a0dd2cbcfa0a13cc2382c6c0fce98` (2026-12-11 10:13:08 UTC = 05:13 EST, P103 job-system tooling; previous b5710e3 render infra, a7d3709 sz_job fix). Head is moving during the night; PLAN/EXECUTE must re-record it.
- Fragment directory `section-zero/muse-polish/system/scenes/section-zero/` listing (24 fragments): b001-005 217,342 B; b006-010 91,663; b011-015 177,375; b016-020 109,076; b021-025 1,137,650; b026-030 254,653; b031-035 426,663; then b036-040 7,245; b041-045 6,573; b046-050 10,983; b051-055 11,200; b056-060 11,060; b061-065 11,570; b066-072 11,079; b073-077 12,386; b078-082 12,679; b082a-082d 4,103; b083-086a 11,621; b086b-087 9,631; b088-092b 10,374; b093-094d 11,355; b094e-094j 10,629; b095-099 11,227; **b102-107 13,070 B is the last fragment. There is no b108-109 fragment.**
- Therefore B108/B109 (attention + step out) exist in script only; no fragment, and by extension no placed voice/visuals for them were evidenced. B105–B107 sit inside b102-107, whose 13 KB size matches the voice-shell pattern of b046-050 (verified empty nodes/signals/cues/tracks in P071 OBSERVE), but its contents were not verified here.
- **Blocker in this phase:** `get_file_contents` for individual ending fragments returned only a download receipt, and a retry returned GitHub HTTP 429 (too many requests). Per rate-limit rules, GitHub requests stopped for this task. Root scene duration, `playUntil`, ending fragment beats/voice placement, and any `alternates` support in the player are therefore **unverified in OBSERVE** and are first items for PLAN (after the limit clears, or via Ravi's local checkout evidence in HQ).

## Constraints and standards that bind the alternates

- Three-way split: generic player, JSON holds every decision, assets hold media; no baked plates, no pixel patches (NOEMA_GUIDE §2).
- P095 alternates mechanism does not exist yet as far as brief evidence shows: it is a forward plan (generic `alternates`, selector, per-alternate duration, validator checks each). P096 plan docs must specify lines/visuals/timing in a form P095 can implement, and must not assume the player already supports it.
- Don't starve the audience: no line shortened to a bare claim (PLN-P062 §0; P096.md). Attention must be explained, not just named; B108's “attention space” line is dense and needs visual unpacking (threads/weights from earlier words) or it will not land.
- Objective bar: no still >3 s, eased meaningful motion, labels cap ≥34 px at 720p and contrast ≥4.5:1 (target ≥7:1 on plaques), pulses peak −40…0 ms before stressed syllable, ≥0.5 s apart, one primary event at a time, sentence gaps 0.6–1.2 s, 1.5–2 s at unit transitions (STANDARDS).
- Material progression: inside-computer forms alternate (wireframe/ceramic/glass/panels); B106–B107 were low-poly room/river with no Muse-side model yet (MATERIAL_PROGRESSION). Stepping back out of the computer in B109 is a material/world transition that needs a planned visual rhyme with B048 stepping in, or it will read as a cut.
- Voice: new/changed lines go to Ravi TTS placeholder first; only Ravi requests Hadi voice takes, for Hadi-approved final text (DISPATCH). Alternate lines are therefore Ravi-voice-first; timing must use measured takes once placed, not syllable estimates alone.
- Music: score extension (P067/MUSIC-EXT) was not landed for later ranges at P071 plan time; ending alternates need a music plan or a known-blocked note, not silence by accident.

## Risks / questions for Ravi

1. Runtime target: confirm >15:00 range and where the extra ~50+ s should come from — long alternate ending (~86 s+), earlier transcript growth, or both. Without this, PLAN variants cannot honestly meet Hadi's morning expectation.
2. Default alternate: which version is default in JSON (the one Hadi sees first), and is a shorter C still wanted given it reduces total runtime?
3. B108/B109 have no fragment and no starts in script; who owns creating b108-109 (or extending b102-107) and placing voice — P085/P089 ending build, or P096 feeding it?
4. Attention visual: threads from every earlier word is a strong claim; what exactly should the picture assert (weights, carrying, mixing) so it is not a wrong model of attention? Flagging as a correctness risk, not taste.
5. Bank visual assets: low-poly river/room has no Muse-side model (MATERIAL_PROGRESSION); are assets ahead (P097 lane) covering bank/river/attention threads, or must alternates be JSON-only rough?
6. GitHub 429 stopped fragment-content verification; PLAN should re-check root `playUntil`, b095-099/b102-107 beats and voice, and player `alternates` support before writing timing as fact.

## Proposed PLAN checklist (next worker, different from OBSERVE)

- [ ] Re-verify live head, root scene duration/`playUntil`, b088-092b through b102-107 fragment contents (beats, voice placement, empty vs built), and player `alternates` support; record SHA and times.
- [ ] Confirm with Ravi (via HQ, by orchestrator) runtime target range and default-alternate choice; if no reply, plan to >15:00 with arithmetic shown and mark assumption.
- [ ] Write 2–3 alternate plan docs (A bank→attention, B attention-first, C only if runtime-honest), each: full lines, beat-by-beat visual story, material stage, pulses/labels, timing per beat with method (syllables÷5.0 + breaks, then measured-take replacement), alternate duration and resulting total runtime vs 900 s.
- [ ] For each alternate: execution checklist (fragment/assets/player dependencies, P095 interface, voice takes needed) and verification checklist (validator per alternate, duration math, still/label/pulse checks, identity outside ending unchanged).
- [ ] State effectiveness metric: before = one 36.8 s script ending, 850.56 s script total, no b108-109 fragment; after = N selectable endings with measured durations summing to a stated total, objective checks listed.
- [ ] Risks/questions updated; any step needing root/player edit named as foreign lock for Ravi approval.

## Release

OBSERVE complete. PLAN must be a different worker. This worker releases now.

---

# P096 — PLAN (different worker from OBSERVE)

- Start: 2026-12-11 05:15:38 EST; end: 2026-12-11 05:17 EST (America/New_York). PLAN only: no build/render, no HQ write, no message to Hadi. Worker releases after this section.
- Read: this job doc fully; brief-p096 P096/P095/final_script ending rows (recomputed: 124 rows, sum dur 850.56s, B105–B109 36.8s)/STANDARDS/MATERIAL_PROGRESSION; playbooks/PLAN.md. OBSERVE summaries of PLN-P062/NOEMA_GUIDE/DISPATCH/ALLOCATION relied on, not re-read in full.
- Unverified items: root `playUntil`/duration, b102-107 beats/voice, player `alternates`/thread support remain **UNVERIFIED** — GitHub 429 in OBSERVE, deliberately not re-hammered in PLAN. ⏸ PAUSED verification item: EXECUTE step 1 re-checks live head/root/fragments/player after limit clears or via Ravi checkout evidence; any worker may resume it. Timing below is script-clock planning, not placed fact.

## Decision (not yes-man)

P096 brief as written (A bank→attention, B attention-first, C shorter, at current line lengths ~36.8s) **cannot honestly reach >15:00**: script total 850.56s is 49.44s short before replacement, so a default alternate must exceed ~86.2s, and even that leaves zero margin against a placed clock that ran 15–19s/beat earlier than script at B046–B050. Padding stills to fake runtime would create objective defects (still >3s) and is refused. Better allocation, planned in `hidden_files/endings/`:

| Variant | File | Duration (est.) | Script total | vs 900s |
|---|---|---:|---:|---:|
| A Extended default (bank→attention unpacked: average, split, look-back, question/label match, normalise, mix, many heads/layers, prediction, step out) | endings/A-extended-default.md | 115.9s | 929.7s = 15:29.7 | +29.7s margin |
| B Attention-first (threads cold open, context swaps, then mechanism) | endings/B-attention-first.md | 91.2s | 904.9s = 15:04.9 | +4.9s, fragile — alternate, not guarantee |
| C Short (bank→threads→step out, mechanism compressed) | endings/C-short.md | 39.1s | 852.9s = 14:12.9 | −47.1s ⚠️ runtime-negative unless paired with ≥47.1s earlier growth (≥57s for margin) |

Method: speech = words÷3.1 w/s (slower than script-implied ~3.9, so runtime is not inflated) + STANDARDS gaps/holds; replace with measured takes once placed and re-sum. A at 115.9s is long because attention is genuinely taught (query/key/value in plain words, causal threads, weights summing to one whole, residual mixing, EXAMPLE-labelled illustrative weights); if measured takes land faster, A still clears 86.2s with room. Recommended belt-and-braces: A as default **plus** ~15–25s earlier transcript growth (new/expanded beats in consolidated earlier parts, per Hadi's transcript-only adjustments) so placed total, not script total, clears 900s. C kept only as selectable short beside long default.
Push-back on current script: B108 "attention space" teaches a wrong model — attention is a learned weighting mechanism, not another space; A/B/C drop the phrase. Ravi/Hadi to confirm.

Each ending doc contains: full lines, beat-by-beat visual story, timing table summing seconds, total runtime math, correctness notes, assets existing/needed, fragment/player plan (split b102-107 → b102-104 + new b105-109 recommended; b108-109 creation; voice-placement owner question), pulses/labels/standards, execution checklist with playbooks, verification checklist, risks.

## Execution checklist (summary; full per-variant in ending docs)

1. ⏸ Resume paused verification: live head, root playUntil, b095-099/b102-107, player alternates/threads. [OBSERVE]
2. Ravi confirms default=A?, b102-107 split, sub-beat script rows, voice owner. Blocked >10min → HQ question (orchestrator).
3. Ravi TTS takes, measure, re-sum placed runtime; adjust gaps, never pad stills. [AUD-V]
4. Plaques BANK/MONEY/RIVER/ATTENTION/EXAMPLE cap ≥34px. [IMG-T]
5. Rough JSON riverbank/arrows/threads in b105-109, branch muse/sz-noema-b105-109, fragment-only, no video-branch push/force-push. [JSON-M/JSON-1]
6. P095 alternates wiring + declared durations + ?alt=ending:<name>, validator per variant. [TOOL]
7. Pulses from placed onsets [PULSE-ADD]; music extension or known-blocked [AUD-M]; contact sheets/phone frames to Drive review-clips, HQ report. [RND-R/PUSH-INTEGRATE]

## Verification checklist (different worker)

Validator 0/0/0 per variant; declared=measured durations; placed (not script) total >900s before claiming; no still >3s/pops; labels ≥34px/≥4.5:1; causal attention + distinct query/key/value + EXAMPLE weights; pulses −40..0ms ≥0.5s apart; identity outside ending unchanged; diff confined; music present or carded blocked.

## Questions for Ravi

1. Default = A extended (115.9s est.)? Accept dropping "attention space" wording?
2. Split b102-107 → b102-104 + b105-109, or alternates-in-place + b108-109 tail? Who owns split/root include?
3. Voice placement owner for new lines/sub-beats (P085/P089 vs P096)? Script rows for B105a…B109b under script lock?
4. Earlier transcript growth +15–25s approved as margin, and where?
5. P095 player alternates/threads: exists, planned, or TOOL lane must build first? River asset: P097 ahead or rough JSON?
6. Confirm >15:00 target range (e.g. 15:00–15:45 placed) so A is not over-long.

## Next phase

EXECUTE pending Ravi/default choice (and paused verification item). Effectiveness metric: before = one 36.8s script ending, 850.56s total, no b108-109 fragment; after = 3 selectable endings with measured durations, default placed total >900s, objective checks listed. PLAN worker releases.

---

# P096 — EXECUTE (different worker from OBSERVE/PLAN)

- Start: 2026-12-11 05:18:47 EST; end: 2026-12-11 05:20 EST (America/New_York). Docs/assets step only: no HQ write, no message to Hadi, no push to `muse/section-zero-polish`, no force-push. Worker releases after this section; VERIFY must be a different worker.
- Read: this job doc, `endings/A-extended-default.md`, `B-attention-first.md`, `C-short.md`; local audit root/fragment schema; GitHub connector doc + snapshot-push reference.
- GitHub read-only (one call, no 429): live `section-zero/muse-polish/system/scenes/section-zero/b102-107.json` on `muse/section-zero-polish`, file SHA `f9b2978eb6ec5e34252081eae1e0b09ce1f7f819`. **New fact superseding OBSERVE:** B108–B109 now added inside b102-107 by P068/J0107 (P089 ending), filename kept to avoid root-include churn. Placed clock: B102 778.595–787.253, B105 787.253–792.014, B106 792.014–797.294, B107 797.294–802.694 — placed ending starts ~26.5s earlier than script clock, so A's +29.7s script margin may be ~break-even placed; >15:00 still unproven until measured takes re-summed. Root `playUntil`/duration + player `alternates` NOT live-verified (local audit snapshot only: duration 825.768, playUntil B035, includes b102-107, no alternates seen) — player alternates support remains UNVERIFIED.
- Created `hidden_files/endings/execute/`: `README.md` (integration steps for Ravi: split b102-107 → b102-104 + new b105-109 moving B108–B109 too, script rows, voice placement needed/owner TBD, P095 alternates unverified), `ASSETS.md` manifest with sha256/bytes, `narration-{A,B,C}.txt` (relative timing; A 115.8s/12 beats, B 91.2s/10, C 39.2s/5 — 0.1s rounding vs PLAN), `fragment-b105-109-alt{A,B,C}-DRAFT.json` (observed fragment shape, DRAFT + schema-unverified labelled, relative timing, `audio_runs` empty — no voice clips invented, proposed `alternates_draft` field flagged as proposal), `assets/` 6 own-generated PIL stills (bank-river, bank-money, qkv-threads, weights-sum-one EXAMPLE, residual-mix, attention-heads; 1280×720, label cap ≥44px source, high-contrast dark plate) + `contact-sheet-phone412.png`. Stills only for JSON to move; no baked animated plates.
- Checks: all 3 fragment JSONs parse OK, beats contiguous, durations match narration totals; contact sheet visually inspected — fixed clipped "money meaning" label and QKV threads crossing subtitle, regenerated plates/contact sheet/ASSETS hashes. Validator NOT run and NOT claimed (schema-unverified drafts). Contrast ≥4.5:1 by construction (ink/amber/teal on near-black), to be measured at VERIFY.
- Push: ⏸ PAUSED, not attempted — connector snapshot push is UTF-8-only so PNG assets cannot ride it, and live-head/branch state for `muse/sz-noema-endings` unverified; do not hammer GitHub. Local package complete; main/Ravi can push via proper git route under `section-zero/jobs-noema/endings/` if wanted. No branch/commit to report.
- Blockers for Ravi: default=A confirm; split vs in-place (now incl. B108–B109 move); sub-beat script rows; voice placement owner + measured re-sum before any >15:00 claim; P095 alternates/thread player support; music extension known-blocked/unverified; C runtime-negative alone.
