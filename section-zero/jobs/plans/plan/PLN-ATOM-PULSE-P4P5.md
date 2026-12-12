# PLN-ATOM-PULSE-P4P5 — B029–B035 pulses to the pulse rule (atomic plan + execution)

Job ATOM-PULSE-P4P5-B029-B035 · row 5446 · 2026-12-11 23:21–23:30 EST · worker Ravi subagent 0948d9d3.
Executes PLN-PULSE-RETIME §5 rows P4 + P5 (Learning 13:47 proposal, learning-20261211-1347), RE-MEASURED on today's staging timeline:
voice clips moved +5.2 s (B029) and +10.4 s (B032–B035) since that plan (v1, 2026-12-10 22:54), and the B029 voice that plays is now the Ravi take, so none of its §3 numbers were reused.

Rule (Hadi): peak 20 ms before the stressed-syllable onset of a spoken mention of an on-screen object at rest, one pulse per mention, ≥ 0.5 s apart, no decorative glints. Player `pulse()` (compiler/v2/player.js:237) peaks at `at + attack`; spec shape amount 0.10 / attack 0.15 / release 0.20, so `at = onset − 0.17`. Signals run on scene time (player.js:1021 `signal(name,out,G)`); node keys are local (film clock −2.1333, then held-* clocks −7.7 s after 176.47 and −10.49 s after 203.06 film time).

## Source state (what was measured)
- Staging `muse/sz-next` head f5c7139 (stage_writer state 23:21). Blob shas of the three fragments = the local mirror `work/alt-wt` (checked with git hash-object): b021-025 d216e46, b026-030 92b2be1, b031-035 b83ec05.
- Voice files actually used (mixed = default mode, blob shas match staging):
  - B029 `assets/voice/lines/placeholder-ravi/B029_almost-the-same-way.wav` (ce9e399, 48 kHz), clip voice-029 Ravi variant at 187.0065, no sourceStart. Plays in BOTH modes (Hadi take is `hadi_held`, not a mode key).
  - B032 `assets/voice/lines/B032-01_voice.wav` (2776179, 48 kHz), clip voice-b032-01 at 209.155 (Hadi voice in mixed mode).
  - B035 `assets/voice/lines/B035_slide-the-speedboat.wav` (1000955, 24 kHz), clip voice-035 at 237.818342 (Hadi voice in mixed mode).
- Method: ffmpeg decode → Vosk word positions (vosk-model-en-us-0.22-lgraph) → 5 ms band energies (80–400 / 400–2500 / 3500–8000 Hz, 10 ms windows) around each word; onset = first frame of the stressed syllable's first consonant. Script + data: `work/atom-pulse-p4p5/scratch/{vk.py,env.py}`.

## Measured onsets
| beat | word (stressed) | Vosk word start (file) | measured onset (file) | reading | ± | onset scene |
|---|---|---|---|---|---|---|
| B029 | YACHT (/j/) | 2.730 | **2.720** | "the" vowel MF −20 dB at 2.635 falls to its floor −48 dB by 2.72; /j/ low-F1 murmur 2.72–2.77; yacht vowel MF rise from 2.775 | ±20 ms | **189.7265** |
| B032 | ca-NOE (/n/) | 0.630 | **0.722** | /k/ closure 0.59–0.64, burst 0.645, short schwa 0.69–0.72, nasal murmur (LF −16, MF −28..−33, HF −60) 0.722–0.775, vowel 0.775 | ±15 ms | **209.877** |
| B035 | SPEED-boat (/s/), 1st mention | 2.490 | **2.450** | "the" vowel 2.405–2.445; HF 3.5–8 kHz rises −52 → −45 dB at 2.45 while LF drops (frication to 2.555); /p/ closure 2.56–2.62; vowel 2.625 | ±10 ms | **240.268** |

B035's 2nd mention ("slide the SPEED-boat", file 8.55) gets no pulse: the chip slides on it (speedboat-set x keys from 233.5 local = 246.1 scene).

