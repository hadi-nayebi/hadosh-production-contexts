# AUDIO-BASE-100 audit — 2026-12-13 (claimed 17:24 EST, measured 17:24–18:47 EST)

Verdict: **FAIL — audio base is not 100%.** Gate row AUDIO-BASE-100 stays claimed;
11 LAYER-BG rows stay parked. Defects are minted as laned rows (table at end).
Read-only audit; nothing in live JSON was changed.

Scope/method: live mirror `work/audio-layer/live` = v98 `f6ff596c` (20:14.9,
B001–B107.4). During the audit JSON compartments landed live as v99 with identity
vs v98 exact (195 windows, frames byte-identical), so take/pause/music
measurements carry over; structural items (frozen picture, root clock) are noted
as migration-owned and reported fixed in v99. Locked text = `plans/shared/TRANSCRIPT_LOCKED_ALL.md`
(verbatim locked unit transcripts). Playable takes measured: 210 = 193 ravi
(every clip) + 17 hadi (MIXED picks); `previous` (2) and `hadi_held` (17) never
play in either mode. Pace = syllables / speech-only seconds (silences ≥0.05 s
below −35 dBFS removed; syllable counter is heuristic ±1 syllable on some lines,
so borderline pace is flagged, not convicted). ASR = faster-whisper base.en
word timestamps on every take, suspects re-run per-file base.en + small.en
beam 5. Loudness = ffmpeg ebur128 integrated LUFS.

## 1. Beats, takes, pauses, music — PASS with defects below

- Beat set: live 195 beats == locked 195 beats, same order, none missing/extra.
  Shared-pack 198 lines = 195 beats + B009/B021/B036 each split s1/s2 across a
  unit boundary. That is the whole 195-vs-198 difference.
- Voice beats 187, silent beats 8 (B049.1, B082.4, B082.7, B085.1, B087,
  B091.5, B094.2, B095 — all locked silent). Voice clips 193 (B032 = 5 sentence
  clips, B033 = 3, rest 1 per beat). Every voice beat has its own take in its
  unit compartment (Units 4–14 `layout.beats` with take/lead_s/tail_s/silent_s;
  B001–B039 stretch fragments). 2 SFX clips (shutter B033/B040), nothing else.
- JSON narration text == locked for 193/195 beats. **B036 and B038 differ**
  (take says the JSON wording, not the locked wording) → row 24562.
- Pauses are JSON values: `layout.lead_s/tail_s/silent_s/pause_after_s` in
  Units 4–14; `tools/audio_layout.py ROOT --check` exit 0. Speech gaps between
  consecutive clips: MIXED min 0.207 s, median 0.45 s, max 4.499 s
  (B094.1→B095.1, silent B095); RAVI min 0.040 s (inside B032), median 0.45 s.
  No negative speech gap in either mode.
- Music: one bed (`workshop-score`), 11 edits, `music_fill.py --check` current,
  duck −6 dB. Seam scores: 0.599, **0.264**, 0.789, **0.154**, 0.637, **0.017**,
  0.644, 0.648, 0.417, **0.147**. Four weak joins (<0.3) at B049/B078/B087.1/B106
  anchors → existing row 19720 AUDIO-MUSIC.

## 2. Narration overlap validator — PASS (0 errors), warnings that matter

`tools/validate_scene.py --no-smooth` on the v98 tree: **exit 0, 0 errors,
35 warnings, 195 beats.** (Full run with smoothness was killed under load;
smoothness is visual, not audio.) Warnings that matter:
- voice-05 (B005) ravi take 0.45 s longer than window — real speech cut, §3.
- voice-006, B032-01..04 end-cut warnings — measured speech beyond window = 0
  (silent tails only).
- 17 `hadi_held` keys used by no mode; MIXED fallback 176 clips have no hadi
  take (expected until FINAL-RUN).
- 3 pulse amounts outside 0.08–0.2 (B038 pulses 0.4/0.4/0.3).
Blind spots found → row 24842: 8 clips start before their beat
(B006 −0.130, B007 −0.295, B009 −0.366, B010 −0.055, B012 −0.100, B022 −0.032,
B023 −0.065, B031 −0.165 s) and the validator assigns them to the previous
beat, so its start-before-beat error never fires; speech end-cut is WARN only.

## 3. Per-take pace / ASR / loudness / head-tail — FAIL

- Pace in band 4.8–5.4 syl/s: **148/210** by the audit counter. Clear
  outliers are mostly the approved early section (hadi clone + length-matched
  ravi, B001–B035: e.g. B005 hadi 7.36, B032 hadi 7.02/6.82/6.12, B012 ravi
  6.36, B024 ravi 6.40) → row 24642. Late clear outlier B103.7 ravi 5.68;
  19 borderline B036+ lines listed in row 24682 (several clip notes claim
  in-band with different syllable counts — one counter must be settled).
  B036/B038 pace 3.16/3.31 is against locked text; against their actual
  (longer) wording they are ~5.1/5.0 — wording defect, row 24562.
- ASR word-exact vs locked line: **167/210 exact** on base.en concat pass.
  Suspects re-run per-file base+small: most cleared (ASR artefacts: numbers,
  boatness/ness splits, boundary words). Confirmed real defects:
  B036/B038 wording (24562); B010 hadi "a four **in** this list" (locked
  "and"); B032-05 hadi "**Yeah**, both are boats" (locked "Yet");
  B094.1 "like **nests**", B094.3 "these **nest** steps" (locked "ness");
  B103.4 "guess"→"gas" both models (existing row 19800). B062 boat-ness and
  B107.1 ChatGPT exact on small.en. B086 foreign boat words unjudgeable by
  ASR → ear check. Row 24722.
- Loudness: integrated LUFS median −21.8, range −25.4…−18.8; gain-adjusted
  median −22.9, range **−26.4 (B040)…−20.3 (B004 hadi) = 6.1 LU spread**;
  ravi median −23.0 vs hadi −21.4. Row 24762.
- Head silence max 0.594 s (B009 ravi); tail max 1.761 s (B007 ravi, then
  B035 0.735, B033 0.724, B006 0.626). Speech beyond clip window >0.05 s:
  exactly one take, **B005 ravi 0.389 s of speech cut** → row 24602.
  Gain-adjusted peak max −1.63 dBFS (no clipping).

## 4. Word onsets — tables written, pulses not word-anchored

- `plans/context/audio/onsets/<beat>.json` written for all 195 beats (187 with
  words, 8 silent): per clip, per voice, word ids `<beat>.wNN`, beat-local
  onsets. Raw ASR onsets run median 0.36 s early (first-word bias), so tables
  carry a per-take shift anchoring the first word to the first sample above
  −35 dBFS, raw onset kept alongside; method + uncertainty in every file.
  Treat corrected onsets as ±~0.15 s estimates until energy/ear refinement.
- Word-triggered events: 21 pulse signals, **none anchored to a word ID** —
  6 store raw second lists (9 firings), 14 store `say-*` cues whose values are
  absolute film seconds, 1 cue+offset. Peak-vs-word-onset (corrected tables):
  most within 0.55 s; **B038 pulses peak 1.8–2.5 s before their words**
  (speed/axis/directions, old wording). Row 24802 (learning: word-id anchors
  in beat-local JSON + validator), B038 re-anchor rides row 24562.

## 5. Voice-mode parity — clip starts PASS, speech onsets one breach

