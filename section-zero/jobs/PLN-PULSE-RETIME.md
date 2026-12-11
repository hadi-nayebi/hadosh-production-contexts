# PLN-PULSE-RETIME — every pulse cue outside B011–B015 to the pulse rule (cross-stretch improvement plan)

v1 · 2026-12-10 22:54:46–22:56:30 EST · planning worker 9fcd9d2f · READ-ONLY on the video · proposal, nothing approved.
Upstream: observe/DEFECTS_B001-035.md #1 #5 #6 #9 #10 (its §2 onsets are **not** used), observe/PULSE_ONSETS_B021-035.md
(onset source for B021–B035), observe/VERIFY_v17_v18.md, B021-025.md / B026-030.md / B031-035.md v2.1, plan/PLN-b016-020.md.
Downstream: one JSON-P job per fragment (§5), REVIEW per fragment, CONDENSE.
Scene read: `pipeline/wt` (v19 split, 9c49d79): root `system/scenes/section-zero-b001-035.final.json` + fragments
`system/scenes/section-zero/bNNN-MMM.json`. Signals, cues and voice clips are SCENE time; node keys after 29.4 s are
film-local (local = scene − 2.1333; root `clock`).

## 1. Rule (STANDARDS v1.1 §1, story.rules EMPHASIS) — applied, not asked
- Peak = stressed-syllable consonant onset − 20 ms (window −40..0 ms; ITU-R BT.1359-1 detect limit +45 ms late).
- Player: `pulse()` peaks at `at + attack` (smoothstep), so **`at` = onset − 0.17**, attack 0.15, release 0.20, amount 0.10
  (scale +10 %), no colour/brightness change.
- One pulse per spoken mention of an on-screen object at rest (≥ 0.83 s); none on moving/entering objects; ≥ 0.5 s apart
  (keep the one the sentence is about); one primary event at a time; an entry/draw that lands on its word *is* that word's cue.
- No decorative glints/rings; a ring flash on a named object becomes the standard scale pulse.

## 2. Onsets
- **B021–B035:** `observe/PULSE_ONSETS_B021-035.md` (waveform/spectrogram, first consonant of the stressed syllable).
  DEFECTS §2 values are wrong there (150.505 = "the", 220.408 = "at", 127.720 = vowel of "two") and are not used.
- **B001–B010, B016–B020 (new, this plan):** same method and script (`observe/work/pulse_onsets/onsets.py` adapted →
  `plans/plan/pulse-retime/onsets_b001_020.py`), Vosk positions from `scratch-final/audio/work/vosk_raw.json` on the placed
  clips (voice-07 = `B007_voice_language-models.wav` @23.565; voice-09 @38.2117; voice-10 = `voice-10-revised` @46.0567;
  voice-17 @91.811667; voice-20 @114.745). Decoded only via `pipeline/wt/tools/render_slot.sh` (22:51:15–22:51:40).
  Plots: `plans/plan/pulse-retime/plots/*.png` (viewed).

| beat | word (stressed) | Vosk start | measured onset | reading on the waveform | ± |
|---|---|---|---|---|---|
| B007 | NUM-bers (/n/) | 26.115 | **26.088** | "and" vowel ends 26.04; one nasal murmur 26.04–26.135 (/d/ elided, HF −50..−56 dB) holds the /n/ of "and" and of "numbers"; "NUM" vowel 26.14. Onset = murmur midpoint | ±25 ms |
| B010 | four (/f/) | 47.195 | **47.130** | "a" vowel to ~47.12; /f/ frication 3–6 kHz 47.13–47.29; vowel 47.30 (DEFECTS used the vowel) | ±20 ms |
| B017 | SIZE (/s/) | 95.802 | **95.795** | "this size": one /s s/ frication 95.73–95.86 (bands equal, ≈ −42 dB); vowel 95.865. Onset = geminate midpoint (PLN-b016-020 used the vowel) | ±30 ms |
| B020 | GAL-leon's (/g/ burst) | 119.305 | **119.374** | "the" 119.23–119.30, /g/ closure 119.30–119.37, burst stripe 119.374, vowel 119.39 | ±10 ms |
| B017 | GAL-leon (/g/) | 92.142 | ≈ 92.19 | burst at HF rise 92.193 (for reference; no pulse, §3) | ±10 ms |
| B009 | canoe / yacht / galleon | 42.353 / 43.462 / 44.692 | — | reference only: each sticker's entry cue (root `word-canoe` 39.513, `word-yacht` 40.693, `word-galleon` 41.833 local = 41.65 / 42.83 / 43.97 scene) lands 0.6–0.7 s before its name → entering, no pulse | — |

