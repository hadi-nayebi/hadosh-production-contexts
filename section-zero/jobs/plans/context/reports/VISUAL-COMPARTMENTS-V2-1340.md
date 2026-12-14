# VISUAL-COMPARTMENTS-V2-1340 — visual-compartments/2 timing chain (row 52346)

Source: Hadi main chat 2026-12-14 13:34–13:35 EST (only stored time source = audio; event = anchor + offset;
anchors word / beat open / voice end / another visual event; offsets = named standards; compiler resolves
from beat opening; Unit 1 page flip -> word "every" + std offset).

Changed (files):
- plans/context/validate_visual_compartments.py — schema /2 (+/1 warned): beat.audio subcompartment (take,
  take_sha256, take_dur_s, lead/tail/pause_after values, transcript, take-local word table carrying its own
  take_sha256; file sha + length checked when reachable), anchors word/voice_end/ref, off number|std:<name>,
  generic UnitResolver (memoised DFS = topological order), --resolve, 8 new plants. (Row 51605 added 7 src
  plants to the same file in the same window; both sets pass.)
- plans/context/standards/TIMING_STANDARDS.json — 6 named offsets with sources (ITU-R BT.1359-1, EBU R37
  checked via web 13:55; animation-principle values marked house default).
- plans/context/visual_audio_block.py — generates beat.audio from take + onset table (sha computed).
- plans/context/visual/samples/unit-05.v2-skeleton.json — real Unit 5 v2 sample (not Noema's target file).
- plans/context/VISUAL_COMPARTMENTS.md — v2 sections, resolver spec, Unit 1 "every" example, CHANGELOG.
- rows 51645 / 51565 checks widened to v2.

consumer-check: python3 plans/context/validate_visual_compartments.py plans/context/visual/unit-05.visual.json
plans/context/visual/unit-05.visual.json: 0 errors, 11 warnings
  WARN  root: visual-compartments/1; upgrade to /2 (audio subcompartment + std offsets)
  WARN  unit unit-05 beat B049.camera.keys[1].at: word-linked event with a bare offset -0.02; name its standard ("off": "std:...")
  WARN  unit unit-05 beat B050.camera.keys[1].at: word-linked event with a bare offset -0.02; name its standard ("off": "std:...")

selftest (python3 plans/context/validate_visual_compartments.py --selftest, tail):
REFUSED src PDF version with no desc file: root.units[unit-05].beats[B050].visual: src 'unit-05 PDF v9 P108': no desc_v9.json for unit-05 (plans/context/units/unit-05/desc_v9.json does not exist)
REFUSED src missing #Bxxx anchor: root.units[unit-05].beats[B049].visual: src 'unit-05 PDF v7 P101 + VISUAL_NARRATION_v7.md#B999': anchor B999 not in VISUAL_NARRATION_v7.md
REFUSED src missing bare-stem anchor: root.units[unit-05].beats[B049].visual.camera: src 'CHOREOGRAPHY_v7 B999': anchor B999 not in CHOREOGRAPHY_v7.md
REFUSED src typo'd bare filename: root.units[unit-05].beats[B049].visual.background: src 'LAYER1_BACKGROUNDD.md unit 5 (B049-B056 computer void)': file LAYER1_BACKGROUNDD.md does not exist
OK: good sample passes, chain/swap/std checks pass, 38/38 planted bad samples refused

real Unit 5 v2 sample (word-end overrun warnings omitted):
plans/context/visual/samples/unit-05.v2-skeleton.json: 6 errors, 8 warnings
  ERROR unit unit-05 beat B053.1.audio.words[50] B053.1.w51: onset t0 16.94 (t1 17.14) outside the take [0, 16.871896] (word table not true to this take)
  ERROR unit unit-05 beat B053.1.audio.words[51] B053.1.w52: onset t0 17.14 (t1 17.28) outside the take [0, 16.871896] (word table not true to this take)
  ERROR unit unit-05 beat B054.audio.words[23] B054.w24: onset t0 7.64 (t1 7.92) outside the take [0, 7.574917] (word table not true to this take)
  ERROR unit unit-05 beat B055.audio.words[70] B055.w71: onset t0 24.04 (t1 24.16) outside the take [0, 23.940208] (word table not true to this take)
  ERROR unit unit-05 beat B056.audio.words[23] B056.w24: onset t0 8.1 (t1 8.42) outside the take [0, 7.984542] (word table not true to this take)
  ERROR unit unit-05 beat B056.audio.words[24] B056.w25: onset t0 8.42 (t1 8.62) outside the take [0, 7.984542] (word table not true to this take)

Finding (not a schema fault): onset word tables put 6 word onsets past their take's end (B053.1 w51-w52,
B054 w24, B055 w71, B056 w24-w25): the per-take first-word shift is applied to every word. Fix belongs to the
onset generator; flagged to main.