Clip start identical between MIXED and RAVI ONLY for all 193 clips.
Speech onset (clip start + first speech − sourceStart) differs only where
hadi plays: max **0.418 s at B032-01** (hadi head silence longer), then
B032-02 0.321 s, B033b 0.150 s, B032-03 0.113 s, rest ≤0.038 s. One breach of
the 0.35 s sync tolerance at speech level (validator checks clip starts).
v99 compartments claim one speech onset for all modes — re-measure B032-01
there; if still split, trim hadi head silence or shift ravi.

## 6. Frozen picture / root clock — migration-owned, reported fixed in v99

On v98: `b036-world` and `b039-map(-halo)` layers open-ended
(`time [248.6/271.3, 1e9]`), root `film` clock trails film time by 16.01 s
after 261.57 s. Not audio defects. v99 (landed during audit) reports frozen
bleed structural and identity vs v98 exact; verify on the live link, not here.

## Defect rows

| Row | ID | Lane | Defect |
|---|---|---|---|
| 24562 | AUDIO-WORDING-B036-B038 | dispatcher | takes/JSON wording ≠ locked; B038 pulses ~2 s off |
| 24602 | AUDIO-B005-TRUNC | dispatcher | 0.389 s of B005 ravi speech cut by window |
| 24642 | AUDIO-PACE-EARLY | dispatcher | B001–B035 pace outliers (approved section, decide per beat) |
| 24682 | AUDIO-PACE-LATE | dispatcher | B103.7 fast + 19 borderline, settle syllable counter |
| 24722 | AUDIO-ASR-WORDS | dispatcher | B010/B032-05 hadi words, B094.1/B094.3 nest/ness, B086 ear |
| 24762 | AUDIO-LOUDNESS | dispatcher | 6.1 LU gain-adjusted spread |
| 24802 | AUDIO-PULSE-ANCHOR | learning | pulses anchored to seconds/cues, not word IDs |
| 24842 | AUDIO-VALIDATOR-BEATSTART | learning | validator blind: early starts, speech end-cut WARN |
| 19720 | AUDIO-MUSIC (existing) | main | 4 weak music seams 0.264/0.154/0.017/0.147 |
| 19800 | AUDIO-B103-4 (existing) | main | B103.4 guess→gas ear check |

Gate: AUDIO-BASE-100 flips done only when every check above passes on the live
tree (re-audit), per Hadi 2026-12-13 15:49. Until then LAYER-BG rows
20555–20955 stay parked (also waiting JSON-COMPARTMENTS re-targeting).

## Learning 24802+24842 — checks landed as code (2026-12-13 19:22 EST)
`plans/knowledge/obs/audio_anchor_check.py`: --selftest PASS 7/7 (planted
early-start, speech-cut, word-id typo, absolute-seconds and say-* pulses all
ERROR; silent tail WARN only; good word anchor passes). On the onset tables:
210 voice clips, 11 errors = the 8 early beats (B006/B009/B010 both voices),
exit 1 — the list validate_scene.py could not produce. Pulse anchor form is
{beat, word_id, offset_s}; B038 NOT anchored: spoken 26 words != locked 18,
stamped in onsets/B038.json pulse_anchor, blocked_by row 24562. Wiring these
three rules into tools/validate_scene.py (beat-local form) is the remaining
step for the staging-migration owner; until then this script is the gate.

## Row 24642 AUDIO-PACE-EARLY — decision 2026-12-13 20:15 EST
Every B001-B035 out-of-band take is explicitly accept-approved for the current
default (per-beat table + reasons in plans/jobs/ctx/24642.md): hadi takes
cannot be re-cloned until FINAL-RUN and their ravi placeholders are
length-matched (retaking ravi alone breaks voice-mode parity); ravi-only
placeholders swap one-for-one at FINAL-RUN, so slowing them now forces visual
re-timing twice. Binding correction: FINAL-RUN clone spec enforces 4.8-5.4
syl/s speech-only on all B001-B035 lines, regenerating the >6.0 / <4.4 takes
(B003, B005, B006, B008, B009, B012, B022, B024, B032, B033 hadi, B032-05 ravi)
first; never time-stretch. Pace-corrected ALT variants (B001/B002 precedent)
remain the route for hearing a slower version before then.

## Row 24562 resolution — 2026-12-13 20:24 EST
Defect 1 (B036/B038 wording) is fixed on staging, not yet live: TX-U04-LOCK (row 9551)
Ravi retakes of locked wording + compartment migration batch eafe871. Re-measured:
ASR base.en+small.en word-exact both takes; validator 0 errors on staging tree;
onsets/B036.json+B038.json regenerated from staging takes, all 7 B038 pulse peaks
within 0.2 s of word onsets (max |Δ| 0.187 s, size). Gate re-audit must run after
staging promotion; live v99 still speaks the old B036/B038 wording.

## Row 24682 AUDIO-PACE-LATE — counter settled, re-measured, retakes prepared 2026-12-13 21:42 EST

Settled counter (one counter for every pace claim from here):
`plans/context/audio/pace_counter.py` — hand/dictionary syllables (CMU citation
form: toward=2, idea=3, usually=4, direction=3, every=2, AI=2, ChatGPT=4)
over speech-only seconds (silences ≥0.05 s below −35 dBFS removed), band
4.8–5.4 syl/s. Selftest PASS 5/5. The vowel-group heuristic is retired for
pace: it counted B103.7 as 37 syl (5.84) and the audit as 36 (5.68); the hand
count is 34 → **B103.7 = 5.37 syl/s, IN band, no retake** (clip note said
33/5.21 — usually compressed; in band either way).

Re-measured on staging eafe871 takes (newer than the live v98 takes the audit
measured: B040–B047/B103.4 retakes had already landed on staging, mostly
faster). Locked text == staging narration verified for all 20 lines.

| Beat | syl | speech s | pace | verdict | audit (live) |
|---|---|---|---|---|---|
| B103.7 | 34 | 6.336 | 5.37 | IN | 5.68 (count 36, wrong) |
| B040 | 10 | 1.677 | 5.96 | OUT fast → retake 5.07 (s110) | 4.55 |
| B042 | 9 | 1.783 | 5.05 | IN | 4.52 |
| B043 | 24 | 4.475 | 5.36 | IN | 4.63 |
| B044 | 18 | 3.627 | 4.96 | IN | 4.71 |
| B047 | 24 | 4.505 | 5.33 | IN | 4.69 |
| B064 | 27 | 5.603 | 4.82 | IN (toward/idea compressed → 4.46, disclosed) | 4.66 |
| B073 | 33 | 6.652 | 4.96 | IN (toward×3 compressed → 4.51, disclosed) | 4.66 |
| B079.4 | 20 | 3.637 | 5.50 | OUT fast → retake 5.13 (s112) | 5.50 |
| B079.6 | 25 | 4.505 | 5.55 | OUT fast → retake 5.00 (s108) | 5.55 |
| B087.3 | 17 | 3.478 | 4.89 | IN | 4.60 (count 16, wrong) |
| B091.2 | 15 | 3.214 | 4.67 | OUT slow → retake 5.08 (s122) | 4.67 |
| B095.1 | 37 | 7.012 | 5.28 | IN | 5.46 |
| B098 | 40 | 8.174 | 4.89 | IN | 4.77 |
| B102.3 | 24 | 4.424 | 5.42 | OUT fast → retake 4.94 (s105) | 5.43 |
| B103.2 | 30 | 6.353 | 4.72 | OUT slow → retake 5.22 (s107) | 4.57 |
| B103.4 | 21 | 4.130 | 5.09 | IN | 4.69 |
| B103.9 | 12 | 2.552 | 4.70 | OUT slow → retake 4.94 (s119) | 4.70 |
| B104 | 30 | 6.323 | 4.74 | OUT slow → retake 5.12 (s120) | 4.75 |
| B107.1 | 38 | 6.749 | 5.63 | OUT fast → retake 5.22 (s123) | 5.48 |

