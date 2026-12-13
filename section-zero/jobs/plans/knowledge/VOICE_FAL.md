# VOICE_FAL — making Hadi's cloned voice well (read before ANY audio job)
Knowledge doc · source study `plans/observe/OBS_fal-voice.md` (P038/J0050, 2026-12-11) · edit in place when a delivery teaches something new.

> **FINAL RUN ONLY (Hadi 2026-12-13 17:32):** no clone takes for ANY line, locked or not, until Hadi calls the final run — transcripts can still change. Ravi TTS everywhere until then. m-muse-015 (Unit 5) cancelled as m-muse-016; row 21755 parked waiting_for FINAL-RUN. No HQ request to Codex for fal takes before the final run.
## Rule 0
 — fal only for FINAL (Hadi 01:17 EST, firm)
- fal (Hadi's cloned voice, made by Codex) is spent **only on exact text Hadi has approved**.
- Drafts, wording reviews, A/B tests, timing tests, placeholders = **Ravi's own TTS** (`/opt/hatch/bin/tts speak --output <f> --text "<line>"`), as plain audio or a basic captioned clip. Name placeholders exactly like the real take (`<beat>_voice.wav`) so the clone is a one-for-one asset swap.
- Any clip shown to Hadi for an audio check = the real beat in motion from our player, continuous music, change in context, one version, captions/header, watched and listened to by Ravi first (AGENTS "EAR-CHECKS ARE THE REAL VIDEO").
- Workers never post to HQ; only Ravi requests fal takes.

## House recipe (what works for this voice)
Endpoint `fal-ai/chatterbox/text-to-speech` (classic English), approved Hadi reference (`approved-unit-one-voice.mp3`, held by Codex — never swap it).
| setting | house value | move it when |
|---|---|---|
| exaggeration | **0.62** (0.58–0.72) | flat → +0.05…0.08; rushed or over-acted → −0.05 |
| cfg | **0.30** (0.27–0.35) | rushed → 0.27; drifting/slurred → 0.35 |
| temperature | **0.70** | artefacts → 0.6; monotone across seeds → 0.75 (never >0.8) |
| seed | fixed per take, recorded | new seed = new prosody; prefer seeds over parameter guessing |
| candidates | **3 seeds per line** (5 for coinages, questions, lines <5 words) | — |
No `speed` parameter exists; never time-stretch. Long take → new seed, −0.05 exaggeration, or shorter text; otherwise the plan absorbs it.

## Writing the line for the model
- One or two full sentences per request, ≤250 characters; single standard punctuation; no `...`, `!!!`, `?!`, quotes, digits or symbols.
- Numbers spelled as spoken ("twelve thousand").
- Lines under ~5 words: generate with the neighbouring sentence and cut at the boundary.
- Pauses: write a full stop; exact pause lengths are placed by us (separate clips in JSON, or silence inserted at a low-energy boundary with 6–10 ms feathers) — never ellipses.
- Stress: put the focus word last in its clause or after a comma; CAPS on at most one word per line, with a written reason; always state the intended stress in the note.
- Coinages/pronunciation: write `boatness`, `houseness`, `ness` as plain lowercase words inside a sentence; respell only in the request text if ASR shows a miss (e.g. `KAH-sah`), never in our transcript.
- No paralinguistic tags (`<sigh>` etc.).

## HQ request template (copy into the message to Codex)
```
Voice: Hadi clone, fal-ai/chatterbox/text-to-speech, approved reference (unchanged).
Baseline: exaggeration 0.62, cfg 0.30, temperature 0.70; per-line overrides below.
Per line: generate N candidates (different seeds), pick by the criteria, deliver the pick + seeds of all N.
Selection criteria, in order: transcript exact · no ghost syllable/breath click/clipped onset/tail mumble · stress on the noted word · speech ≤ target · pace 4.8–5.4 syllables/s on the speech span (never above 5.5), sentence gaps 0.4–0.7 s · matches neighbours.
Delivery: one WAV per line, <beat>_voice.wav, mono 48 kHz 24-bit (from 24 kHz native, no other processing), head/tail silence 50–150 ms, no time-stretch/denoise/limiting, SHA-256 + duration + seed + settings per file in a delivery note, reply in HQ with reply_to.

| beat | text exactly as spoken | intent / stress note | target s (speech ≤) | exag | cfg | seeds N |
|---|---|---|---|---|---|---|
| B0xx | … | e.g. "curious, land on *direction*; slight lift on the question" | 5.6 | 0.62 | 0.30 | 3 |
```
Request-text respellings (if any) go in an extra column "say as", never replacing the transcript text.

## Receiving takes — our checklist (AUD-V)
1. SHA-256 matches the note; format mono 48 kHz 24-bit.
2. ASR (faster-whisper small.en, `local_files_only`, pass the decoded array) diff vs transcript = exact (digits-for-words like "1"/"One" are fine).
3. Duration of speech (first→last word) ≤ target; pace and pauses with `plans/jobs/J0050-fal-voice/analyse_takes.py`.
4. Loudness match to neighbours (place by speech onset; gain in JSON, not baked).
5. Artefacts by listening: onset clipped, tail mumble, breath clicks, doubled syllable.
6. Stress on the intended word — Ravi listens in the real beat; Hadi's ear-check is the real video clip (Rule 0).
7. Record take, seed, settings and verdict in the job doc; update this file if something new was learned.

## Measured house pace (delivered takes)
Pace check (corrected 2026-12-11 J0064 after Hadi heard B032-01/B033-01 as "unnaturally fast"): measure **syllables per second over the speech span** (energy above peak −50 dB, pauses ≥0.15 s removed), not words/s over the file — the old 3.1–3.7 w/s band counted head/tail silence and passed B032-01 (really 6.0 syl/s). Takes Hadi approved by ear (B007, B015-02, B027, B030) run **4.8–5.4 syl/s, median 5.2** → band 4.8–5.4, fail above 5.5; sentence gaps 0.4–0.7 s; pitch range ≥7.5 st or try another seed. Target speech seconds for a new line ≈ syllables ÷ 5.0 (+0.5 s per sentence break). Tool: `jobs/J0064-voice-pace/pace.py` (count syllables by hand). Details: `jobs/J0064-voice-pace/MEASURE.md`; older w/s figures: `observe/OBS_fal-voice.md` §6. If a take is too fast: new seed with cfg 0.27→0.25 and exaggeration −0.04; never time-stretch.
