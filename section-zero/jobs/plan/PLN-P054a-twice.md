# PLN-P054a: the quoted "twice" token, B013–B015
- stage: PLAN (OBSERVE folded in)   - job: J0073 (JOBS.md)   - pending job: P054a   - feeds: the combine job that merges P054a/b/… into one live update
- upstream: PLN-values-vs-directions.md (P013, §4 L1), Hadi 02:29 ("twice should appear in a quotation mark… show the twice as a token and indicate that it belongs to the numbers and not the words"), Hadi 02:41 ("animation should also get richer a bit")
- downstream: EXECUTE (IMG-T + JSON-M + JSON-P rows below), VERIFY (V-list), then the combine job
- stretch: b011-015 only (fragment `system/scenes/section-zero/b011-015.json`). Root untouched.
- evidence: live frames at v33+ (warm_png, pipeline/wt), `plans/jobs/J0073-twice-plan/sheet.jpg` (8 frames, 60.2–83.0 s)

## 1. What the live picture does now (observed)
| scene s | spoken | on screen |
|---|---|---|
| 62.21 | "Eight is **twice** four" | brass folding rule swings its second leaf open from the hinge pin at 4 toward 8. Tray otherwise empty above the line. |
| 65.30 | "…meant **twice** a yacht?" | galleon sticker + name label have just landed over 8; rule lies 0–8, pin at 4. |
| 70.97 | "Now a canoe is **twice** a yacht" | labels traded: galleon over 2, yacht over 4, canoe over 8. Rule unchanged. |
| 75.99 | "…anything **twice** yacht's number" | "anything" slip is being lowered onto 8 by the setting tool (Hadi asked to keep this entrance as is). |
| ~79.45 | new line "That **twice** belongs to the numbers, not to the words." | still picture: galleon/yacht/anything labels and the rule. Brass glint (matching-brass-span-1/-2) still keyed to the OLD words "arithmetic relationship". |
| 80.9–81.6 | ("not to the words") | galleon and yacht fade out (names leave); "anything" stays a moment; rule stays into B016. |
Word "twice" is spoken **5 times** and is never shown. The numbers (2, 4, 8) are dark green ink (measured #184B36), the names are near-black ink on cream labels (#1F2418). Nothing on screen says which side "twice" belongs to.

## 2. The idea (one sentence)
"twice" becomes a small quoted sticker, **printed in the numbers' green ink**, that is born at the ruler's hinge, stays with the numbers while the names get traded, and on the new line lifts and seats itself on the brass 4→8 span while the names fade away — so the viewer *sees* that twice belongs to the numbers.

## 3. Token design (asset)
- Text: `“twice”` with typographic curly quotes, lower case, Noto Sans Bold (the label font already used on the tray name labels).
- Material: 1D stage = thick die-cut sticker, same build as the `chip-*` stickers (`assets/opening/muse/final/chip-yacht.webp` is the reference: cream die-cut edge, ~2 poker chips thick, tight contact shadow). Body cream #F1E6CF, ink **#184B36** (sampled from the numerals: colour carries the meaning "this is number stuff"). Contrast ink vs body ≈ 9:1 (≥ 7:1 target; measure on the made asset). Body edge vs tray ≥ 3:1 or a 2 px darker rim (STANDARDS §6 plaque row).
- Size: cap height ≥ **34 px at 1280×720** as rendered (STANDARDS label rule). Expected display box ≈ 170×64 px; make the image at 2× (≈ 340×128) like the chips.
- Two images: `twice-token.webp` (sticker) and `twice-token-shadow.webp` (shadow-only pass), so the lift can grow the shadow, exactly like `sticker-yacht` / `sticker-yacht-shadow`.
- Made by script (PIL or Blender sticker script already used for the 1D stickers: plans/playbooks/IMG-T.md, BL-S.md). Path: `system/scenes/assets/opening/muse/b011-015/<J>-twice-token.webp` (+ `-shadow`). Registered in the b011-015 fragment `assets` with sha256.

## 4. Motion, mention by mention (all keys tied to the placed voice: see §6)
Node: new group `twice-token` (children: shadow image, token image) placed **inside `folding-rule`**, so it inherits the rule's transform and its existing fade-out in B016 (it belongs to the ruler, so it leaves with the ruler). Rest position R1 = above the 4→8 span midpoint, ~95 px above the brass (group coords ≈ x 160, y 330; measured: tick-4 x −5, tick-8 x 323). R1 clears every label in the stretch (yacht label over 4, galleon/canoe/anything over 8) — VERIFY measures ≥ 12 px clearance at each frame.

| # | word (scene s now) | motion | why it communicates | timing rule |
|---|---|---|---|---|
| M1 | "Eight is **TWICE** four" 62.21 | **Enter**: token rises out of the hinge pin at 4 (start scale 0.6, opacity 0) to R1, scale 1.0, decelerate ease (0,0,0.2,1), 0.29 s; shadow grows with it. | Born where the rule measures 4 and 4 again: twice comes from the measuring, i.e. from the numbers. Starts at the same point as the leaf swing, so the two read as one gesture. | settled at /t/ onset − 0.02 (enter starts onset − 0.31). |
| M2 | "…meant **TWICE** a yacht?" 65.30 | **Question lean**: token tilts 8° and leans 12 px toward the galleon label (standard ease 0.39 s, peak at onset − 0.02), holds through "yacht?", returns upright in the pause after (0.39 s). Never touches the label (gap ≥ 12 px). | Acts out the question "does twice live in the word galleon?" without answering it. | galleon must be at rest ≥ 0.5 s before the lean starts; no other pulse inside it. |
| M3 | "Now a canoe is **TWICE** a yacht" 70.97 | **Pulse in place** (scale 1.10, attack 0.15, release 0.20). During the label trade before it (≈68.0–70.3) the token does **not** move. | The names swapped, twice didn't: it stayed with the numbers. | peak at onset − 0.02; token at rest ≥ 0.83 s (it has been still since M2 return). |
| M4 | "anything **TWICE** yacht's number" 75.99 | **No motion.** | The "anything" entrance owns this moment (one primary event; Hadi kept it as is). | — |
| M5a | new line "That **TWICE**…" ≈79.45 | **Lift**: scale 1.0→1.12, shadow offset ×2 and softer, 0.15 s attack, peak at onset − 0.02. | Picks the token up: "this one, the twice". | peak at /t/ onset − 0.02. |
| M5b | "…belongs to the **NUM**bers" | **Seat**: token travels down (one eased arc, standard ease, 0.45 s, peak speed ≤ 6 px/frame) from R1 onto the brass rule, centred on the 4→8 span, scale back to 1.0, shadow back to contact. At the same moment the brass glint (`matching-brass-span-2`, the 4→8 leaf) re-keyed from the old "arithmetic" cues: opacity 0.76 at "NUM" onset − 0.02. `matching-brass-span-1` (0→4) is retired (opacity 0, why: "superseded by twice token seat, P054a"): a second glint on "TWICE" would be a second event inside M5a. | Twice physically attaches to the measured span 4→8 (the doubling), lying on the brass like a stamped tag. | lands (end of travel) at "NUM" onset − 0.02; travel starts onset − 0.47. |
| M5c | "not to the **WORDS**" | Existing name fade (galleon, yacht labels) re-keyed so the fade **starts** at "WORDS" onset − 0.02 and lasts 0.40 s (exit ease (0.4,0,1,1)). Token stays seated. "anything" keeps its current timing (Hadi). | Names pull away while twice stays on the numbers. | fade start at onset − 0.02. |
After M5c the token rides the rule; the rule's existing B016 fade (CND-1: fades in place) takes the token with it. No new exit.

Count: 5 mentions → 4 cues (M4 deliberately none). Never two primary events at once: M1 shares its origin with the leaf swing (check V7); M5b's glint is the same event as the seat (lands together).

## 5. Execution list
| step | cat | owns | exact change | depends | verify |
|---|---|---|---|---|---|
| E1 | IMG-T | assets/opening/muse/b011-015/ | make `twice-token.webp` + `twice-token-shadow.webp` per §3; register both in fragment `assets` with w/h/sha256 | — | V1 |
| E2 | JSON-M | b011-015 fragment | add group `twice-token` inside `folding-rule` (children shadow + token), box at R1, `time` from M1 start to `closing-cut`; `why` on every node | E1 | V2 |
| E3 | JSON-M | b011-015 | M1 enter keys (y, scale, opacity, shadow scale) | E2, voice placed | V3, V4 |
| E4 | JSON-M | b011-015 | M2 lean keys (rotate, x) out-and-back | E2 | V3, V4 |
| E5 | JSON-P | b011-015 | M3 pulse: new signal `pulse-twice-b014` (same shape as `pulse-8-b012-15`), added to token `scale.add` | E2 | V4 |
| E6 | JSON-M | b011-015 | M5a lift + M5b seat keys (x, y, scale, shadow offset/blur) | E2 | V3, V4 |
| E7 | JSON-P | b011-015 | re-key `matching-brass-span-2` to M5b; retire `matching-brass-span-1` (opacity 0 + why); remove use of cues `arithmetic-arithmetic` / `arithmetic-relation` in this fragment (cues themselves live in root: leave them, root owner deletes later) | E6 | V4, V6 |
| E8 | JSON-M | b011-015 | re-key galleon/yacht name fade to M5c | E6 | V4 |
| E9 | CHK | — | validator 0/0/0; warm_png frames + contact sheets per V-list | E1–E8 | V5–V8 |
All times are written as new fragment cues named `twice-m1 … twice-m5c`, each = the measured stressed-syllable onset in the placed take (see §6), so a re-take only changes 6 numbers.

## 6. Timing source (important)
P051 is replacing every B013–B031 line with Ravi-voice takes (Hadi 02:32, iteration voice). The scene-second values in §1/§4 are from the **current** clone/cut takes (scratch-final/audio/word_times.json) and are for orientation only. EXECUTE must measure the onsets on the **placed** take in its branch (waveform /t/ of "twice", /n/ of "numbers", /w/ of "words": STANDARDS §1 checklist, not Vosk word starts) and write them into the `twice-*` cues. Cue clock: fragment group clock, currently scene − ≈3.5 s here (fold-measure-twice 58.713 ↔ spoken 62.208); derive from the group `time`, never assume. If P051 lands first, EXECUTE rebases on it; if this lands first, P051's re-snap must move the `twice-*` cues too (note it in the combine job).

## 7. Verification list
| check | method | pass |
|---|---|---|
| V1 | asset: PIL measure | text exactly `“twice”`; ink #184B36 ± 6; ink vs body ≥ 7:1; cap ≥ 34 px as rendered; shadow pass aligned (0 px offset at rest) |
| V2 | validator + json diff | 0 errors/warnings; only b011-015 changed; no key outside B013–B016 changed except the listed nodes |
| V3 | warm_png contact sheet, 30 fps around each of M1, M2, M5b (±0.6 s) at 1280×720 + 412×915 portrait screenshot | token motion eased (no linear segments, no overshoot pop), peak speed ≤ 6 px/frame, token locked to the rule (0 px drift relative to the hinge pin during the rule's own motion), never overlaps a label (≥ 12 px) |
| V4 | onsets vs JSON | M1 settle, M2 lean peak, M3 pulse peak, M5a peak, M5b landing, M5c fade start each at −40…0 ms of its measured onset; pulses ≥ 0.5 s apart |
| V5 | contrast over time | token ink vs body ≥ 7:1 and body edge vs tray ≥ 3:1 on every frame it is visible, incl. grade keys |
| V6 | old glint | `matching-brass-span-1` never visible; span-2 glint visible only at M5b |
| V7 | one-gesture check at M1 | watched in motion at 30 fps: the token entry and leaf swing start from the same pin and read as one action (reviewer writes yes/no + frame strip) |
| V8 | identity outside 60.0–83.8 s (shifted by any P051 deltas) | sampled frames byte-identical; audio untouched (this plan changes no audio) |

## 8. Estimates (TIMINGS / tldr/STATS.md medians, 2026-12-11)
| item | category median (n) | estimate |
|---|---|---|
| E1 token + shadow | IMG-T 33:40 (n=2, IQR 17:55–49:24) | ~35 min (one sticker; reuse chip script) |
| E2–E4, E6, E8 motion | JSON-M 4:30 (n=20) ×5 | ~23 min |
| E5, E7 pulses/glint | JSON-P 1:11 (n=3) ×2 | ~3 min |
| E9 checks | CHK 2:00 (n=75) ×3 + RND-R 1:23 | ~8 min |
| integrate (by combine job) | PUSH 0:42 | ~1 min |
| **total EXECUTE** | | **~70 min** (asset dominates; median is from only 2 rows, so ±20 min) |

## 9. Blind spots
- R1 position and clearances are from 640-px contact frames; EXECUTE re-measures at full size.
- M2 (lean) is the only "acting" motion; if VERIFY V3/V7 or the reviewer judges it reads as decoration, drop to a plain M2 pulse (allowed fallback, no new plan).
- Exact take lengths come from P051; if the new B015 line grows, the M5 keys move with it (§6).