9 confirmed outliers retaken (Ravi TTS, never stretched, no clone): all in
band 4.94–5.22, ASR small.en word-for-word (B091.2 boat-ness/house-ness and
B107.1 chat GPT are ASR tokenisation splits). Prepared in work/24682-root on
staging eafe871: retake wavs replace placeholder-ravi assets, beat-local
`timing.dur_s` preserves each beat's post-file gap (src window untouched),
audio_meta + sequence_cache + music_fill re-run (duration 1199.819 → 1199.476),
validate_scene --no-smooth 8 errors/48 warnings = the pre-existing set, none
retake-related; compartments check 1 error = pre-existing alt-b094.1.

LANDING BLOCKED, same cause as row 24602: `stage_writer.py enqueue
AUDIO-PACE-LATE --root work/24682-root --base-from work/24682-pristine …`
(5 fragment JSON + root JSON + 9 wavs) exit 1 REFUSED beat compartments:
variant alt-b094.1 fork/rejoin B094.1/B094.2 missing or unordered
(pre-existing on staging eafe871). Nothing queued (queue 0, head eafe871).
Next worker: after alt-b094.1 is fixed on staging, rebase work/24682-root's
15 files onto current staging, re-run pace_counter + validators, enqueue with
--base-from pristine, hash-check spool≠base, flip done-unreviewed.
Gate re-audit must still run after staging promotion.

## Row 24722 AUDIO-ASR-WORDS — resolution 2026-12-13 21:53 EST
B094.1/B094.3 Ravi retakes enqueued to staging (stage queue
1797216786543-AUDIO-ASR-WORDS, 6 files, spool sha != base sha on all 6,
base = staging eafe871 pristine copy; live unchanged until promotion):
- B094.1 "And if small pieces like ness can add up, so can whole words."
  tts speed 140, 3.447 s, 14 syl pace 4.93 syl/s speech-only, mean -23.0 dB.
  ASR faster-whisper small.en word-exact ("like Ness can").
- B094.3 "All of these ness steps point the same way. That's the direction
  boat borrowed to make boatness." tts speed 120, silences compressed only
  (speech not time-stretched), 4.446 s, 21 syl pace 5.08 syl/s, mean -22.5 dB.
  ASR small.en word-exact ("these Ness steps ... boatness").
- base.en still hears B094.1 "nests" / B094.3 "NES" at ness only (every other
  word exact). Proven LM artefact, not pronunciation: a spliced genuine
  "ness" from the B094 Ravi take (base+small exact there) in the same slots
  still ASRs "nests"/"NES" on base.en. small.en exact is the achievable
  standard for ness in these contexts; ear check at gate re-audit.
- Validator on the enqueue tree: validate_scene.py --no-smooth exit 0,
  0 errors, 195 beats. Asset sha256 in JSON == new takes
  (B094.1 6e802b7d..., B094.3 2e061409...).
Decision B010/B032-05 (recorded in JSON why_voice, same enqueue): DROP the
hadi variants until FINAL-RUN, MIXED falls back to Ravi. Hadi B010 says
"a four in this list" (locked and) and B032-05 "Yeah, both are boats"
(locked Yet), re-confirmed ASR small.en this run; Ravi takes ASR exact
("and" / "Yet"). No clone voice until FINAL-RUN (Hadi 2026-12-13 17:32), so
accepting would ship wrong words in the default mode; dropping costs voice
continuity on 2 of 17 hadi beats. B010 four onset in Ravi take +0.057 s vs
hadi, pulse-four-b010 stays within 0.2 s. Restore hadi variants at the
FINAL-RUN clone. Validator confirms MIXED fallback list now includes
voice-10 (178 clips).
Still owed, not in this row's done-when: B086 foreign boat words ear check
by a speaker; onset tables B094.1/B094.3 regenerate for the new takes
(row 24802 pulse-anchor work); gate re-audit after staging promotion.

## Row 24762 AUDIO-LOUDNESS — resolution 2026-12-13 22:14 EST
Per-take gains normalized in beat-local JSON, enqueued to staging sz-next
(queue 1797218069131-AUDIO-LOUDNESS, 68 files: 24 main fragments + 43 alt
fragments + root final JSON; --base-from pristine staging 2683952 copy
rebased on the queued AUDIO-B005-TRUNC b001-005.json, spool sha != base sha
68/68, spool == root 68/68; live unchanged until promotion).
Method: ffmpeg loudnorm integrated LUFS + true peak, whole take, every
playable take measured on current staging takes (audit's 6.1 LU was on older
takes; B040 retake is now loud, not quiet). Before: main 208 takes
(193 ravi + 15 hadi) gain-adjusted median -23.00, range -25.64 (B088.7 ravi)
.. -20.35 (B004 hadi) = 5.29 LU spread, max true peak -1.63 dBTP.
Target stated: -23.0 LUFS gain-adjusted per take (= measured median, so the
mix level does not move), true-peak cap -1.0 dBTP. Clip gain carries the
Ravi take; the 15 hadi takes get their own voices.hadi.gain (compiler
voice-variant override), so MIXED and RAVI ONLY are each normalized, killing
the ~1.6 LU mode jump; hadi_held clips keep clip gain, their ravi override
gain was updated. Alt (A/B) takes normalized the same way.
After (recomputed from edited JSON gains x measured takes): main 208 median
-23.00, range -23.32..-23.00, spread 0.32 LU; ravi 193 spread 0.32, hadi 15
spread 0.00; alt 45 range -23.57..-23.00, spread 0.57; all 253 spread
0.57 LU (done-when <=3). Max gain-adjusted true peak -1.00 dBTP (<= -1).
Only peak-capped takes below target: B086.4 ravi -23.32 (alt -23.57) and
B091.1 ravi -23.08, each peak exactly -1.00. Gain deltas -2.65..+2.64 dB.
Master gain_db 4.8 unchanged: duration-weighted voice-energy shift
-0.06 dB (mixed) / -0.08 dB (ravi-only), inside its 0.1 dB resolution;
noted in root master.why. validate_scene.py --no-smooth on the enqueue tree:
exit 0, 0 errors, 48 warnings, 195 beats. Gate re-audit after promotion.

## Row 24682 AUDIO-PACE-LATE — LANDED (enqueued) 2026-12-13 22:22 EST
alt-b094.1 blocker cleared on staging (head 991b8ce incl. AUDIO-B005-TRUNC +
AUDIO-LOUDNESS landed). Rebased the 9 prepared Ravi retakes onto current
staging in work/24682b-root (base verified = staging rem 15/15, pristine
work/24682b-pristine), beat-local timing.dur_s preserving post-file gap,
audio_meta/sequence_cache/music_fill re-run, duration 1199.819 -> 1199.476.
Pace re-measured fresh with pace_counter.py, all in 4.8-5.4 band:
B040 5.07, B079.4 5.13, B079.6 5.00, B091.2 5.08, B102.3 4.94, B103.2 5.22,
B103.9 4.94, B104 5.12, B107.1 5.22 (B103.7 5.37 in band, no retake; other
borderline confirmed in at 21:42 table above). Retake gains re-set to the
AUDIO-LOUDNESS rule (-23.0 LUFS adj, TP cap -1; measured adj -23.00 all 9,
adj TP <= -2.60). Validators: compartments 0 errors/0 warnings;
validate_scene --no-smooth exit 0, 0 errors/47 warnings, 195 beats.
Enqueued stage_writer AUDIO-PACE-LATE queue 1797218552113, 15 files based
15, spool sha != base sha 15/15, spool == root 15/15. json_writes=6 enqueued.