## Per pulse: current → target (scene seconds)
| # | pulse | file / JSON path | current | onset | target at (peak) | action |
|---|---|---|---|---|---|---|
| 1 | B029 yacht | b026-030 `signals.pulse-yacht-b029` + `cues.say-yacht-b029`; b021-025 node `motor-yacht.tracks.scale.add[+]` gain 0.198 | none (ring node `pulse-yacht` flashes 187.37–188.33 local-key = ≈ 2 s BEFORE the word since the inserts) | 189.7265 | **189.5565 (189.7065)** | add; at = `["say-yacht-b029", -0.17]` |
| 2 | B028 ring | b026-030 `nodes…pulses.children[pulse-origin]` + beat prop `pulses/pulse-origin` | ring flash 182.57–184.07 key time | — | — | delete (arrows not on screen yet; no named object) |
| 3 | B029 ring | b026-030 `nodes…pulses.children[pulse-yacht]` + beat prop `pulses/pulse-yacht` | ring flash, decorative | — | — | delete (replaced by #1) |
| 4 | B032 canoe | b031-035 `signals.pulse-canoe-b032`, `cues.say-canoe-b032` | at 209.785, shape 0.15/0.08/0.35 → peak 209.865 (−12 ms vs new onset; shape off spec) | 209.877 | **209.707 (209.857)** | retime + reshape; cue now holds the onset, at = `["say-canoe-b032", -0.17]` |
| 5 | B032 kayak | `signals.pulse-kayak-b032`, `cues.say-kayak-b032`, `chip-kayak.tracks.scale` | at 210.145 (0.36 s after canoe < 0.5 s) | — | — | delete; chip-kayak scale → 1 |
| 6 | B032 canoe 2nd | `signals.pulse-canoe-b032b`, `cues.say-canoe-b032b`, `chip-canoe…add[1]` | at 215.26 | — | — | delete (capsule-canoe-again draw is that mention's cue) |
| 7 | B034 houseboat | `signals.pulse-houseboat-b034`, cue, `chip-houseboat`/`chip-houseboat-teal` scale | at 231.063 | — | — | delete (glaze + ray entering); scale → 1 |
| 8 | B034 speedboat | `signals.pulse-speedboat-b034`, cue | at 231.873 | — | — | delete (amber glaze entering) |
| 9 | B035 speedboat | b031-035 `signals.pulse-speedboat-b035`, `cues.say-speedboat-b035`; `chip-speedboat` + `chip-speedboat-amber` `scale.add[0].signal` b034 → b035 | none (`speedboat-ring-pulse` node already absent; only a stale beat prop) | 240.268 | **240.098 (240.248)** | add; beat B035 layer prop `speedboat-ring-pulse` removed, why text updated |

Kept untouched: B030 `p054c-pulse-pair` (one pulse on KAY-ak for the pair, P054c), `pair-ellipse`, B025 `pulse-yacht-b025`, `motor-yacht` "LAR-ger" swell (key track, not a pulse).
Spacing after: 158.36 (B025) · 189.71 (B029) · ≈201.56 (B030 pair) · 209.86 (B032) · 240.25 (B035) → all ≥ 0.5 s apart, one pulse per mention.
Speedboat pin: no scale on the path (a path scales about its own origin and would drift); both chip images pulse together as before.

## EXECUTED (this job) — mirror + stage queue
- Mirror: `work/atom-pulse-p4p5/mirror/system/scenes/section-zero/{b021-025,b026-030,b031-035}.json`, written by `work/atom-pulse-p4p5/apply.py` (asserts the old values first; JSON round-trips byte-exactly with indent 1, so only edited objects change: diff lines 5 / 307 / 106, b026-030's bulk = two ring nodes' frame keys).
- Checks done: grep on the mirror → `pulse-kayak` 0, `pulse-yacht-b029` signal 1 + motor-yacht user 1, `pulse-speedboat-b035` signal 1, ring nodes `pulse-origin`/`pulse-yacht` 0. `tools/validate_scene.py --no-smooth` on an overlay of staging + the 3 files: SUMMARY 0 errors, 47 warnings — identical set to the unedited baseline.
- Not done here (VERIFY job): identity render + rendered peak measurement (PLN-PULSE-RETIME V2: peak −40..0 ms), phone eye check.

## Flags for review (not changed — outside this atom)
1. B035: `size-guides` group ends at local 227.6 = scene 240.223, 25 ms before the speedboat peak 240.248, right after a 0.37 → 1.0 re-brighten 240.02–240.19 (guide-speedboat / guide-across / guide-houseboat). Another event within ±0.25 s of the peak. Proposed atom: end the guides' exit ≥ 0.25 s before the pulse `at` (or fade after 240.5), and drop the dip/re-brighten if it is a traced cut artefact. Never move the pulse off the word.
2. B029: the motor-yacht "larger" swell keys start at local 180.0 = scene 189.833, 0.127 s after the yacht peak (+1 % visible at ≈ 189.93). The peaks are 0.93 s apart (OK), but the swell peak (scene 190.633) is 87 ms after LAR-ger onset 190.5465 (Ravi take). Proposed atom: re-time the swell peak to the LAR-ger onset −20 ms.
3. Ravi-only mode on B032/B035 uses different takes (ravi-b032-01, ravi-b035) whose word times differ; the pulses follow the default (mixed) voice. Re-measure B029 when a Hadi clone of its wording replaces the Ravi take.

## Changelog
- v1 2026-12-11 23:30 EST, ATOM-PULSE-P4P5-B029-B035: measured, planned, executed into the mirror, stage-enqueued.
