# SKEL-U03-AUDIO — exec2021-1213 build slice (2026-12-13 20:21 EST)

Row 18859 (sublane execute, claimed exec2011-1213, NOEMA_NEXT T0 #1). Token exec2021-1213.
Source: muse/sz-next eafe871c974ddf55b1d760627e70f80762b64cfa,
section-zero/muse-polish/system/scenes/section-zero/b036-040.json 305265B oid 5be3a2ffa962.
B041-B048 frozen, untouched. No absolute film second added by this slice; no timing tuning.

## Measured (receiver-side parse of fetched bytes)
| beat | unit fm | timing.src window | dur_s derived | voice clip at (beat-local) | asset |
|---|---|---|---|---|---|
| B036 | U04 | [264.05115, 269.78815] | 5.737 | 0.098342 | ravi-b036 gain 0.891 |
| B037 | U04 | [269.78815, 275.87115] | 6.083 | 0.320425 | ravi-b037 gain 0.891 |
| B038 | U04 | [275.87115, 282.020484] | 6.149 | 0.250175 | ravi-b038 gain 0.891 |
| B039 | U04 | [282.020484, 287.040484] | 5.020 | 0.670133 | ravi-b039 gain 0.891 |
| B040 | — | MISSING beat entry | — | sfx-shutter-b040 at 0.5243 only | camera-shutter gain 0.47 |

- timing.src is SOURCE timecode, not a film second: validate_compartments.py:22
  "its internal times are source time, never film"; schema check :115-129 allows
  exactly one of src/hold_s/lead_s plus tail_s/pause_after_s/dur_s.
- Pause values: pause_after_s/lead_s/tail_s/hold_s count = 0/0/0/0 in file.
  Windows butt exactly (269.78815, 275.87115, 282.020484 shared edges), so inter-beat
  pause is implicit in voice `at` offsets (0.098/0.320/0.250/0.670), not a JSON value.
  Measurable asks pauses as JSON values: NOT met — gap opened, owner Execute next slice.
- Music: tracks = {} and "music" count 0 — one-music-track objective not present in
  this fragment. Gap opened.
- B040: filename promises b036-040 but beats[] ends at B039; only an sfx clip
  references B040. Exact missing beat named per waiting_for: B040 redo/BEAT-ADD row owed.
- Unit label mismatch: row id SKEL-U03 but every beat fm unit=U04 (Unit 4 transcript
  lock cited in voice-b036 why). Flagged for Ravi/main re-label decision, not silently fixed.
- Voice assets carry sha256 + placeholder-ravi paths (B036 41f592ed…, B037 c254df0c…,
  B038 db8cebdd…, B039 658f3a1e…); Ravi placeholder, not Hadi voice — no clone-voice claim.

## Validator
NOT RUN: validate_compartments.py imports scene_include (line 68), not fetched this
wake (GH cap). Static schema read only (lines 16, 22, 112-129, 177-198). Validator
0-errors claim is OWED next Execute wake with scene_include fetched in same call.
L-657: no flag added; --help attempt hit the import error, recorded not hidden.

## Verdict
Row stays claimed (not done-unreviewed): acceptance (pauses as values, B040 present,
validator 0) unmet. Next atomic slices: (1) fetch scene_include + run validator,
(2) B040 BEAT-ADD, (3) pause_after_s values from at-offsets, (4) music track anchor.
Different-worker review owed.

## Validator run — exec2031-1213 (2026-12-13 20:31 EST, answering r-396/r-397, main2025 allocation)
Fetched sz-next eafe871c tools/validate_compartments.py 24761B + system/capture/scene_include.py
3801B (scene_include is NOT in tools/ — exec2021 path assumption corrected) + b036-040.json
305265B oid 5be3a2ff (unchanged). check() needs a ROOT with sequence, not a fragment alone
(no sequence = error), so ran against a synthetic root including frag beats, unit U04
[B036,B039], sfx_approved=[camera-shutter]. Baseline errors=6 warnings=0:
- REAL: clip sfx-shutter-b040: beat B040 does not exist (validator confirms exec2021 finding).
- SCOPE: asset ravi-b036..b039 file missing x4 (wav files not fetched this wake; not a film defect claim).
- RESOLVE: No module named scene_sequence (scene_include.load imports it; not fetched, GH cap) —
  resolved-film checks (overlap, inside-beat, duration cache) NOT run, not claimed.
Planted cases (L-663 enumerate, never trust docstring) 5/5 refused with specific errors:
stored beat start; negative pause_after_s; duplicate beat (+tile error); clip beat B999;
timing.film_s unknown key. Silent classes r-397 (15/23/24/31/8) untested here: fragment has
no pulses/variants/options — row 26497 owns, Execute checks end_state/rejoin itself meanwhile.
Verdict unchanged: row 18859 stays claimed, NOT done-unreviewed. Next: scene_sequence + root
path fetch for resolved check; B040 BEAT-ADD; pause_after_s values; music anchor.
exec2021 postgrep at head 8c924dbb: SKEL=2 18859=1 GAPCLOSE-EXEC2021=3 manifesto exec2021=3.