## 3. Every cue: table (scene time; offset = peak − onset, + = picture late)
Cur = current build (v19 split, or the J0005 plan values for B016–B020, which are still being executed).

| beat | owner file | layer / signal | word | onset | current at / attack / amount (release) | peak offset now | verdict | new at (peak) |
|---|---|---|---|---|---|---|---|---|
| B007 | b006-010 (signal, cue) → b001-005 nodes | `pulse-numbers-b007` on `b8-numbers`, `b8-numbers-shadow` | numbers | 26.088 | 26.115 / 0.08 / 0.14 (0.35) | **+107** | retime + reshape; also drive `numeral-reflection` | **25.918** (26.068) |
| B007 | b001-005 | `b8-numbers` scale base swell 1→1.18 (25.52–26.20, hold 25.69–25.88) + brightness 1→1.55 + `numeral-reflection` swell 1→1.10 | numbers | 26.088 | key swell, colour pop | **−398** (plateau start) | remove (second cue on the same mention, colour change, left 0.33 s early by the B007 take swap: Vosk "numbers" 2.19 s old take → 2.55 s new) | — |
| B007 | b001-005 | `b8-words` scale base swell 1→1.125 (25.02–25.45) | words | Vosk 25.665 | key swell | **−465** | remove (0.42 s before "numbers" < 0.5 s; keep the phrase's nuclear stress "words and NUMBERS", the existing signal) | — |
| B010 | b006-010 (signal, cue) → b011-015 node | `pulse-four-b010` on `received-four` | four | 47.130 | 47.195 / 0.08 / 0.16 (0.35) | **+145** | retime + reshape | **46.960** (47.110) |
| B009–B010 | — | canoe/yacht/galleon, "two/four/eight", "list", "yacht" | — | — | none | — | no add: boats and values enter on their names; "list"/"yacht" fall in the lookup move and the 50.0 cut | — |
| B016 | — | "numbers", "three vessels", "size" | — | — | none | — | no add (PLN-b016-020: order/entry moves are the cues) | — |
| B016 | b016-020 | `trial-left/right-impression-glint` (+ `trial-spring-die` set) | — | — | opacity flashes | unnamed | remove — already PLN-b016-020 D6 (J0005) | — |
| B017 | b016-020 | `era-reading-groove` + `era-groove-reflection` glint | — | — | decorative | unnamed | remove — already PLN-b016-020 D12 (J0005) | — |
| B017 | b016-020 | `pulse-guide-b017` on `ordinal-guide-body`/`-shadow` stretchY | SIZE | 95.795 | J0005 plan 95.692 / 0.15 / 0.10 | **+47** | retime | **95.625** (95.775) |
| B017 | — | "galleon" | galleon | ≈92.19 | none | — | no add (date tag lands on it; PLN-b016-020 D12) | — |
| B020 | b016-020 | `pulse-galleon-b020` on `rank-print-galleon` + contact shadow | GAL-leon's | 119.374 | J0005 plan 119.13 / 0.15 / 0.10 | **−94** | retime | **119.204** (119.354) |
| B021 | b021-025 | `pulse-numbers-b021` on `tag-galleon` | NUM-bers | 127.810 | 127.825 / 0.08 / 0.14 | **+95** | retime + reshape, only with tag at rest (B021-025 F2) | **127.640** (127.790) |
| B022 | — | "galleon"/"it" | — | — | none | — | no add (DEFECTS #9 rejected: "move it" names nothing new; isolation exit is the cue; B021-025 v2.1) | — |
| B024 | b021-025 | `pulse-galleon-b024` on `galleon` | GAL-leon | 150.597 | 150.580 / 0.08 / 0.12 | **+63** | retime + reshape, with yacht still 150.43–150.78 (F4b) | **150.427** (150.577) |
| B025 | b021-025 | new `pulse-yacht-b025` on `motor-yacht` | yacht | 158.380 | — | — | add | **158.210** (158.360) |
| B021/B026 | b021-025 | `size-column-ring`, `runabout-size-ring` | — | — | static markers (no flash) | — | keep (position markers, not cues) | — |
| B028 | b026-030 | ring node `pulse-origin` | AR-rows | 177.355 | ring flash, peak 177.46 | +105 | remove (arrows not on screen yet) | — |
| B029 | b026-030 → b021-025 node | ring node `pulse-yacht` → new `pulse-yacht-b029` on `motor-yacht` | yacht | 182.170 | ring flash, peak 182.16 | −10 | replace ring by scale pulse | **182.000** (182.150) |
| B029 | b021-025 | `motor-yacht` swell on "larger" | LAR-ger | 183.000 | keys | −50..0 | not a pulse; B026-030 job #2 sets peak 182.98 after the pulse release | — |
| B030 | b026-030 | ring nodes `pulse-kayak` + `pulse-canoe` | com-PARE | 190.085 | two rings at once, peak 189.83 | −255 ×2 | remove (unnamed, simultaneous) | — |
| B032 | b031-035 | `pulse-canoe-b032` on `chip-canoe` | ca-NOE | 199.365 | 199.295 / 0.08 / 0.15 | **+10** | retime + reshape (keep: sentence anchor of both comparisons) | **199.195** (199.345) |
| B032 | b031-035 | `pulse-kayak-b032` on `chip-kayak` | KA-yak | 199.665 | 199.655 / 0.08 / 0.15 | **+70** | remove (0.30–0.36 s after canoe; its capsule draw is its cue) | — |
| B032 | b031-035 | `pulse-canoe-b032b` on `chip-canoe` | ca-NOE (2nd) | 204.860 | 204.770 / 0.08 / 0.15 | −10 | remove (`capsule-canoe-again` lands on it: one cue per mention) | — |
| B034 | b031-035 | `pulse-houseboat-b034` on `chip-houseboat`, `-teal` | HOUSE-boat | 220.565 | 220.573 / 0.08 / 0.15 | **+88** | remove (glaze + ray entering) | — |
| B034 | b031-035 | `pulse-speedboat-b034` on `chip-speedboat`, `-amber` | SPEED-boat | 221.370 | 221.383 / 0.08 / 0.15 | **+93** | remove (amber glaze entering) | — |
| B034 | b031-035 | `ray-*-ring`, `ray-*-halo` | — | — | ray end markers, held | — | keep (part of the ray graphic; draw timing is B031-035 job #4) | — |
| B035 | b031-035 | ring node `speedboat-ring-pulse` (2 swells 225.8–228.77 local) | (size / speedboat) | 229.785 | ring, swell 2 ≈ 0.51 s after "speedboat" (B031-035 N11) | ≈ +545 | remove | — |
| B035 | b031-035 | new `pulse-speedboat-b035` on `chip-speedboat-amber` + `speedboat-pin` | SPEED-boat | 229.785 | — | — | add | **229.615** (229.765) |
| B001–B005 | b001-005 | `flash1/2-glare/-glow/-bezel-spill` | — | — | CRT screen wake (story event, approved) | — | keep (not an emphasis cue) | — |
| B004–B008 | b001-005 | `junction-ring`, `b8-`/`handoff-junction-ring` | — | — | trace marker, static | — | keep | — |

Verdict counts (cues in scope, glints and markers included): **retime 7** (B007, B010, B017 guide, B020 galleon, B021,
B024, B032 canoe) · **add 3** (B025 yacht, B029 yacht replacing its ring, B035 speedboat replacing its ring) ·
**remove 14** (B007 words swell, B007 numbers swell+brightness+reflection swell, kayak-b032, canoe-b032b, houseboat-b034,
speedboat-b034, 4 B026–B030 rings, speedboat-ring-pulse, 3 B016–B020 glint sets already in J0005) · **keep (not cues) 5 sets**.

## 4. Coordination with the stretch plans (one job per fragment, no duplicates)
| this plan | supersedes / executes as | status |
|---|---|---|
| P1 B001–B010 | new (no stretch plan covers B007/B010 pulses) | ready |
| P2 B016–B020 | corrects PLN-b016-020 rows 13–14 cue values (J0005 running): 95.692 → **95.625**, 119.13 → **119.204** | after J0005 ends (lock b016-020); if J0005 has not written rows 13–14 yet, Ravi passes these values to J0005 instead and P2 is dropped |
| P3 B021–B025 | **is** B021-025 job #2 (same values, v2.1) | run as that row; deps F2 (tag at rest) and F4b (yacht still) |
| P4 B026–B030 | **is** B026-030 job #1 (same values, v2.1) | run as that row; locks b026-030 + b021-025 → serialise with P3 |
| P5 B031–B035 | **is** B031-035 job #1 (same values, v2.1) | run as that row; `speedboat-ring-pulse` deletion also sits in PLN-b016-020 row 16 → whichever runs second asserts absence and skips |
Stretch-plan REVIEW jobs keep their pulse checks; V-rows below are the numbers they use.

## 5. EXECUTION LIST
| # | category | fix | exact target | depends | files / lock | estimate (STATS 22:46) | playbook |
|---|---|---|---|---|---|---|---|
| P1 | JSON-P | objective | b006-010: `signals.pulse-numbers-b007` and `pulse-four-b010` → amount 0.10, attack 0.15, release 0.20; `cues.say-numbers-b007` 26.115 → **25.918**; `cues.say-four-b010` 47.195 → **46.960**; `mention`/`sync` = "peak = at+0.15 = stressed onset − 20 ms (waveform, PLN-PULSE-RETIME §2)". b001-005: `b8-numbers.tracks.scale.base` → 1 (keep its `add`); `b8-numbers.tracks.brightness` → 1; `numeral-reflection.tracks.scale` → `{"base":1,"add":[{"signal":"pulse-numbers-b007","out":"scale","gain":1}]}`; `b8-words.tracks.scale` → 1. Assert old values first. `received-four` (b011-015) untouched | — | b006-010 + b001-005 | JSON-P 0:42 (n=2, 0:28–0:56) + JSON-1 0:34 (n=4, 0:27–0:35) | playbooks/JSON-P.md |
| P2 | JSON-P | objective | b016-020: `signals.pulse-guide-b017.at` [95.692] → **[95.625]**; `signals.pulse-galleon-b020.at` [119.13] → **[119.204]**; sync strings: "onset 95.795 (/s s/ midpoint) / 119.374 (/g/ burst), waveform". Assert voice-17 time[0] 91.811667 and voice-20 114.745 unchanged by J0005 (else re-derive onsets, deviation to PLAN) | J0005 done | b016-020 | JSON-P 0:42 (n=2, 0:28–0:56) | playbooks/JSON-P.md |
| P3 | JSON-P | objective | = B021-025 #2: shape 0.10/0.15/0.20; `say-numbers-b021` **127.640**, `say-galleon-b024` **150.427**; add `pulse-yacht-b025` (cue **158.210**) on `motor-yacht` scale | B021-025 F2, F4b | b021-025 | JSON-P 0:42 (n=2) | playbooks/JSON-P.md |
| P4 | JSON-P | objective | = B026-030 #1: delete nodes `pulse-origin`, `pulse-yacht`, `pulse-kayak`, `pulse-canoe`; add `pulse-yacht-b029` (cue **182.000**) on `motor-yacht` scale | after P3 (b021-025 lock) | b026-030 + b021-025 | JSON-P 0:42 (n=2) | playbooks/JSON-P.md |
| P5 | JSON-P | objective | = B031-035 #1: keep+reshape `pulse-canoe-b032` cue **199.195**; delete kayak-b032, canoe-b032b, houseboat-b034, speedboat-b034 (+ cues + `scale.add`); delete node `speedboat-ring-pulse` (skip if absent); add `pulse-speedboat-b035` cue **229.615** on `chip-speedboat-amber` + `speedboat-pin` | — | b031-035 | JSON-P 0:42 (n=2) | playbooks/JSON-P.md |
| P6 | RND-R **RQ** | objective | 30 fps 1280×720, `--no-overlay --no-audio`, one window per kept/added cue: peak −0.5..+0.6 s (10 windows, 11 s of video) on each fragment's branch head | P1–P5 (each its own) | none | 6.9 s per s of video (n=6) × 11 s ≈ 1:16 + RND-R median 2:02 (n=18, 1:06–5:34) per batch | playbooks/REVIEW.md |
| P7 | REVIEW | objective | V1–V7 below, per fragment, different agent | P6 | none | CHK 1:37 (n=37, 1:01–3:51) per fragment | playbooks/REVIEW.md |
| P8 | PUSH | — | push each fragment branch `muse/sz-<stretch>`; integrator merges after its REVIEW PASS | P7 | — | PUSH 0:16 (n=7, 0:12–0:30) per branch | playbooks/PUSH-INTEGRATE.md |

Parallel: P1, P5 and (after J0005) P2 run at once (different locks); P3 → P4 in series (b021-025). P6 renders one at a time
in the queue. Total if serial, own rows only: 5 × 0:42 + 0:34 + 5 × ~2:02 + 5 × 1:37 + 5 × 0:16 ≈ 21:30 (medians; P3–P5
counted once, inside their stretch plans).

## 6. VERIFICATION LIST (REVIEW measures; numbers, not opinions)
- **V1 JSON:** the only pulse signals in B001–B010 and B016–B035 are: numbers-b007, four-b010, guide-b017, galleon-b020,
  numbers-b021, galleon-b024, yacht-b025, yacht-b029, canoe-b032, speedboat-b035 (10). Each: amount 0.10, attack 0.15,
  release 0.20, one `at`; `at + 0.15 − (onset − 0.020)` within ±0.005 s of the §3 table. No orphan `say-*` cue, no
  signal without a `scale.add`/`stretchY.add` user. Nodes absent: `pulse-origin`, `pulse-yacht`, `pulse-kayak`,
  `pulse-canoe`, `speedboat-ring-pulse`, the J0005 glint sets. `b8-numbers` scale base and brightness constant 1,
  `b8-words` scale constant 1. Validator 0/0/0.
- **V2 measured peak offset (rendered frames, 30 fps):** for each of the 10 cues, measure the target's size per frame
  (bbox width of the object vs a rest frame, difference-mask, 1280×720), fit a parabola through the max frame and its two
  neighbours → sub-frame peak time; offset = peak − onset. PASS: every offset in **−40..0 ms** (expected −20 ±10).
  Peak scale 1.10 ±0.01 of rest; no brightness/colour change > 2 levels mean in the object box.
- **V3 spacing:** sorted peaks of all pulses ≥ 0.5 s apart, including B011–B015's; no other primary event (entry, move,
  draw) starting or ending within ±0.25 s of any peak (check with the scene inventory); target at rest ≥ 0.83 s before
  each `at` (30 fps frames; `received-four` B010: measure — entry fade ends ≈ 46.20, i.e. 0.76 s before 46.960; if < 0.83 s
  and visible as one motion, report to PLAN, do not shift the pulse off-sync).
- **V4 untouched:** frames outside each pulse window (±0.4 s) md5-identical to the pre-job render where nothing else
  changed; audio bit-identical (no audio edits in this plan).
- **V5 owner's eye:** 412×915 phone screenshots in motion over each window: the pulse reads as a single soft swell on
  the named object, no pop.
- **V6 B016–B020:** if P2 dropped (values given to J0005), V1/V2 apply to J0005's commit.
- **V7 live:** after integration, live branch page at 412×915 loads; spot-check 3 pulse windows.

## 7. BEFORE / AFTER effectiveness measures
| metric | how measured | BEFORE (now) | AFTER target |
|---|---|---|---|
| cues tied to a named on-screen object, peak outside −40..0 ms | §3 table (JSON + waveform onsets) | **14 of 16** in the built head (8 of 9 signals, 2 key swells, 4 of 5 rings) + 2 of 2 planned J0005 pulses | **0 of 10** (V2, rendered) |
| max \|peak − onset\| | §3 | **545 ms** (B035 ring, from B031-035 N11); 465 ms measured here (B007 words swell); worst signal +145 ms (B010) | ≤ 40 ms, target 20 |
| cue pairs < 0.5 s apart / overlapping on one object | §3 | **5** (B007 words↔numbers swells 0.49 s; B007 numbers swell↔pulse; B029 ring↔swell; B030 rings simultaneous; B032 canoe↔kayak 0.36 s) | 0 |
| decorative/unnamed glints & rings | node inventory | **9** (pulse-origin, pulse-kayak, pulse-canoe, speedboat-ring-pulse, 3 J0005 glint sets, B007 two off-word swells) | 0 |
| pulse shape on spec (0.10 / 0.15 / 0.20, no colour) | JSON | 0 of 9 built signals (amount 0.12–0.16, 0.08/0.35); b8-numbers brightness 1.55 | 10 of 10 |

## 8. Open items / dependencies
- B007/B010 sit in Hadi-approved B001–B010 (v8). These rows are objective sync fixes decided by STANDARDS (no taste
  question); the visible change is a smaller, later swell on "numbers" and none on "words".
- B007 onset is ±25 ms (nasal chain "and numbers"); the −20 ms target keeps the peak inside the window across that range.
- P2 depends on J0005 not moving voice clips; P3 on B021-025 F2/F4b.
- Not re-measured here: the B035 ring offset (+545 ms) comes from B031-035 N11.

## Changelog
- v1, 2026-12-10 22:54:46–22:56:30 EST, 9fcd9d2f: first version. Inventory from `plans/plan/pulse-retime/inventory.py`
  (`pulses_now.json`) + node scan for swells/rings/glints; new waveform onsets B007/B010/B017/B020 (plots in
  `plans/plan/pulse-retime/plots/`); B021–B035 values from PULSE_ONSETS (parent 22:52: canoe kept, kayak dropped,
  houseboat/speedboat removed, B035 229.615); found and planned the B007 key swells (left early by the take swap, colour pop).
