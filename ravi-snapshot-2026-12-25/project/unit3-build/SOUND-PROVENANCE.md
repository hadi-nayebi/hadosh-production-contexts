# Unit 3 sound: where every `sound.json` field really comes from

Job U3-SOUND-PROVENANCE (research, read-only), Dec 25, 2026 ~18:30 EST. Request H148.
Trigger: U3-DUMP-EXTRAS-2 found the v6 scene has **no sound at all**: `extras2-work/sdna-v6.json`
`sequencer.strips = []`, `scene.sound_datablocks = 0`, `frame_end = 4084`. So the SPEC-FILL-MAP rows
that send `mix.takes`, `mix.gain` and `mix.end_fade` to "v6 dump sequencer" point at an empty source.
This file names the true source of each field, its value, and the proof.

## Answer in short

The Unit 3 sound Hadi heard in v6 was never inside the Blender file. It is one audio file built by
a script and muxed onto the picture:

- `unit3-ravi-v2/scripts/build_audio_u3v2.py` (job J7b, Dec 23, 2026 ~10:31 UTC) called
  `kit/audio.build_unit_audio` and wrote `unit3-ravi-v2/work/audio/u3-v2.wav` (PCM 24-bit,
  6,534,400 samples = 4,084 frames) plus its log `u3-v2.json`.
- `Unit-03-Ravi-v2.mp4` = picture + that sound as AAC 256k (`unit3-ravi-v2/deliver/CHANGES-LOG.md:22`).
- v3, v3b, v4, v5 and v6 all **stream-copied** that audio (`unit3-ravi-v3/CHANGES.md:4, 87, 100, 117, 141-143`).
  Measured now: the AAC audio packet SHA-256 starts `0b5a6290efbade72` in v2, v3 and v6 alike, and the
  decoded v6 audio lines up with `u3-v2.wav` at lag 0 with -37.9 dB residual (AAC encode noise).
- **Rebuilt sample-exact now** (to `/tmp/u3snd/`, project untouched): `kit/audio.build_unit_audio` with the
  values in the table below gives `max |diff| = 0.0` against `u3-v2.wav`, in all four combinations
  (old starts + pause map, or retimed starts + empty pause map; end-fade shape inclusive or exclusive).

So the music rules hold in what shipped: the bed is one continuous clean run (bed in the build =
`u3-clean-bed.wav` bit-exact, max diff 0.0), the shutter is its own effect, and the voice takes moved
whole with the pause map (music not edited).

## Field by field