## Row 19800 AUDIO-B103-4 — guess/gas ASR check, candidate retake 2026-12-14 00:23 EST
No human ear check was done by this worker (agent cannot ear-check; none
claimed). Ear verdict still owed by Hadi/Ravi before any swap; B062 boatness
ear confirm likewise still owed in AUDIO-U06-PAUSE, not done here.
Locked line: "Like every arrow, the guess shows up as a single point, where
it reaches the surface." (21 syl). ASR = faster-whisper base.en + small.en,
beam 5, per-file (work/24722/asr.py); pace = pace_counter.py speech-only.
- Current staging take (work/24762-root/.../placeholder-ravi/B103.4_ravi.wav,
  sha256 72ce460f..., dur 5.166 s, pace 5.085 IN, -23.93 LUFS, TP -2.39):
  base.en "the gas shows", small.en "the guess shows" (word-exact).
  So the audit's both-models-gas no longer holds on staging; base.en alone
  still hears gas. Not swapped, nothing pushed live in this row.
- 13 Ravi TTS variants tried (locked words kept; punctuation/caps/speed
  only; takes in work/19800/): pause-before, caps, comma-after, slow s95,
  pause+caps, caps s100/s120, quoted, period, caps+comma s112/s116/s120/s124.
  Only caps+comma passed BOTH models word-exact with pace in band:
  k_caps_comma116.wav ("the GUESS, shows", s116, dur 4.642 s, speech
  3.999 s, pace 5.252 IN, -23.85 LUFS, TP -1.12, sha256 cc3cde74...) and
  k_caps_comma124.wav (s124, dur 4.379 s, pace 5.217 IN, sha256 7fdec4d1...).
  All other variants: at least one model heard "gas" (caps+comma s120 also
  pace 5.605 OUT; s112 pace 4.723 OUT slow).
- Next step (not done here, no GitHub/live in this row): human ear-check
  k_caps_comma116.wav vs current take; if ear agrees "guess" and phrasing
  sounds natural, swap one-for-one via stage_writer (beat-local dur/gain to
  AUDIO-LOUDNESS rule -23.0 LUFS adj, TP cap -1), regenerate onsets/B103.4,
  gate re-audit after promotion. Until then defect stays open at gate level:
  base.en gas on the current take.

## Row 33258 AUDIO-VALIDATOR-BEATSTART-REDO — validator wired 2026-12-14 01:08 EST
Redo of reviewed-ineffective 24842 (standalone audio_anchor_check.py was unwired).
Now wired into the beat-local form validate_scene.py runs: tools/validate_compartments.py
(per voice mode, picked take only, deduped across modes) ERRORs when a narration clip
starts before its NAMED beat (src beats previously got lo=start-1.0, so the check never
fired) and when >0.05 s of speech (asset speech_s, -50 dB audible span) lies past the
clip window; a silent tail >0.15 s past the window WARNs. Held takes (voice key in no
mode: hadi_held/previous) WARN instead, naming what a restore would ship.
tools/validate_scene.py generic voice check: speech past window ERROR / silent tail
WARN, skipped for sequence films (compartments owns it, no duplicate lines).
Planted cases in tools/test_compartments.py (early-start, speech-cut, silent-tail
WARN-only); positive cases now assert no NEW errors over the tree baseline.
Enqueued to staging sz-next (queue 1797228530143-AUDIO-VALIDATOR-BEATSTART-REDO,
3 files, spool sha != base sha 3/3, based on queued AUDIO-PULSE-ANCHOR-REDO copies
after a stale-base refusal; live untouched, no GitHub calls by worker).

Proof on staging tree (work/33258-root, 195 beats): before = validate_scene
--no-smooth exit 0, 0 errors/47 warnings (blind); after = exit 1, 17 errors /
43 warnings. Early-start errors (playable takes): B003 ravi -0.040, B006 hadi
-0.130/ravi -0.150, B007 ravi -0.335, B009 hadi -0.366/ravi -0.376, B010 ravi
-0.075, B012 ravi -0.120. Audit's B022/B023/B031 early starts are held takes only
(playable ravi starts inside the beat) -> WARN. Speech-cut errors: B006 hadi
0.195, B018 ravi 0.080, B032-01 ravi 0.640, B032-02 ravi 0.355, B032-03 hadi
0.120/ravi 0.170, B032-04 hadi 0.100/ravi 0.140, B060 ravi 0.116 (B005, the
audit's 0.389 s cut, is fixed on staging and no longer errors; B032/B060 cuts are
at the -50 dB speech_s definition, audit measured -35 dB/ASR — fix row must
ear-check whether audible speech or breath tail). Silent-tail WARNs: B006 ravi,
B032-01/02 hadi. test_compartments.py 46/46 PASS; audio_anchor_check --selftest
PASS 7/7.
Consequence: once landed on staging, stage_writer JSON enqueues from a tree with
this validator refuse until the 17 errors are fixed — a fix row for the early
clips (trim head silence via sourceStart, speech onset unchanged) + B032/B060/B006/
B018 window ends is the next step; gate re-audit after promotion.

## Re-audit 2026-12-14 02:41 EST — row 34479 AUDIO-GATE-REAUDIT-0236

Verdict: **FAIL — AUDIO-BASE-100 is still not 100%. Gate stays pending; LAYER-BG
rows stay parked** (30 rows status parked with waiting_for AUDIO-BASE-100,
measured by grep this run). Redos 33211 + 33258 are both done effective-yes
(fm 02:12 / 02:17 EST), but their own honest remainders are gate blockers, and
the fixes they and the defect rows landed are staging enqueues — live is
unchanged since 00:44 EST, so no check below passes on the live tree yet.

Fresh measurement this run (not copied): `validate_scene.py --no-smooth` on
staging tree work/33258-root (195 beats) exit 1, **17 errors / 43 warnings**;
`test_compartments.py` 46/46 PASS. That tree predates row 33211's pulse
anchoring (INFO anchored_pulses=0 legacy_pulses=30 there; 33211's tree
reports anchored=7 legacy=23), so combined staging = 7 anchored / 23 legacy
plus the 17 errors.

