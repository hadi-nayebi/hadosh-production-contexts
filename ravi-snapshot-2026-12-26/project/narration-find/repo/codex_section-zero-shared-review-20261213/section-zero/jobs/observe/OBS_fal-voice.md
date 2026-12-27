# OBS — fal.ai cloned-voice generation (Chatterbox): how it works, how to instruct Codex
Job P038 / J0050 · OBSERVE · 2026-12-11 · Hadi 01:13 EST ("study how FAL works … condense it so every audio job points to it") + 01:17 EST ("fal only for final").
Condensed, practical version: `plans/knowledge/VOICE_FAL.md`. This doc = findings + evidence + sources.

## 0. What we actually use today (evidence from ChatGPT's own recipes, read-only)
- Endpoint **`fal-ai/chatterbox/text-to-speech`** (Resemble AI Chatterbox, classic English 500M checkpoint) with `audio_url` = the approved Hadi reference `approved-unit-one-voice.mp3` (original request `01a23523-…`; URL held by Codex, private — never copy it into docs or prompts we share). Source: `assets-intake/codex-delivery-2026-12-10/Section-Zero-Muse-delivery.md`.
- ChatGPT's per-line recipes (`src/opening-revised/direction/current/voice-recipes.json`, `src/1d-approved/direction/*/voice-recipe.json`, `assets-intake/workshop/voice/takes.json`):
  - `exaggeration` 0.58–0.72 (median ≈0.62), `cfg` 0.27–0.35 (≈0.30), `temperature` 0.68–0.70, **a fixed seed per line** (e.g. 6401…6414, 8650).
  - A written **performance note per line** ("Land on *twice*, then ask the question as a genuine invitation. Give the viewer a viewing interval between each sentence.").
  - Emphasis by CAPS on one word ("asked you to do ONE thing"), with a rule to justify every all-caps word.
  - **Post-hoc silence insertion** between sentences at low-energy boundaries (e.g. +0.40 s, +0.43 s; 6 ms feathers) instead of asking the model for pauses. Alignment with `fal-ai/whisper` word timestamps, checked against the local waveform.
  - Raw model output is **24 kHz** mono (waveform-review.json `sample_rate: 24000`); the "48 kHz 24-bit" deliveries are resampled containers — no extra detail. Fine, but don't call them higher quality.
- ChatGPT's own production rule (src/opening-revised/AGENTS.md): one sentence/one talking point per beat; per-take performance intention, focal stress, phrasing, pacing; vary exaggeration/CFG by dramatic purpose; verify wording, stressed syllables, pauses, sync, intelligibility in the mix; regenerate flattened, rushed or mispronounced takes.