| `sound.json` field | true source (file:line) | value | proof |
|---|---|---|---|
| `mix.kit` | `build_audio_u3v2.py:8,18` imports `kit/audio` and calls `build_unit_audio` | `kit/audio.build_unit_audio` (already right in skeleton) | rebuild 0.0 diff |
| `mix.score` | `build_audio_u3v2.py:18`; built by `clean-music/build_units.py 3` per `clean-music/PLAN.md:17` | `clean-music/units/u3-clean-bed.wav` (already right). Recording in-point **42.507 s** (sample 2,040,335, `logs/plan.json units.3.p_sample`), 1 s equal-power crossfade in from Unit 2's run. | `u3-v2-music-bed.wav` = bed, max diff 0.0 (re-measured); build log `bed_copy.max_err 0.0` |
| `mix.frames` | `build_audio_u3v2.py:10` `FR = 4084`; `clean-music/logs/plan.json units.3.frames 4084` | **4084** | equals bed length 6,534,400 / 1,600; v6 `frame_end 4084` (sdna-v6.json) |
| `mix.takes` | `build_audio_u3v2.py:11-12`: takes = `unit3-ravi-v1/work/audio/u3-v1.json` takes, given at their **old (pre-retime) frames**, moved by the pause map. Retimed starts logged in `u3-v2.json takes[].new`. **Not** the v6 sequencer (empty). | 17 takes in `unit1-final/work/snd/03/`, retimed start frame: B021 1, B022 194, B023 434, B024 663, B025 865, B026 1095, B027 1334, B028 1668, B029 1898, B030 2187, B031 2483, B032 2578, B033 2961, B034 3232, B035 3476, B035.1 3861, B036 4054 | rebuild with these starts and `pauses=[]`: 0.0 diff |
| `mix.pauses` | `build_audio_u3v2.py:9` `PAUSES = [(420,-9),(855,-12),(1098,11),(1648,-10),(3235,-8),(3480,-16),(4070,-17)]` = `plan.json units.3.pauses` | **[]** when takes use the retimed starts above (skeleton's declared disposition is correct). Using the old starts instead requires this pause map; never both. | both forms rebuild 0.0 diff; old starts + empty map would be the wrong case |
| `mix.score_offset` | `build_audio_u3v2.py:18` `score_offset=0` | **0** (bed file already starts at the in-point) | rebuild 0.0 diff |
| `mix.gain` | `build_audio_u3v2.py:18` `gain=1.0`; log `u3-v2.json gain 1.0` | **1.0** | rebuild 0.0 diff |
| `mix.end_fade` | `kit/audio.py:168,184-188`: `end_fade` is a **shape word** (`'inclusive'`/`'exclusive'`), not frames, and the 10 ms fade is applied only when the score is longer than the unit. Here bed length = unit length, so the fade applied is **0 samples** (`u3-v2.json end_fade 0`). v2 script passed nothing (kit default). | **"inclusive"** (kit default, "Unit 1 and later units"); output is identical either way while bed = unit length | rebuild: inclusive and exclusive both 0.0 diff, `end_fade applied 0` |
| `mix.shutter[0][0]` | `build_audio_u3v2.py:15-16` wrote `unit3-ravi-v2/work/audio/shutter-x0346.wav` = `clean-music/shutter-clean-original.wav` x 0.346 | `clean-music/units/shutter-x0346.wav` (already right) | the two files are sample-identical (41,867 x 2 samples, DOUBLE, max diff 0.0); their SHA differs only by file header; rebuild with the clean-music copy 0.0 diff |
| `mix.shutter[0][1]` | `build_audio_u3v2.py:13-14`: `(W(2984) - 1) x 1600 + 4843`, flash start moved 2984 -> **2964** | **4,745,643** samples (frame 2967.03; audible onset 2969.7, flash peak and the word "keep" at 2970: `deliver/QA-shutter.json`, pass) | equals the skeleton formula with flash start 2964; rebuild 0.0 diff |
| `mix.proof` | `u3-v2.json` | target = `u3-v2.wav` sample-identical (the PCM master; the mp4 is lossy AAC, never the comparison target); loudness **-14.5 LUFS, true peak -1.8 dBTP**; clicks flagged 98.98 s are inside the shutter (`QA-audio.json clicks_inside_shutter true`) | log + re-measure |
| `strips` / `layer` | not audio inputs of `build_unit_audio`; scene had no strips | `strips: []` matches v6 (sdna-v6.json) | sdna-v6.json |

## What changes in the fill plan

1. **SPEC-FILL-MAP rows `mix.takes`, `mix.gain`, `mix.end_fade` re-point** from "v6 dump sequencer" to
   `unit3-ravi-v2/work/audio/u3-v2.json` (takes[].new, gain) and `kit/audio.py` (end_fade shape),
   with proof "rebuild sample-identical to `u3-v2.wav`". The `end_fade` "SOURCE GAP" is closed: no
   sequencer fade exists or is needed.
2. **`mix.shutter[0][1]`**: the shipped value is 4,745,643 for flash start 2964. The dump still
   confirms the v6 flash start; if it is not 2964, v6 shipped with the shutter off its flash (a finding,
   not a silent refill). For GEN, the offset follows the GEN flash frame by the same formula.
3. **`mix.proof`** target: `u3-v2.wav`, not "shipped Unit 3 v6 mix" (that is AAC inside the mp4).
4. **If GEN changes Unit 3's length or pause map** (for example a pause re-checked against the
   researched bounds): edit `plan.json units.3` and rerun `clean-music/build_units.py 3`, then recompute
   take starts and the shutter offset. Never trim, pad, loop or stretch the bed; only voice moves.
5. **Joined audio (U3-JOINED-AUDIO)**: the Unit 3 PCM to append is `u3-v2.wav` (or its GEN rebuild),
   4,084 frames.

## Self-review (H150)

- Every value above was read from the script/log/file named, then re-proved by a sample-exact rebuild;
  none comes from the rejected method audit or pre-retime inventory.
- Corrected while checking: `build_audio_u3v2.py`'s docstring says in-point 95.446 s; that is the
  rejected plan P1 (`PLAN.md:33`). The real in-point is 42.507 s (`PLAN.md:17`, `plan.json p_sample`,
  `CHANGES-LOG.md:19`). The bed file itself is what shipped (0.0 diff), so the stale docstring changed nothing in sound.
- `unit1-final/work/snd/03/strips.json` is the old Cut-era scene (score 1-4146, voice vol 1.414, old
  `u3-score.wav` with the shutter baked in): provenance only, never an input.
- Not covered: whether the v6 picture's flash is still at 2964 (dump confirms); per-take loudness
  (takes are placed at unity, voice identical to v1 per `QA-audio.json`); the Unit 2->3 join check
  (belongs to U3-JOINED-AUDIO).
- Flag outside scope: `check_skeleton.py:488` known-bad "takes from pre-retime strips" sets B021 at
  frame 1, which is also B021's correct retimed start; it is caught for being one take, not for being
  pre-retime. A pre-retime known-bad would use e.g. B023 at 443 (true 434).
