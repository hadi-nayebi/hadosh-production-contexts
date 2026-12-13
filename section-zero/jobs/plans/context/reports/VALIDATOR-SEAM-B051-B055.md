# VALIDATOR-SEAM-B051-B055 — row 12580, measured 2026-12-13 14:19–14:25 EST

Verdict: **seams PASS; one caption-timing defect named as redo** (below). Audio-layer-first
(Hadi 14:04): pauses are JSON values in the unit compartment, measured as values and as
generated times. Source: `work/audio-layer/live/system/scenes/section-zero/unit-05.json`
(snapshot md5 4aff89240eddf77cc39b3d36e1fd1094 at 14:22 EST; live tree was being rebuilt
concurrently, unit-05 bytes identical before/after). No GitHub touched.

Scope note: B051–B055 now includes inserted beats B052.1 and B053.1 (locked Unit 5), so
7 beats measured, not the 5 of row 5106's skeleton PASS (334.247–368.063, old wording).
Absolute times shifted with the audio layer; the seam values are what was re-measured.

## Numbers (beat window / voice clip / pause values)

| beat | beat window (s) | clip window (s) | lead_s / tail_s (JSON) | take_s = ffprobe = clip |
|---|---|---|---|---|
| B050 (edge) | 346.080712–352.719545 | 346.330712–352.519545 | 0.25 / 0.20 | 6.188833 |
| B051 | 352.719545–361.430253 | 352.969545–361.230253 | 0.25 / 0.20 | 8.260708 |
| B052 | 361.430253–369.769753 | 361.680253–369.569753 | 0.25 / 0.20 | 7.889500 |
| B052.1 | 369.769753–380.185586 | 370.019753–379.985586 | 0.25 / 0.20 | 9.965833 |
| B053 | 380.185586–383.266544 | 380.435586–383.066544 | 0.25 / 0.20 | 2.630958 |
| B053.1 | 383.266544–400.588440 | 383.516544–400.388440 | 0.25 / 0.20 | 16.871896 |
| B054 | 400.588440–408.613357 | 400.838440–408.413357 | 0.25 / 0.20 | 7.574917 |
| B055 | 408.613357–433.003565 | 408.863357–432.803565 | 0.25 / 0.20 | 23.940208 |
| B056 (edge) | 433.003565–441.438107 | 433.253565–441.238107 | 0.25 / 0.20 | 7.984542 |

- Contiguity: every beat seam B050→B051→…→B055→B056 = **0.000000 s** (8/8, no gap/overlap).
  B051–B055 span 352.719545–433.003565 (80.284020 s incl. sub-beats).
- Pauses: layout values lead_s=0.25, tail_s=0.20 on all 7 beats (+ both edges), so every
  clip-to-clip gap = **0.450000 s exactly** (8/8 measured, incl. B050→B051 and B055→B056).
  Unit `layout.pause_after_s` = 0.0; units tile exactly (unit-04 end = unit-05 start
  334.685879; unit-05 end = unit-06 start 441.438107) and B056→B057 clip gap = 0.450000 s.
- Takes: ffprobe duration == layout take_s == clip window to 1e-6 s on all 9 clips;
  sha256 of every wav == JSON asset sha256 (9/9); gain 0.891 on all clips. No end-cut window.
- Captions (text): player derives captions from `written.narration` over the beat's voice
  clip (`system/compiler/v2/live.js` captions(); no `spec.words` override in unit-05).
  Narration == locked Unit 5 wording (parenthetical picture/hold notes stripped) on
  **7/7 beats** vs `plans/context/units/unit-05/TRANSCRIPT_LOCKED.md`. Caption text therefore
  matches narration word for word by construction + locked-text equality. Replicating
  live.js grouping: 229 caption words in 29 cues (B051 3, B052 3, B052.1 4, B053 1,
  B053.1 6, B054 2, B055 10), every cue inside its beat's clip window.

## Defect (caption timing, B052.1) → redo row

B052.1's take is spliced "Look closer." + 3.0 s silent hold + rest. Measured in the wav
(ffmpeg silencedetect −35 dB): silence 0.750104–3.750125 s in-take = film 370.770–373.770 s.
But caption timing spreads narration words evenly by length over the whole clip, so
"Keep" is captioned at 370.979 s and "the tips where they are, and follow…" runs through
the silent hold, ~2.8 s before that speech is heard. Text matches; timing does not.
Fix (redo, not done here — live tree under concurrent audio-layer rebuild): give B052.1
word timings (`spec.words["B052.1"]`, which live.js already honours) or split the clip at
the hold, via stage_writer once the audio build settles. Named redo:
**CAPTION-HOLD-B052-1, row 18812** (pending, filed with this report).

Not verified: ear/phone listen (Ravi/Hadi); music joins (outside this row's measurable);
full validate_scene.py run started 14:24 but stopped after ~4 min (asset hashing) —
seams above are direct recomputation, not validator output;
absolute times will move if upstream units re-layout — seam values (0 / 0.45) are invariant.

STATS new_items=1 sourced_items=7 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. Beat seams 0.000000 and clip gaps 0.450000 (8/8 each), lead/tail 0.25/0.20 — src: unit-05.json layout.beats + beats + audio_runs (md5 above), recomputed in this run
2. take_s = ffprobe = clip window, sha256 match 9/9, gain 0.891 — src: unit-05.json assets + ffprobe/sha256 on placeholder-ravi wavs
3. Narration == locked wording 7/7; captions derived from narration — src: plans/context/units/unit-05/TRANSCRIPT_LOCKED.md vs unit-05.json written.narration; live.js captions()
4. B052.1 caption-timing defect, silence 0.750104–3.750125 in-take vs "Keep" captioned 370.979 — src: ffmpeg silencedetect on B052.1_ravi.wav + live.js word-spread replicated