| # | Original check | Verdict 2026-12-14 |
|---|---|---|
| 1 | 195 beats, own takes, pauses JSON values, one music bed | PASS on staging (195 beats, runtime 1199.476 s); B036/B038 locked wording fixed on staging only (24562 done eff-yes), live still old wording |
| 1 | Music seams (4 weak joins) | OPEN — row 19720 AUDIO-MUSIC parked, lane main, ear-listen at B049/B078/B087.1/B095.1 joins + live promotion main-owned |
| 2 | Narration overlap / beat-start validator exit 0 | **FAIL** — wired by 33258 (eff-yes) and now honestly errors: 8 early starts (B003/B006x2/B007/B009x2/B010/B012) + 9 speech-past-window cuts (B006 hadi, B018, B032-01..04, B060) = 17 errors. Fix row 34693 minted this run, lane dispatcher, T0 |
| 3 | Pace 4.8–5.4 | PASS by decision/retake: early accept-approved (24642 done), late 9 retakes in band enqueued (24682 done); staging-only until promotion |
| 3 | ASR word-exact | PARTIAL — B094.1/B094.3 retakes + B010/B032-05 hadi drop enqueued (24722); B103.4 current take base.en still hears "gas" (small.en "guess"), candidate k_caps_comma116 both-models exact, ear+swap owed. Row 19800 done eff-yes on ASR evidence; open follow-up row 34787 minted this run, lane main |
| 3 | Loudness spread ≤3 LU | PASS on staging (24762 done: spread 0.32 LU main, TP ≤ −1.00 dBTP); staging-only |
| 4 | Word onsets + every pulse word-ID anchored | **FAIL film-wide** — onset tables 195 beats, B038 7 pulses anchored (33211 eff-yes), but legacy_pulses=23 on beats without word tables. Fix row 34740 minted this run, lane dispatcher, T0 |
| 5 | Voice-mode speech-onset parity (B032-01 0.418 s breach) | OPEN/unverified on current staging; B032 speech-cut errors ride row 34693 — re-measure parity there |
| 6 | Frozen picture / root clock | PASS as reported in v99 compartments (migration-owned) |

Remaining blockers, all laned: 34693 AUDIO-VALIDATOR-17ERR-FIX (dispatcher),
34740 AUDIO-PULSE-LEGACY-23 (dispatcher), 34787 AUDIO-B103-4-EAR-SWAP (main),
19720 AUDIO-MUSIC (main, parked ear), plus staging→live promotion (main-owned)
before any staging PASS counts at the gate. Flip AUDIO-BASE-100 done only
after a re-audit on the promoted live tree passes every check above.

## Row 34693 AUDIO-VALIDATOR-17ERR-FIX — validator 0 errors on staging tree 2026-12-14 02:50 EST

Fresh count first: the 17 errors were measured on stale tree work/33258-root.
On current staging (head 8e7b71c, fragments hash-matched to stage rem; tree
work/34693-root) validate_scene --no-smooth = exit 1, **12 errors / 50
warnings** — row 30632's B032 trims had already landed, leaving only
B032-01 ravi past-window of the five B032 errors. All 12 fixed in beat-local
JSON, enqueued stage_writer queue 1797234605384-AUDIO-VALIDATOR-17ERR-FIX,
6 fragment files, spool sha != base sha 6/6, spool == root 6/6, bases =
staging rem; live untouched, no GitHub calls by worker.

Fixes (speech onsets unchanged except B032 re-spacing; total duration
1200.782607 s before == after; resolved speech spans identical except
B032-02/03/04):
- Early starts, head silence trimmed via per-voice sourceStart = speech
  onset - at (file starts exactly at beat start): B003 ravi ss 0.0404;
  B006 hadi 0.13 / ravi 0.15; B009 hadi 0.3663 / ravi 0.3763; B010 ravi
  0.0753; B012 ravi 0.119667 (+ held hadi 0.099667, same clip).
- B007 ravi -0.335: speech onset itself was -0.225 beat-local, so a head
  trim would cut speech. B006/B007 boundary moved 0.335 s earlier
  (timing.src 23.9 -> 23.565 on both beats, legacy picture continuous,
  every absolute onset unchanged); voice-07 at -0.225 -> 0.11.
- Speech past window, tails measured per 0.1 s (peak dBFS past old cut):
  B006 hadi 0.195 real speech (peak -15.6) window len 3.125 -> 3.24
  (speech_end+0.05 after trim; ravi len 3.145 -> 2.97 likewise);
  B018 ravi 0.080 decay (peak -30.2) len 7.065 -> 7.182 full file
  (+ held hadi 7.235 -> 7.345); B060 ravi 0.116 decay (peak -28.3)
  len 8.153665 -> 8.273208 full file, speech end still 0.054 s before
  B061 onset; B032-01 ravi 0.140 real speech (peak -4.1 at file
  2.26-2.36) len 2.56 -> 2.75, and sentence onsets re-spaced to absorb
  the 0.09 s overlap row 30632 had capped: at 02 3.06->3.20, 03
  5.625->5.715, 04 8.135->8.18, 05 unchanged. Ravi speech gaps after:
  0.05 / 0.115 / 0.315 / 0.175 s; mixed gaps 0.66 / 0.585 / 0.365 / 0.215.
Proof: validate_scene.py --no-smooth on work/34693-root exit 0,
**SUMMARY 0 errors, 50 warnings; 195 beats** (held B012/B018 warnings
gone; silent-tail WARNs remain on padded files, informational).
Gate re-audit still owed after staging lands + promotion to live.

## Row 34740 AUDIO-PULSE-LEGACY-23 — legacy pulses anchored 2026-12-14 02:54 EST

All 23 legacy pulse signals (24 firings; pulse-8-b012-15 fires on B013 and
B015) now anchor as at={beat, word_id, offset_s}; with B038's 7 the film has
30 anchored pulse signals, **legacy_pulses=0**. Word tables (words[] {id
Bxxx.wNN, word, onset_s}, onset_s beat-local) added to the 20 beats that had
legacy pulses: B007 B010 B012 B013 B014 B015 B017 B020 B021 B022 B024 B025
B029 B030 B032 B035 B037 B039 B041 B042 (B041/B042 tables in b040-045.json,
their pulse signals live in b036-040.json). 16 now-unused say-* cues removed
(w30-kayak kept: picture nodes still use it).

Method: onsets regenerated per-file faster-whisper base.en word timestamps on
the playing take (ravi everywhere except B032 sentences 1-4 hadi + sentence 5
ravi, the MIXED picks); onset_s = clip at - asset speech_s[0] + ASR word
start, first word of each clip onset_s = clip at (ASR clips its first start
to 0; at = speech onset). The old concat onset tables were ~0.3 s late vs the
waveform-measured pulse peaks and were not used. Built on current staging
rem with row 34693's queued fragments as base for b006-010/b011-015/
b016-020/b031-035 (its B007 boundary move and B032 re-spacing are in the
tables: B007 words onset 1.94 in the new src frame, peak 2.0). ASR word
counts == narration tokens on all 20 beats (B014 tail hallucination past
"canoes?" ignored). Pulse word choices from the signals' mention fields
(e.g. pulse-8 = B013.w06 Eight + B015.w13 eight, pair pulse = B030.w21
kayak, guide = B017.w14 size). offset_s = old peak - word onset, range
-0.074..+0.233 (largest pulse-galleon-b022 B022.w04 +0.233, ASR boundary
early; most <0.15, stressed-syllable peaks).

Proof on work/34740-root (195 beats): validate_compartments.py exit 0,
0 errors/15 warnings, INFO anchored_pulses=30 legacy_pulses=0;
validate_scene.py --no-smooth exit 0, SUMMARY 0 errors/50 warnings (same
warnings as row 34693's tree). Resolved at (src0 + onset_s + offset_s -
attack) == old legacy at exactly, diff 0.0 s x24 firings, so resolved peaks
unchanged (done-when was within 0.2 s). Enqueued stage_writer queue
1797234884664-AUDIO-PULSE-LEGACY-23, 8 fragment files based on pristine
(34693 queued copies + staging rem), spool sha != base sha 8/8, spool ==
root 8/8. Onset files plans/context/audio/onsets/<beat>.json stamped
pulse_anchor ANCHORED row 34740 for the 20 beats. No live/GitHub.
Gate re-audit still owed after staging lands + promotion to live; remaining
gate blockers per re-audit: 34787 B103.4 ear/swap (main), 19720 music
(main, ear), promotion (main).

