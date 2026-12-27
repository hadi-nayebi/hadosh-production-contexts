# Section Zero · Narration pipeline for Units 7–14 (research only, no audio generated)

Prepared 2026-12-23 (research worker, read-only). Sources: `unit7-prep/PLAN.md`,
`unit7-prep/UNITS-8-14-AUDIT.md`, repo `hadosh-production-contexts` branch
`muse/sz-jobs` (`jobs/knowledge/VOICE_FAL.md`, `jobs/observe/OBS_fal-voice.md`,
`jobs/plan/VOICE_BATCH_arc-v4.md`, `jobs/jobs/J0050-fal-voice/`,
`J0064-voice-pace/MEASURE.md`, `J0084-voice-ravi-full/gen_one.py`,
`plans/context/reports/AUDIO-LOUDNESS.md`, `plans/hq/AUDIO_FIRST_STRATEGY.md`)
and branch `ravi/direction-cut-16` (`section-zero/blender/unit-06/approved.json`,
`section-zero/muse-polish/system/compiler/v2/VOICE_MODES.md`, tree listing).
Local: `kit/timing.py`, `kit/audio.py`, connector/skill search. Nothing was
generated, changed or published.

## Headline

Units 1–6 narration is **Hadi's cloned voice made on fal.ai**
(`fal-ai/chatterbox/text-to-speech`, Resemble Chatterbox classic English),
generated **by Codex/ChatGPT, not by Ravi**: Ravi wrote a request table
(beat, exact text, stress note, target seconds, settings, candidate count)
and posted it to Codex in HQ; Codex ran fal with the approved reference
recording it holds, picked a candidate, and delivered WAVs back. **That
pipeline is not runnable by Ravi today**: there is no fal connector or
credential in this workspace, and the approved voice reference
(`approved-unit-one-voice.mp3`, its URL private) is held by Codex — it is
not in the repo or locally. Everything else (request tables, QA, word
timings, loudness, pauses, locks) Ravi can do. The missing piece is exactly
one of: (a) Hadi gives Ravi fal access + the reference file, (b) Codex/
ChatGPT runs the batches as before, or (c) Hadi records the lines himself.

## 1. How Units 1–6 takes were produced and locked

**Service and recipe** (`VOICE_FAL.md`, study dated 2026-12-11, P038/J0050):

- Endpoint `fal-ai/chatterbox/text-to-speech` with `audio_url` = the
  approved Hadi reference `approved-unit-one-voice.mp3` ("made by Codex —
  never swap it"; original request id recorded, URL held by Codex, private,
  never copied into shared docs). One reference for the whole film is what
  keeps the voice consistent across 100+ lines.
- House settings: **exaggeration 0.62** (range 0.58–0.72), **cfg 0.30**
  (0.27–0.35), **temperature 0.70**, **fixed seed per take, recorded**.
  ChatGPT's per-line recipes (`voice-recipes.json` / `takes.json`, cited in
  the study) sit in exactly these ranges, with a written performance note
  and focal stress per line. No `speed` parameter exists; takes are never
  time-stretched — a long take means a new seed, −0.05 exaggeration, or the
  plan absorbs it.
- **Candidates: 3 seeds per line** (5 for coinages, questions, lines under
  ~5 words). Selection order: transcript exact · no ghost syllable / breath
  click / clipped onset / tail mumble · stress on the noted word · speech
  ≤ target · pace in band · matches neighbours.
- **Rule 0 (Hadi, 2026-12-11 01:17 EST, firm): fal only for FINAL** — exact
  text Hadi has approved. Drafts, A/Bs and placeholders use Ravi's own TTS
  (`/opt/hatch/bin/tts speak`), named like the real take so the clone is a
  one-for-one swap. Only Ravi requests fal takes; workers never post to HQ.
  Units 7–14 lines are locked (2026-12-13), so they qualify as final —
  subject to the lock's own caveat that wording may still adjust in the
  visual pass with Hadi's explicit approval (see Q2).
- Text preparation: 1–2 full sentences per request, ≤250 characters,
  single standard punctuation, no digits/symbols (numbers spelled as
  spoken, "twelve thousand"), short lines generated with their neighbour
  sentence and cut at the boundary, pauses as full stops (exact pause
  lengths placed afterwards, never ellipses), CAPS on at most one word per
  line with a written reason, coinages as plain lowercase words in a
  sentence (`boatness`, `ness`), respelling only in the request text
  (e.g. `KAH-sah`), never in the transcript, no paralinguistic tags.
