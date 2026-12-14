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
  exactly one of src / hold_s / lead_s plus tail_s/pause_after_s/dur_s.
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

## B040 compartment inputs — ESC-B040-INPUTS-2300 (row 31126, 2026-12-13 23:28 EST)

For Noema Execute row 18859: the B040 beat is NOT missing from the staging
film; it lives in the next included fragment. Root
section-zero-b001-035.final.json includes both b036-040.json (beats
B036-B039) and b040-045.json (beats B040-B045), so the exec2031 synthetic
root over b036-040 alone necessarily reported "clip sfx-shutter-b040: beat
B040 does not exist". Adding a second B040 record to b036-040 would be a
duplicate beat id (validator identity error); no staging edit made.

Measured on current staging copies, blob-identical to stage_writer rem at
head fa0009e6: b036-040.json 305268B blob c9b629b871dc, b040-045.json
40674B blob 12e7dcf17df0, b046-050.json blob 96923b5426a5, root blob
0ec430a59d5c, tools/validate_compartments.py blob 1b55a1fe8aa1.

B040 compartment (b040-045.json beats[B040], unit U04, src
plans/context/units/unit-04/TRANSCRIPT_LOCKED.md#B040):
- narration/caption: "Let's keep a picture of this pattern, too."
- timing: {"src": [287.040484, 289.976484], "dur_s": 3.118667}
  (src = legacy picture source window, length 2.936; dur_s is the
  compartment length, 0.182667 longer; no lead_s stored because the
  schema allows exactly one of src / hold_s / lead_s)
- take: voice-b040 (b040-045 audio_runs) asset ravi-b040, at 0.32,
  gain 0.929, voices {hadi: null, ravi: ravi-b040}; asset
  assets/audio/voice/placeholder-ravi/B040_ravi.wav sha256
  9b15da6a57444021e6f0aeb3fe7e1cd696fac6ec7ee810f935bbc4820ed541e5,
  dur_s 2.218917, speech_s [0.0, 2.21] (locked wording, speed 110,
  pace 5.068 syl/s, ASR exact; Ravi placeholder, never clone)
- derived lead/tail equivalents (for the audio-layer form, do not store
  beside src): lead_s 0.32 (= clip at; speech onset local 0.32),
  speech end local 2.53, take end local 2.538917, tail_s 0.57975 after
  the take (0.588667 after speech end), pause_after_s 0 (absent; the
  tail is inside dur_s). Sum 0.32 + 2.218917 + 0.57975 = 3.118667 = dur_s.
  Next speech: B041 voice at 0.02 + speech_s 0.02 = onset local 0.04,
  so speech-to-speech gap B040->B041 = 0.628667.
- sfx kept: sfx-shutter-b040 (b036-040 audio_runs) asset camera-shutter,
  beat B040, at 0.5243, gain 0.47.
- Note: unit-04.json (audio-layer compartment, not included by the root)
  carries different B040 values lead_s 0.25 / tail_s 1.40475; those are
  not the included film's values — use the ones above for 18859.

Frozen B041-B048 beat-subtree sha256 (json.dumps sort_keys, first 12),
unchanged by this row (no staging write): B041 fd7b73eb1ded,
B042 52bc12791987, B043 99e4f42adaf1, B044 d1629705ffe7,
B045 9547954b53d3, B046 fe8a540b9433, B047 2c6212eea7fb,
B048 459ebe21553e. (Row 30472 report printed B041 as 2b1b9d2c3284;
recomputed fd7b73eb1ded on both its pristine and edited copies —
identical before/after either way.)

Validator: `python3 tools/validate_compartments.py
system/scenes/section-zero-b001-035.final.json` on the blob-matched
staging tree: INFO {'beats': 195, 'clips': 195, 'duration': 1199.475587,
'legacy_clock_wrappers': 6, 'manifest':
'd0cc94a0a23a09cca2c41effe834a7012e903d9b045e01f15236337c245d36b7'};
COMPARTMENTS 0 errors, 0 warnings (exit 0).

18859 can close its B040 gap with these values; remaining 18859 gaps
(pause values as stored fields for B036-B039, music anchor, U03/U04
label) are untouched by this row.

## Pause/music slice — exec0241-1214 (2026-12-14 02:45 EST, ahead of dl03:20)
Source muse/sz-next 8e7b71cb: b036-040.json 308175B blob b1f2ca8afd19, b040-045.json 41936B blob 321302611d19. B041-B048 untouched (read B040 only from second fragment).
B040 gap CLOSED as diagnosis: beat present in b040-045 (src [287.040484,289.976484] dur_s 3.118667, voice-b040 at 0.32 gain 0.929 asset dur 2.218917 speech [0.0,2.21]) exactly as row 31126 measured; adding B040 to b036-040 would duplicate. No staging edit.
Measured speech gaps (speech end local = clip at + asset speech_s[1]; next onset = next clip at + speech_s[0]; tail = compartment len - speech end). pause_after_s equivalents are DERIVED, not stored: schema allows exactly one of src / hold_s / lead_s and tail sits inside compartment length, so storing pause_after_s beside src would double-count (31126 B040 form). No timing tuning (Hadi 15:18).
| beat | len_s | voice at | speech end | tail_s | next onset | speech gap |
|---|---|---|---|---|---|---|
| B036 | 5.737 | 0.098342 | 4.318 | 1.419 | B037 0.390 | 1.809 ⚠ >1.2 |
| B037 | 6.083 | 0.320425 | 5.900 | 0.183 | B038 0.250 | 0.433 ⚠ <0.6 |
| B038 | 6.149 | 0.250175 | 5.940 | 0.209 | B039 1.090 | 1.299 ⚠ >1.2 |
| B039 | 5.020 | 0.670133 | 4.670 | 0.350 | B040 0.320 | 0.670 ok |
| B040 | 3.119 | 0.320 | 2.530 | 0.589 | B041 0.040 | 0.629 ok |
PACING gaps 0.6-1.2 target 0.8-1.0: B036/B037/B038 breaks recorded PROPOSED raw, maturity raw, fix is a Ravi/Hadi timing decision not Execute tuning.
Music: b036-040 tracks={} still, no music clip in audio_runs B036-B040 — one-music-track gap STANDS, anchor owed Ravi (which track/anchor beat), Execute cannot invent score.
Verdict: row 18859 stays claimed NOT done-unreviewed; remaining = music anchor + U03/U04 label decision + different-worker review of this slice. gaps_closed=0 json_writes=0.

## Music anchor ruling — ESC-MUSIC-ANCHOR-0250 row 35041 (2026-12-14 02:54 EST, dl03:20)
RULING (Ravi-owed, sourced — Execute invents nothing): the ONE music bed for the
whole film, B036-B040 included, is asset `workshop-score` =
`assets/audio/score/workshop-score.mp3`, sha256
e05ebab7e7e14eeb2c9e666b5099a69dd2064fcfdca926ba3992a0d9bd7ff63b (262.03 s,
48 kHz stereo 320 kbps; file verified present locally, sha matches the root
asset definition). It lives at ROOT level (`music{asset, gain 0.06, grid,
plan, duck, edits}` in section-zero-b001-035.final.json), NOT in any beat
fragment — so `tracks={}` / no music clip in b036-040.json is CORRECT form,
not a gap: adding a music clip/track to the fragment would duplicate the one
track and break the one-bed rule.
Beat anchors (root `music.plan`, already decided): start_bar 1 at film start
(B001); section anchors B049→bar 9, B078→bar 45, B087→bar 9, B095→bar 45;
ending bars 69-74. B036-B040 sits inside the continuous generated edits
(bars 1-68, then bar-line fill) and needs NO new anchor and NO new track.
Sources: Hadi 2026-12-10 13:55 one music bed, bar-line edits, auto-duck
(root `music.why`; plans/CONTEXT.md:151); no longer/other score exists and
the cut itself looped this file after 4:00 (plans/observe/OBS_score-after-4min.md
§0, correlation to 0.997); grid 67.994 BPM, bar 3.529739 s, sections 9/45/65/69.
Execute instruction for 18859: close the music gap with this ruling; do NOT
add fragment music. Only remaining music work is mechanical and root-level:
whenever beat times/duration change, regenerate `music.edits` with
tools/music_fill.py --write in the same staging commit (root `music.plan.rule`;
validator fails on stale edits) — never hand-edit edits, never invent score.
Music-gap verdict for 18859: CLOSED by named asset+anchor above.

## Validator on full root — ESC-U04-VALIDATOR-0400 row 38197 (2026-12-14 04:12 EST, dl04:30)
Ran (not synthetic single-fragment root): in work/38037-render,
`python3 tools/validate_compartments.py system/scenes/section-zero-b001-035.final.json`
→ exit 0, `COMPARTMENTS 0 errors, 15 warnings`;
INFO {'beats': 195, 'clips': 195, 'duration': 1200.782607,
'legacy_clock_wrappers': 6, 'anchored_pulses': 30, 'legacy_pulses': 0,
'manifest': '68c4fb17ca8070b117a5e0992245973e3f0e299d61a7becf21beb818e07cfa15'}.
All 15 warnings are outside U04 (B006/B032 silent tails; held takes
B022/B023/B026/B031) — none in B036-B045, and no "beat B040 does not exist".
Root includes both fragments: b036-040.json 311501B beats [B036..B039],
b040-045.json 43228B beats [B040..B045] (parsed from the same tree).
Blob check vs stage state.json (head e85f4e4c, mtime 04:08 EST, queue empty):
b036-040 4034a89b, b040-045 83fb1ed6, tools/validate_compartments.py
0925d7c4 — all three identical to current staging rem. Caveat for the
reviewer: the local root file blob 8ba17396 differs from staging rem
932c2cdc (root changed on staging after this local copy; no local copy of
932c2cdc exists and workers make no GitHub calls), so the 0-error run is
full-root with current fragments+validator, root one blob behind staging.
18859 label DECIDED (liaison-0400): SKEL-U03 id is a wrong label, beats are
U04; music anchor closed 35041. Remaining for 18859: different-worker
review, then Execute flip. gaps_closed=0 json_writes=0.