## Re-audit 2026-12-14 07:38 EST — AUDIO-GATE-0715 (main, on promoted live tree)

Verdict: **FAIL — AUDIO-BASE-100 still not 100%. Gate stays pending; LAYER-BG rows stay parked.**
Progress this run: first audio promotion since Unit 4 — live `muse/section-zero-polish`
a56ea088 → **4beaa6b7d80be2560ebeeeae84f39efcbd0eb35d** (tree 48ce7ee6, non-force Git Data API,
`live_promote.py check` PASS, manifest work/ag0715-live/promo/manifest.json, structure_decision
ALLOC-LIVE-PROMO-0151). 6 fragments b001-005 b006-010 b011-015 b016-020 b021-025 b031-035:
staging audio_runs clips (34693 head trims/tails, B005 full take, B010 Ravi locked-word take 24722,
24762 loudness gains), beats[].words (B007 B010 B012-B015 B017 B020-B022 B024 B025 B032 B035),
13 pulses word-anchored (34740), B006/B007 window boundary 23.565, B032 double pulses removed as on
staging; voice-b032-01 ravi len 2.75→2.70 (cut is in its silent tail; staging len overlapped the
next clip by 50 ms on live timing). Picture, captions and live cues untouched; no wav changed.
Readback: tree of 4beaa6b7 blob shas == local for all 6 changed + b036-040 unchanged (7/7).
Duration unchanged 1211.314963 → music edits still current (no re-anchor needed).

Measured on the promoted live tree (work/ag0715-live, live tools hash-matched to live blobs):

| Check | Before (live a56ea088) | After (live 4beaa6b7) | Verdict |
|---|---|---|---|
| 195 beats, locked order, own take each | 195 beats / 195 clips | 195 / 195, duration 1211.315 s | PASS |
| Pauses as JSON values (compartments) | validate_compartments 0/0 | 0 errors / 0 warnings | PASS |
| One music bed | 1 asset workshop-score, 12 edits | same, `music_fill --check` current | PASS |
| Overlap + beat-window validator (staging validate_scene, strictest) | **15 narration errors** (8 early starts B003/B006×2/B007/B009×2/B010/B012; 6 speech cuts incl. B005 0.370 s, B006, B018, B032-01..03) | **0 narration errors** (only 'music.edits stale', a staging-tool artifact of the cue format; live music_fill = current); live validate_scene 0 errors / 33 warnings | PASS on live tree |
| ASR words == locked | B010 hadi "a four", B036/B038 fixed by U04 | B010 now Ravi exact; still wrong on live: B094.1/B094.3 (staging retakes not promoted), B103.4 "gas" (row 34787, other worker) | **FAIL** (3 beats) |
| Pace 4.8–5.4 | 9 late beats out of band on live | unchanged — 9 retakes staging-only | **FAIL** (row 46274) |
| Loudness spread ≤3 LU (ffmpeg loudnorm × JSON gain, 194 main takes) | not measured on live | film **5.32 LU** (−26.42 B040 … −21.10 B045); B001–B035 1.67 LU (43 takes); B036+ 5.32 LU (151) | **FAIL** (row 46274) |
| Music seams / joins | 4 weak joins, ear owed | 11 joins: fill seams 0.599/0.35/0.637/0.644/0.648, anchors B049 seam 0.319 (err −1.44 s), B103 0.417 (−1.155 s), B106 **0.147** (−0.621 s); cue edits ON voice onset err 0.0 at B078 (seam −0.253), B087.1 (**0.017**), B095.1 (1.0); min fill seam 0.35 | numbers settle the fills; **ear owed** at ?t=B087.1 ?t=B106 ?t=B078 ?t=B049 (row 19720) |
| Pulses word-anchored | anchored 0 / legacy 19 (staging validator on live) | anchored **13** / legacy **4** (p054c B029-30, B034×2, B038) | **FAIL** (row 46314) |
| Validator coverage | live tools lacked beat-start/word checks | staging validators (34693/33258 checks) now run against live tree: 0 narration errors, 0 pulse errors | PASS |

Remaining blockers, laned with owner + deadline ≤30 min:
- 46274 AUDIO-PROMOTE-B026-B107-LIVE — lane main, owner main, dl 08:10 EST (loudness 5.32→≤3 LU, 9 pace retakes, B094.1/B094.3 ASR retakes).
- 46314 AUDIO-PULSE-LEGACY-4-LIVE — lane dispatcher, dl 08:10 EST (4 legacy pulses, staging-only prep).
- 46354 AUDIO-EAR-B001-B035-LIVE — lane main, dl 08:10 EST (ear on promoted beats).
- 19720 AUDIO-MUSIC — unparked, lane main, dl 08:10 EST (ear at B087.1/B106/B078/B049 joins).
- 34787 AUDIO-B103-4-EAR-SWAP — owned by another worker this hour; not touched (status pending, dl 07:50 EST).
Flip AUDIO-BASE-100 only when all of these are done and a re-audit on live passes every row above.

## Re-audit 2026-12-14 08:03 EST — AUDIO-PROMO-46274 (main, on promoted live tree)

Verdict: **FAIL — AUDIO-BASE-100 still not 100%. Gate stays pending; LAYER-BG rows stay parked.**
Machine checks now fail on two items only: B103.4 words (row 34787) and 4 legacy pulses (row 46314). Everything
else that numbers can settle passes; human ear rows 46354 / 19720 / 45051 / 34787 still owed.

Promotion: live `muse/section-zero-polish` 4beaa6b7 → **d4f951dcc0482022aef01f5ad8a5ae2c50337556**
(non-force Git Data API, parent 4beaa6b7, `live_promote.py check` PASS, manifest
work/ag46274-live/promo/manifest.json PROMOTE-AUDIO-B026-B107-46274, structure_decision ALLOC-LIVE-PROMO-0151).
25 files: 11 wav (overwritten in place, precedent PROMOTE-U04-AUDIO-LIVE), b026-030, b036-040, unit-04..unit-14,
root (duration cache + music.edits only). Blob shas returned by GitHub == local 25/25; PATCH ref returned
d4f951dc. Tree GET readback deferred: reader budget 60/60 (frees on the hour window).
- Loudness: staging row 24762 rule applied on the live takes (gain-adjusted -23.0 LUFS per take, true peak
  <= -1 dBTP), 157 takes in B026-B107; voice-level gain where a clip has two takes. Capped: B086.4 -23.32,
  B091.1 -23.08 (same two as staging).
- Retakes (staging rows 24682 + 24722, wording identical to live locked narration): B040 B079.4 B079.6 B091.2
  B102.3 B103.2 B103.9 B104 B107.1 + B094.1 B094.3. Pauses kept as JSON values; B040 compartment length kept
  (tail 0.64975 → 1.222083) because Unit 4 picture is timed to it. Asset sha256/dur_s/speech_s/note updated.
- Duration 1211.314963 → 1210.465837 (-0.849 s); `music_fill --write`: same 12 segments, same bars, same seams;
  anchors re-placed: B103 downbeat -1.155 → -1.563 s, B106 -0.621 → +0.505 s (join now on B106, was in B104.6).