- Delivery format: one WAV per line, `<beat>_voice.wav`, **mono 48 kHz
  24-bit** (resampled from the model's native 24 kHz), head/tail silence
  50–150 ms, no time-stretch/denoise/limiting, SHA-256 + duration + seed +
  settings per file in a delivery note. Post-hoc silence insertion between
  sentences at low-energy boundaries (6–10 ms feathers) was ChatGPT's
  method; in the Blender production, pauses are instead placed by moving
  whole takes (kit timing remap), which supersedes it.

**Approval step.** Two locks, in order: (1) Hadi approves the exact text
(transcripts locked 2026-12-13; before that, wording was approved in
context in the live player, per `AUDIO_FIRST_STRATEGY.md` — audio first,
layer by layer, Hadi listens only to the live link, no review clips);
(2) the delivered take passes Ravi's receiving checklist (below) and
Hadi's ear-check is the real beat in motion, continuous music, one
version. The verbatim lock file is `approved.json` per scene — e.g.
`section-zero/blender/unit-06/approved.json` maps beat id → exact spoken
text (B057–B065). Production contract (Cut 13/16 `AGENTS.md`): treat each
scene's `approved.json` as a verbatim lock; compare cue order, spoken
words, guide, subtitles and timing to it before rendering; a locked line
changes only with Hadi's explicit approval of the specific change, earlier
version kept. Voice references, held takes and provider identifiers are
excluded from the public viewer snapshot.

**Word-timing method.** Alignment with `fal-ai/whisper` word timestamps,
checked against the local waveform (ChatGPT); Ravi's receiving/QA side
used **faster-whisper `small.en`** (`local_files_only`, decoded array
passed in) for ASR diff vs transcript and word timings, plus
`J0050-fal-voice/analyse_takes.py` for pace/pauses/F0. The placeholder
onset files (`context/audio/onsets/B*.json`, all beats) were regenerated
per take (`regen_onsets_pertake.py`). In current Blender production the
word list is `Guide/Words.csv` / cue sheets, and landings are checked
against it (±1 frame); Unit 3 v2 review noted no speech recogniser is
installed in this workspace now — confirmed: `faster_whisper` is not
importable today (see §2).

**Pace and loudness evidence.** Approved-by-ear takes run **4.8–5.4
syllables/s over the speech span, median 5.2**; fail above 5.5; sentence
gaps 0.4–0.7 s; pitch range ≥7.5 semitones or try another seed
(J0064 correction after Hadi heard two takes as unnaturally fast — the old
words/s band had passed a 6.0 syl/s take). Target speech seconds for a new
line ≈ syllables ÷ 5.0 + 0.5 s per sentence break. Per-take loudness was
normalised by **gain in JSON, not baked**: target **−23.0 LUFS**
gain-adjusted, true-peak cap −1.0 dBTP (AUDIO-LOUDNESS, 2026-12-13; after:
0.32 LU spread across main takes). Final unit mixes then land at
−14.5…−14.8 LUFS integrated with music (Units 3–5 measured), which is the
number new units must match at the join, with voice-above-music checked
per unit.

**Placeholder pipeline (already proven, still runnable).** Ravi-voice
placeholder takes for every beat were generated with `/opt/hatch/bin/tts
speak --speed <n>` (J0084 `gen_one.py`: speed chosen to length-match,
trim at −50 dB, 48 kHz mono 24-bit, pace/loudness measured, up to 4 speed
attempts). Correction to the Units 8–14 audit: the placeholder WAVs do
exist in the repo — `ravi/direction-cut-16` tree,
`section-zero/muse-polish/system/scenes/assets/audio/voice/placeholder-ravi/`
(B001–B107.4, incl. B066–B079 and B086.x). They are timing scaffolds only:
"Ravi TTS — NOT Hadi's voice; Ravi takes never ship as Hadi."

## 2. Is the pipeline runnable by Ravi today?

| Piece | Status today |
|---|---|
| Request tables, text prep, stress notes, targets | **Ready** — recipe fully documented (`VOICE_FAL.md` HQ template) |
| fal.ai access (account/API key/connector) | **Missing** — connector search finds no fal connector; no custom connector, skill, or credential reference in the workspace |
| Approved voice reference `approved-unit-one-voice.mp3` | **Missing** — held by Codex, URL private by design; not in repo tree or local files |
| Codex/HQ request route (how Units 1–6 were actually made) | **Not available to this Ravi** — no HQ channel in this workspace; previous Ravi/Codex workflow, reset since |
| Placeholder Ravi TTS (`/opt/hatch/bin/tts`) | **Ready** — used daily for voice notes; J0084 method documented |
| ASR QA (faster-whisper small.en) | **Missing locally** — not installed; needs install + model download, or fal-whisper (needs fal access), or another recogniser. Install is a small, one-off job |
| Pace/loudness/pause QA | **Ready** — ffmpeg present; `kit/audio.py` LUFS/true-peak, `kit/timing.py` pause table; J0050/J0064 scripts in repo |
| `approved.json` lock + cue/word files | **Ready** — format known; written per unit at build |

So: Ravi can prepare, receive, check, time and lock everything, but
**cannot generate a single Hadi-clone take today**. Unblocking needs one
Hadi decision (Q1): provide fal access through the secure credential flow
plus the reference recording (then Ravi runs the identical recipe
directly), or have Codex/ChatGPT run the batches from Ravi's request
tables as before, or Hadi records the lines. Note the reference is
private by design and excluded from viewer snapshots; if it comes to
Ravi it stays in the private production copy only, never in shared docs,
the public snapshot, or a request table.

Cost is not the constraint: fal was ≈$0.025 per 1k characters
(2026-12-11 notes). Units 7–14 ≈118 beats, ~708 s of speech ≈ 1,800
words ≈ 11k characters; 3 candidates ≈ 33k characters ≈ **under $1**,
5 candidates on hard lines still ~$1–2. Rule 0 was about not spending
the clone on text that may change, not about money.

## 3. Production plan for the 118 beats

**Recommendation: per-unit batches, starting with Unit 7** (13 beats),
each batch requested when that unit's build starts — with one exception:
if the route is Codex/ChatGPT (Q1b), ask whether one whole-tail batch is
cheaper for them; the request tables cost Ravi the same either way.
Reasons for per-unit: wording may still adjust in each unit's visual pass
(lock caveat), and Rule 0 says fal only on approved exact text — batching
all 118 now risks re-spending takes on lines Hadi later rewords;
per-unit also spreads the listening QA and lets Unit 7's delivery prove
the route (reference, settings, format) before 105 more beats depend on
it. Placeholder timings already let every scaffold start in parallel, so
per-unit narration is not on the critical path of anything except that
unit's timing pass.

Per unit, the block is:

1. **Request table** (Ravi, ~30–45 min for 13–16 beats): exact locked
   text per beat, stress/intent note, target speech seconds
   (syllables ÷ 5.0 + 0.5 s/sentence), settings (house baseline, per-line
   overrides only with reason), candidates 3 (5 for questions, coinages,
   <5-word lines, foreign words), "say as" respellings in their own
   column. Diff every line against `TRANSCRIPT_LOCKED.md` mechanically
   first; batch any wording change Hadi wants **before** requesting.
2. **Generation** (whoever holds fal access): minutes of compute per unit
   at 3–5 candidates/beat; elapsed time is the other party's turnaround,
   which is the real schedule risk under Q1b. Under Q1a (Ravi runs fal),
   allow ~30 min including candidate downloads and hashing.
3. **Selection + receiving QA** (Ravi, ~45–60 min per unit; the dominant
   cost): SHA-256/format check; ASR diff exact (digits-for-words OK);
   pace 4.8–5.4 syl/s, fail >5.5; sentence gaps 0.4–0.7 s; pitch range
   ≥7.5 st; listen to every pick for clipped onset, tail mumble, breath
   clicks, ghost syllables, stress on the noted word; loudness gain to
   −23.0 LUFS target (gain recorded, not baked; true peak ≤ −1.0 dBTP);
   neighbours compared so the unit sounds like one sitting. Rejects go
   back as new seeds, never time-stretch.
4. **Word timings + lock** (Ravi, ~20 min): word onsets from ASR checked
   against waveform; `approved.json` written for the unit; cue/word
   files updated; pause list set from the researched table
   (`kit/timing.py`: sentence 0.70–0.95 s, idea/section shift 1.1–1.5 s,
   rhetorical question ~1.6 s) by moving whole takes, silence only.
5. **Hadi ear-check** in the real unit video with music (Rule 0), as part
   of the unit delivery — not a separate audio clip.

Whole tail at that rate: 8 units × ~1.5–2 h Ravi time ≈ **12–16 h spread
across the eight builds**, plus generation turnaround. One whole-tail
batch would save repeated setup (~1–2 h) but concentrate ~8 h of
listening QA and risk rework on reworded lines; not recommended unless
Q1b makes per-unit turnaround slow.

**QA specifics to carry over:**

- **Pronunciation watch-list:** Unit 9 foreign words (bateau, Boot, fune,
  ghayegh, casa/barco precedent — anglicised is acceptable for an English
  narrator, respell in request text only, e.g. `KAH-sah`); coinages
  (`boatness`, `houseness`, standalone `ness` — never quoted/capitalised,
  always inside a sentence); numbers spelled as spoken ("twelve
  thousand", "hundreds of thousands"); Unit 14 invitation lines. These
  get 5 candidates and Hadi's ear at delivery.
- **Pauses:** exact lengths placed by us after generation (whole-take
  moves in Blender production), researched table above; sentence gaps
  inside a take 0.4–0.7 s are the model's, checked not edited, except
  silence insertion at a low-energy boundary with 6–10 ms feathers if a
  gap must change (proven method, last resort).
- **Loudness match to Units 1–6:** per-take gain to −23.0 LUFS /
  ≤ −1.0 dBTP cap as above; unit mix −14.5…−14.8 LUFS integrated;
  voice-above-music spot-checked at joins (Units 3/5 precedent: flag
  spots where music sits within ~10 dB of quiet word endings).
- **Never:** time-stretch, denoise, limit individual takes, join takes
  from different seeds mid-sentence, swap the reference, ship a Ravi
  placeholder as Hadi, or put the reference/provider ids in shared docs
  or the viewer snapshot. Chatterbox output carries an imperceptible
  watermark — harmless, leave it.

## 4. Decisions only Hadi can make (full context)

**Q1 — Who runs the clone, and with what access?** Units 7–14 have locked
words (118 spoken beats, ~12 minutes of narration) but no takes in your
cloned voice. Units 1–6 were made by Codex on fal.ai from your approved
reference recording, which Codex holds; I have no fal access and no copy
of the reference, so I cannot generate takes today. Options:
(a) you give me fal access through the secure credential setup plus the
reference recording, and I run the identical recipe myself (recommended
if you're comfortable with the reference living in the private production
copy — it stays out of shared docs and the public snapshot, as before);
(b) Codex/ChatGPT runs the batches from request tables I write, exactly
as Units 1–6 (no new access for me; schedule depends on their
turnaround); (c) you record the 118 lines yourself (most work for you,
and a real-voice tail would sit next to a cloned-voice head). Cost is
under a couple of dollars either way; this is about access and trust,
not money.

**Q2 — Per-unit or whole-tail batch, and wording freeze.** The Dec 13
lock lets wording adjust in each unit's visual pass with your approval.
If we generate all 118 beats now and you later reword a line, that take
is re-spent (your Rule 0: fal only on approved exact text). Options:
(a) per-unit batches as each build starts, Unit 7 first (recommended —
proves the route on 13 beats, wording can still move per unit);
(b) whole tail in one batch now, accepting re-spend on any reworded
line, in exchange for exact lengths for music-restart planning.
Recommendation: (a), unless Q1b makes each batch slow to turn around.

**Q3 — ASR tooling.** Checking takes word-for-word needs a speech
recogniser; the one used before (faster-whisper) isn't installed in this
workspace. Options: (a) I install it once (small, local, no audio leaves
the machine; recommended); (b) use fal's whisper endpoint (only if Q1a
gives me fal access; audio goes to fal, as generation already does).
Either way the check itself is not optional — it's how a mispronounced
or hallucinated word gets caught before you hear it.

**Q4 — Foreign-word pronunciation (Unit 9).** B086 names bateau, Boot,
fune and ghayegh. The English clone will anglicise them, as it did
casa/barco earlier. Options: (a) keep locked spellings, respell only in
the generation request if a take sounds wrong, and you check Unit 9 by
ear at delivery (recommended); (b) tell me now how each word should
sound. Flagged because this is exactly the fault only your ear catches.

**Q5 — Chapter titles and end-card wording** remain open from the audit
(Units 8–14 titles; Unit 14 subscribe/follow invitation). They don't
block narration except Unit 14's spoken invitation lines, which should
be final before its batch is requested.