## 1. Parameters (fal endpoint schema) and what they do
| Param | Range / default on fal | Effect | Source |
|---|---|---|---|
| `text` | ≤5000 chars; emotive tags `<laugh> <chuckle> <sigh> <cough> <sniffle> <groan> <yawn> <gasp>` | words to speak | [fal API](https://fal.ai/models/fal-ai/chatterbox/text-to-speech/api), [modelschemas](https://modelschemas.com/schemas/fal/audio/fal-ai/chatterbox/text-to-speech) |
| `audio_url` | URL (default is a demo voice!) | voice/style/tone reference = the clone | fal API |
| `exaggeration` | 0–1, **default 0.25 on fal** (upstream default 0.5) | expressiveness/emotional intensity; **higher also speeds speech up** | fal API; [Resemble README tips](https://github.com/overtm/resemble-ai.chatterbox) |
| `cfg` | 0.1–1, default 0.5 | classifier-free guidance = "pace weight": lower → slower, more deliberate pacing and less pull toward reference speed; 0 removes accent transfer for cross-language | README tips; [Resemble docs index](https://docsearch.algolia.com/mcp/docs/repo/resemble-ai/chatterbox); [fal multilingual schema](https://fal.ai/models/fal-ai/chatterbox/text-to-speech/multilingual/api) |
| `temperature` | 0.05–2, default 0.7 | sampling randomness: higher = more varied prosody, more risk of artefacts | fal API |
| `seed` | int, 0 = random | fixed seed + identical inputs → identical audio ("should always generate the exact same audio file") | fal API |
| `enable_safety_checker` | default true | content check | fal API |

Upstream guidance (Resemble README, identical across forks): defaults `exaggeration 0.5 / cfg_weight 0.5` work for most prompts; fast reference speaker → `cfg ≈0.3`; expressive/dramatic → `cfg ≈0.3` + `exaggeration ≥0.7`, because higher exaggeration speeds speech and lower cfg compensates. ChatGPT's 0.62/0.30 recipe sits exactly in that "expressive but deliberate" band — **keep it as the house baseline**.
Caveat: on the *multilingual* checkpoint exaggeration is reported nearly inert ([community notes citing resemble-ai/chatterbox#355](https://github.com/hafley66/claude-research/blob/HEAD/skills_archive/mlx-audio-tts/nsfw-community-notes.md)) — stay on the classic English endpoint.
**There is no `speed` parameter on the fal endpoint.** Never time-stretch to fit; re-generate (different seed, lower exaggeration, or shorter text) or let the plan absorb the length.

## 2. Reference audio
- 5–10 s of clean speech, WAV preferred; more than ~10 s is not better ([NVIDIA NVIGI Chatterbox guide](https://docs.nvidia.com/ace-for-games/chatterbox-tts/programming-guide-tts-chatterbox.html), [model card](https://docs.nvidia.com/ace-for-games/chatterbox-tts/nvigi-chatterbox-model-card.html)).
- Reference must match language (else accent inheritance; cfg 0 mitigates) (README).
- The model copies the reference's style and tone (fal schema), so one approved reference keeps every line consistent. **Never swap the reference mid-video**; if Hadi wants a different energy, change exaggeration/cfg, not the reference.

## 3. Text preparation (biggest lever on intonation)
- Complete, grammatical sentences with standard single punctuation; avoid `!!!`, `?!`, `...` (garbled audio risk) ([NVIDIA guide, "Known limitations: input text quality"](https://docs.nvidia.com/nvigi-sdk/1.7.0/docs/ProgrammingGuideTTSChatterbox.html)).
- Very short inputs (<~5 words, e.g. "Yet both are boats.") are the most artefact-prone: weak end-of-utterance detection, extra mumble after the last word (NVIDIA guide). Mitigation in our pipeline: generate the short sentence together with its neighbour sentence and cut at the low-energy boundary (ChatGPT already did this for B032-05), or accept more candidates.
- Keep each request to one or two sentences, ≈100–250 characters; long inputs hallucinate, skip or repeat words ([practitioner guidelines](https://github.com/j110/dreamweaver-backend/blob/HEAD/docs/AUDIO_GENERATION_GUIDELINES.md); [FreakyJolly guide troubleshooting](https://freakyjolly.com/chatterbox-tts-guide/): "repeats or invents words → split text into sentences").
- Pauses: don't rely on ellipses (also Coqui guidance in the community notes); write a full stop or comma, and place exact pause lengths **after** generation by inserting silence at word boundaries (ChatGPT's proven method). In our system that is better still as two clips placed in JSON.
- Numbers spelled out as spoken ("twelve thousand", "twelve thousand two hundred eighty-eight"); no digits, symbols or abbreviations.
- Emphasis: Chatterbox has no SSML. Levers that work: word order (stressed word last in the clause), a comma before the focus word, sentence break, and sparing CAPS on one word (ChatGPT practice, justified per word). Verify stress by ear; it is not guaranteed.
- Pronunciation: respell only in the request text, never in our transcript. Proven pattern: write coinages as one ordinary word (`boatness`, `houseness`) and check ASR; if the model splits or stresses wrong, try hyphenless respelling (`BOAT-ness` in caps on the first syllable) or a comma-free short sentence. Foreign words (`casa`, `barco`) on the English model come out anglicised — acceptable for an English narrator; if wrong, respell (`KAH-sah`). Tokens said as words: "ness" alone may be read as "N-E-S-S"; write "ness" in a sentence ("and the ness step"), never quoted or capitalised.
- Paralinguistic tags (`<sigh>` etc.) — never in narration.

## 4. Seeds, candidates, selection
- Seed makes a take reproducible; record it per take (ChatGPT does). Different seeds = different prosody at the same settings; the cheapest way to get better intonation is **3 candidates per line** (3 seeds) and pick, rather than tuning parameters blindly.
- Selection criteria (in order): transcript exact; no artefact (ghost syllable, breath click, clipped onset, tail mumble); focal stress on the intended word; speech length ≤ target; pace within house band (§6); consistency with neighbour lines.
- Cost note: fal charges per character (≈$0.025 / 1k chars on the base endpoint per [QCut integration notes](https://github.com/quriosity-agent/qcut/blob/HEAD/qcut/docs/task/chatterbox-audio-models/PLAN.md)) — 3 candidates for a 28-line batch is roughly 3 × 3,000 chars ≈ $0.25; Hadi's concern (01:17) is usage on lines that may change, so the rule is **fal only after Hadi approves the exact text**; drafts use Ravi's TTS.

## 5. Known artefacts and safe post-processing
- Artefacts: hallucinated/repeated words on long text; extra audio after very short lines; garbling from odd punctuation; tail cut-off on long text (sources above). Every take passes ASR diff + listen.
- Every Chatterbox file carries Resemble's Perth imperceptible watermark (README) — harmless, survives editing; do not try to remove it.
- Safe: trim head/tail at zero crossings with short fades; gain/loudness normalisation; resample 24→48 kHz; inserting silence at low-energy word boundaries (6–10 ms feathers); cutting sentences apart.
- Harmful: time-stretch/pitch-shift to fit a beat; heavy denoise/EQ on clean TTS; limiting individual takes (the master limiter handles peaks); joining takes from different seeds mid-sentence.

## 6. Our measured evidence (delivered takes, J0050 `analyse_takes.py`)
Script `plans/jobs/J0050-fal-voice/analyse_takes.py` (faster-whisper small.en word timings + autocorrelation F0), raw output `analysis.txt`.

| take | dur s | words | w/s (span) | w/s (excl. pauses) | pauses ≥0.15 s | F0 median Hz | F0 range p5–p95 (semitones) |
|---|---|---|---|---|---|---|---|
| B015-02_voice.wav | 3.04 | 10 | 3.91 | 4.5 | 0.34 | 135.6 | 7.8 |
| B027_voice.wav | 4.8 | 15 | 3.47 | 4.05 | 0.62 | 129.0 | 9.0 |
| B030_voice.wav | 5.64 | 17 | 3.22 | 3.74 | 0.74 | 133.9 | 8.7 |
| B007_voice_language-models.wav | 9.76 | 29 | 3.15 | 3.3 | 0.42 | 139.1 | 8.0 |
| B032-01_voice.wav | 2.96 | 9 | 3.66 | 3.66 | — | 142.9 | 9.0 |
| B032-02_voice.wav | 2.76 | 9 | 3.85 | 3.85 | — | 137.9 | 6.1 |
| B032-03_voice.wav | 3.0 | 8 | 3.33 | 3.33 | — | 140.4 | 7.5 |
| B032-04_voice.wav | 3.16 | 6 | 2.46 | 2.46 | — | 141.6 | 6.8 |
| B032-05_voice.wav | 2.0 | 4 | 2.82 | 3.39 | 0.24 | 144.8 | 8.1 |
| B033-01_voice.wav | 2.68 | 5 | 3.57 | 3.57 | — | 127.0 | 7.7 |
| cutter.wav | 6.76 | 19 | 2.98 | 4.13 | 0.48, 0.26, 0.5, 0.54 | 134.5 | 7.1 |
| pair.wav | 2.44 | 8 | 4.08 | 4.08 | — | 147.5 | 11.3 |
| home.wav | 3.4 | 14 | 4.35 | 5.15 | 0.5 | 135.6 | 8.7 |
| moves.wav | 6.31 | 19 | 3.25 | 4.17 | 0.72, 0.56 | 145.5 | 11.3 |

Chatterbox deliveries B007–B033 (10 takes): **pace median 3.40 words/s over the speech span (p25–p75 3.15–3.66)**; slowest B032-04 2.46 (6-word line), fastest B015-02 3.91. Sentence gaps 0.34–0.74 s (median ≈0.5 s). Pitch: median F0 127–145 Hz; range p5–p95 **6.1–9.0 semitones, median ≈7.9**; the flattest takes (B032-02 6.1 st, B032-04 6.8 st) are short declaratives — the ones most worth a second seed. Older workshop takes with ChatGPT's inserted silences (cutter/moves) show 0.26–0.72 s gaps and the widest ranges (11.3 st) — the inserted pauses are what made them feel deliberate. All transcripts matched (ASR "1" for "One" only).
**House band for checks: 3.1–3.7 words/s; sentence gaps 0.4–0.7 s; F0 range ≥7.5 st (below → try another seed if the line should be lively).** Pitch figures are a simple autocorrelation estimate — relative, not absolute.

## 7. Is Chatterbox still the right model?
- Pros: our approved clone already exists on it; consistency across 100+ lines matters more than marginal gains; exaggeration+cfg give the expressive-but-deliberate control we need; seeds give reproducibility.
- Alternatives on fal: `resemble-ai/chatterboxhd/text-to-speech` (exaggeration 0.25–2, `high_quality_audio` upscales to 48 kHz) ([schema notes](https://github.com/interactive10/getaiapi/blob/HEAD/kiani/skills/providers/fal-ai/resemble-ai-chatterboxhd-text-to-speech/SKILL.md)); `fal-ai/chatterbox/text-to-speech/turbo` (faster, tags, no cfg); ElevenLabs v3 / Qwen3 clone (different voice engines — switching would change Hadi's voice) (QCut notes).
- Risk: Resemble retired Chatterbox as research in Aug 2026 (no further updates) ([FreakyJolly](https://freakyjolly.com/chatterbox-tts-guide/)); fal still serves it. **Recommendation: stay on `fal-ai/chatterbox/text-to-speech` for this video**; an A/B of ChatterboxHD with the same reference (one line, 3 seeds) is the only switch worth testing, and only if Hadi asks for more fidelity.

## 8. Gaps / honesty
- fal API page and schema read directly (crawled 2026-12-11 06:14 UTC); Resemble tips read from README copies in forks/mirrors and the docsearch index, not the resemble-ai repo page itself; NVIDIA/practitioner pages are guidance for related builds, not fal's server.
- Emphasis/pronunciation tricks are practice-based, not documented by Resemble — must be confirmed by ASR + ear per line.
- Pitch numbers are a simple autocorrelation estimate, good for comparing takes, not absolute prosody analysis.