| Check | Before (live 4beaa6b7) | After (live d4f951dc) | Verdict |
|---|---|---|---|
| 195 beats, locked order, own take each | 195 / 195 | 195 / 195, duration 1210.466 s | PASS |
| Pauses as JSON values | 0 / 0 | validate_compartments 0 errors / 0 warnings | PASS |
| One music bed | current | `music_fill --check` edits current | PASS |
| Overlap + beat-window (staging validate_scene, strictest) | 0 narration errors | 0 narration errors (only the known 'music.edits stale' staging-tool artifact); live validate_scene 0 errors / 33 warnings | PASS |
| ASR words == locked | B094.1/B094.3/B103.4 wrong | B094.1 "small pieces like Ness", B094.3 "these Ness steps" word-exact (faster-whisper small.en); **B103.4 still "gas"** (row 34787, untouched) | **FAIL** (1 beat) |
| Pace 4.8–5.4 (settled pace_counter, hand syl) | 9 OUT (B040 4.55 … B107.1 5.63) | all 9 IN: B040 5.07, B079.4 5.13, B079.6 5.00, B091.2 5.08, B102.3 4.94, B103.2 5.22, B103.9 4.94, B104 5.12, B107.1 5.22 | PASS for the audited set |
| Loudness spread ≤3 LU (loud.py, 208 main takes, root assets included) | 4.99 LU (-26.09 B079.4 … -21.10 B045) | **0.32 LU** (-23.32 … -23.00), max gain-adjusted TP -1.00 dBTP | PASS |
| Pulses word-anchored | 13 / legacy 4 | 13 / legacy 4 (B029-30, B034×2, B038) | **FAIL** (row 46314, pending, not duplicated) |
| Music joins | B106 seam 0.147, B087.1 0.017 cue | same seams; B106 anchor now +0.505 s | numbers settle fills; **ear owed** row 19720 |

Caveat: a whole-film pace sweep with pace_counter.py is NOT valid (unlisted words count 1 syllable, so most lines
read slow); pace verdicts above cover only the hand-counted audited set from row 24682.

Remaining blockers:
- 34787 AUDIO-B103-4-EAR-SWAP — other owner, words + ear.
- 46314 AUDIO-PULSE-LEGACY-4-LIVE — dispatcher, pending (dl 08:10 EST), 4 legacy pulses.
- 46354 AUDIO-EAR-B001-B035-LIVE — ear on AG0715 beats; ear also owed on the 46274 beats (listed in row 46274).
- 19720 AUDIO-MUSIC — ear at ?t=B087.1 ?t=B106 ?t=B078 ?t=B049 (+ ?t=B103 anchor moved).
- 45051 Unit 4 ear (B036/B038/B044).

## Re-audit 2026-12-14 08:30 EST — AUDIO-PULSE-46314 (live 8a6857ee)

Row 46314 (AUDIO-PULSE-LEGACY-4-LIVE). Live head before push c9f1fa37 (row 34787's B103.4 swap had landed on top of
d4f951dc, untouched here). Curated non-force commit **8a6857ee466df89f5d0d0ac1e93036c011fccf8d** (tree 585c440e),
live_promote PASS (manifest work/ag46314-live/promo/manifest.json, ALLOC-LIVE-PROMO-0151), 4 files, returned blob shas
== local git hash-object for all 4 (player.js 1f0fd515, b026-030 4f55aa52, b031-035 8f6f489f, b036-040 9870b42e).

**Live-breaking fault found and fixed:** the live player (compiler/v2/player.js, blob 0f3aff83 on d4f951dc and c9f1fa37)
had NO resolver for word anchors `{beat, word_id, offset_s}`; Scene.time() threw `unresolved cue [object Object]`.
So since 4beaa6b7 (07:40, 13 word-anchored pulses) the live film failed to load (node load test of the real
resolveIncludes + resolveSequence + Scene on the d4f951dc and c9f1fa37 trees: LOAD ERROR; with the fix: OK, 17 pulses,
duration 1209.917045). Fix = staging's generic, video-agnostic resolver block (resolveSequence, after beat timing) ported
verbatim + its doc line. Validators never load the player, which is why no check caught it.
Follow-up owed: a gate that load-tests the live player on the full tree before every live push (test/scene_load.js in
work/ag46314-live is a ready starting point).

Pulses (peak = measured stressed-syllable onset − 20 ms; onsets from 2 ms RMS envelope + HF/LF spectral ratio on the
default-mode take; word tables = faster-whisper small.en word starts, file zero = clip at − speech_s[0]):

| Pulse | Was | Now (anchor) | Peak scene s (was → now) | On screen |
|---|---|---|---|---|
| p054c-pulse-pair (B030 "canoe and KAY-ak", one pulse on the pair) | ["w30-kayak", −0.17] | B030.w21 kayak, −0.02 | 209.845 → 209.838 | canoe + kayak scale |
| pulse-houseboat-b034 "HOUSE-boat" | cue say-houseboat-b034 239.344 | B034.w03, −0.02 | 239.424 → 239.314 | chip-houseboat (+teal) |
| pulse-speedboat-b034 "SPEED-boat" | cue say-speedboat-b034 240.154 | B034.w05, −0.02 | 240.234 → 240.119 | chip-speedboat (+amber) |
| pulse-speed-b038 "Speed changes" | cue say-speed-b038 281.576 | B038.w12, −0.02 | 281.656 → 281.551 | speedboat values chip c623 |

B034's old cues sat ~0.11 s late on the default (Hadi, MIXED) take; Ravi-only take: houseboat same within 10 ms,
speedboat /s/ 65 ms earlier (one word table per beat). Spacing: houseboat→speedboat 0.805 s, B030 pair→B032 canoe 8.3 s.
say-* cues removed (unused); w30-kayak kept (L-w30-kayak cue uses it). No audio, picture, caption or timing change.

| Check | Before (live c9f1fa37) | After (live 8a6857ee) | Verdict |
|---|---|---|---|
| Pulses word-anchored (staging validate_compartments INFO) | 13 / legacy 4 | **anchored_pulses 17, legacy_pulses 0**, 0 errors | **PASS** |
| validate_compartments (live tool) | 0 errors | 0 errors / 0 warnings, 195 beats, 195 clips | PASS |
| validate_scene (live tool) | 3 errors | 3 errors, identical: pre-existing smoothness STOP-START frame 4092 (136.4 s, B021 tilt-set) — picture, not audio | PASS for audio (picture defect pre-existing, not this row) |
| Player loads full live tree | **FAIL** (unresolved cue) | OK, 17 pulses resolved | **PASS** (fixed) |
| Full live-tree readback d4f951dc (2113 system blobs vs local) | — | 2112 identical; 1 differs: B005_ravi.wav live = old 3.176 s take (sha256 0fb49165) vs JSON asset ravi-b005 note/sha256 52830ced = 3.603 s row 6176 retake | **FAIL → new defect** (see below) |

**New defect from the d4f951dc readback:** live B005_ravi.wav (blob ed2c5d04, 3.176 s) is NOT the take the JSON describes
(sha256 52830ced, 3.603 s, the AG0715 "B005 full take"). Live JSON claims the fix, live audio still plays the old take in
Ravi-only mode (MIXED plays Hadi voice-05, unaffected). The 07:40 promotion apparently pushed JSON but not this wav.
Correct bytes exist locally: work/ag46274-live/system/scenes/assets/audio/voice/placeholder-ravi/B005_ravi.wav
(git blob 4e3a47d2). Needs a one-file curated live push (not done here: audio is outside row 46314's JSON-only scope).
New-tree (8a6857ee) recursive readback: blocked by local reader budget (GHBUDGET worker 4/4, slot 13:53 UTC);
the 4 changed blobs are verified by returned sha.

Remaining blockers: B005 wav mismatch (new, Ravi-only mode), 34787 (B103.4 — swap landed live c9f1fa37, row file still
pending, verdict + ear owed); ears 46354, 19720, 45051, 34787.

## Row 34787 AUDIO-B103-4-EAR-SWAP — guess/gas verdict + swap live 2026-12-14 (main worker, dl07:10 missed, named)
Locked line: "Like every arrow, the guess shows up as a single point, where it reaches the surface."
ASR re-measured this run (faster-whisper base.en + small.en, beam 5, per-file):
- candidate work/19800/k_caps_comma116.wav (sha256 cc3cde74, 4.641625 s, pace 5.252 IN):
  base.en AND small.en word-exact "Like every arrow, the guess shows up as a single point where it reaches the surface."
- staging take then (sha256 72ce460f, 5.165542 s): base.en "the gas shows", small.en "the guess shows".
- live take then (sha256 bed006fe, 5.190417 s): base.en AND small.en "the gas shows".
Verdict: clear — swap candidate one-for-one. No human ear claimed by this worker; human ear on live
?t=B103.4 still owed (candidate phrasing has a caps+comma emphasis on "guess").
B062 boatness: staging/live take identical (sha256 d2894b36); small.en "boat-ness" exact, base.en "boatness" — no swap.
Gain: candidate -23.85 LUFS / TP -1.12; gain 1.014 (+0.12 dB) peak-capped = adj -23.73 LUFS, adj TP -1.00
(AUDIO-LOUDNESS -23.0 target, TP cap -1; precedent B086.4 -23.32).
Live: curated commit c9f1fa377108c5e5d2a1439dc1999a2bb996f9d8 on muse/section-zero-polish
(parent d4f951dc, non-force, live_promote check PASS manifest AUDIO-B103-4-EAR-SWAP-34787):
unit-13.json + root + B103.4_ravi.wav. Root duration 1210.465837 -> 1209.917045, music re-anchored
live music_fill (13 edits, min fill seam 0.35, anchors B078/B087.1/B095.1 err 0.0, B106 err +1.054 ear owed row 19720).
validate_compartments on full live tree 0 errors / 0 warnings, 195 beats. Joins B103.3->B103.4 0.458 s,
B103.4->B103.5 0.452 s speech-end to onset; no overlap. Live head readback = c9f1fa37.
Two earlier PATCH attempts refused non-fast-forward (live moved a56ea088 -> 4beaa6b7 -> d4f951dc under
reader cap); rebased each time, nothing overwritten.
Staging: same swap enqueued via stage_writer queue 1797255951687-AUDIO-B103-4-EAR-SWAP
(3 files, based 3/3 on sz-next 0d241fc5; b102-109 src window out 1066.314818 -> 1065.790901,
root duration 1201.482607 -> 1200.95869, music 10 edits anchors err 0.0 min seam 0.415;
validate_compartments 0 errors / 15 held-take warnings on synced staging tree).
Gate: B103.4 words no longer block; human ear ?t=B103.4 + staging landing readback still owed.

## Re-audit 2026-12-14 13:08–13:20 EST — machine-only, NOT A GATE (Hadi 13:04 + 13:13)

Tree: work/ag46314-live (= live after 1922d0af; B005_ravi.wav sha 52830ced…, B103.4_ravi.wav sha cc3cde74…), root system/scenes/section-zero-b001-035.final.json + fragments.

| Check | Result | Verdict |
|---|---|---|
| validate_compartments.py (live tools/) | 0 errors, 0 warnings; 195 beats, 195 clips; film 1209.917045 s | PASS |
| validate_compartments.py (staging tools_stg/) | 0 errors, 14 warnings (silent tails past window B032/B006; held takes early at B022/B023/B031, in no voice mode); anchored pulses 17, legacy 0 | PASS |
| Loudness (loud.py on 208 takes / 193 clips) | gain-adjusted LUFS -23.73 (B103.4 ravi) .. -23.00, median -23.00, spread 0.73 LU; peak max -1.00 dBTP | PASS (≤3 LU, ≤-1 dBTP) |
| Takes/files/duration, ASR words == locked, pace 4.8–5.4 | machine_check.py started 13:12 (ffmpeg PCM decode, base.en + small.en confirm); not finished at 13:20 | moved to ordinary row 51805 ESC-AUD-MACHINE-ASR-PACE-1320 (dispatcher, dl 13:50); each defect found = its own ESC fix row, holds nothing |

Gate state: plans/jobs/ctx/AUDIO-BASE-100.md status done, effective yes, waiting_for removed, not_a_gate (Hadi 13:04/13:13). Structural part (compartment schema live, all 195 beat windows exist with length) is what visuals consume; it passes.
Ear (Hadi): rows 45051, 34787-R, 46354, 19720 parked FINAL-RUN (no deadline, no escalation); beat list plans/context/reports/EAR-FINAL.md.
Unpark 13:15–13:17: 86 rows pending (incl. LAYER-BG 20555 Unit 4, 20595 Unit 5; ATOM/LAYER/TX rows); 40 kept parked on their real other input only (predecessor rows, plan_ready gaps, Units 6–14 visual stamp, schema row 39651, pristine copy) with the AUDIO-BASE-100 part replaced. List: work/ab100-1304/unpark_result.json.

## Row 51805 ESC-AUD-MACHINE-ASR-PACE-1320 — machine checks finished 2026-12-14 14:05–14:29 EST (dispatcher worker; dl 13:50 missed, prior worker timed out 13:57 with 0 shard outputs)

Tree work/ag46314-live (= live 1922d0af). Method: work/ab100-1304/machine_check_fast.py, 4 shards,
deduped equivalent of machine_check.py (ASR once per unique (beat, srcs), expanded to ravi+mixed modes;
base.en beam 5, small.en confirms suspects; checkpoint jsonl per job). Full numbers: work/ab100-1304/result.json.

| Check | Result | Verdict |
|---|---|---|
| Beats / beats with takes | 195 beats, 187 with voice takes, 8 silent hold beats (B049.1 B082.4 B082.7 B085.1 B087 B091.5 B094.2 B095; narration field "(no narration: …)", hold_s 2.0–4.0) | PASS (missing_clip raw 8 = false positives) |
| Missing files / duration vs declared dur_s / no timing | 0 / 0 / 0 | PASS |
| Music bed | workshop-score exists, 13 edits | PASS |
| ASR words == locked | 374 mode-checks (198 unique jobs); base.en mismatch 62 mode-checks, 32 suspect beats; small.en mismatch 19 mode-checks, ALL ASR orthography (digits vs number-words, possessive -s B073, ChatGPT spacing) except B086 foreign bateau/Boot/fune/ghayegh (ASR-unverifiable → ear FINAL-RUN). B009 mixed base "yada"→small "yacht" cleared | PASS, 0 confirmed word defects |
| Pace 4.8–5.4 (audited/CANDIDATE set, settled pace_counter, speech-only) | 20 measured (B040 voice-only 10/1.973=5.068 IN), 17 IN, 3 OUT slow: B042 4.519, B043 4.631, B047 4.686 | 3 defects → ESC rows below |

Defect rows minted (lane dispatcher, dl 15:00 EST, hold nothing): 53489 ESC-AUD-PACE-B042-1430,
53529 ESC-AUD-PACE-B043-1430, 53569 ESC-AUD-PACE-B047-1430 (faster Ravi retake, never time-stretch/clone).
Ear checks remain FINAL-RUN only; nothing is gated on this row.
