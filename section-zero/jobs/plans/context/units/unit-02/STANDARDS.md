# Unit 2 — STANDARDS (breaches only, for the PDF builders)

Row 9867 LEARN-UNIT02-STANDARDS, 2026-12-12. Unit 2 = B009–B020 + B021 s1
"You guessed it right." (transcript LOCKED by Hadi 2026-12-12 19:19,
`TRANSCRIPT_v1.md`). Source: `plans/knowledge/BREACHES.md`, counts verified
2026-12-12 by `grep -c "^| B0xx |"` — measured counts match the expected
counts exactly, total **64**: B009 1 · B010 1 · B011 2 · B012 2 · B013 5 ·
B014 4 · B015 8 · B016 9 · B017 5 · B018 7 · B019 7 · B020 8 · B021 5.

How to read: **HARD** = hard cap (caption CPS/time, pacing density/gap,
sync entry — no `std.sync.*` breach exists in B009–B021) — these are the
lines/panels whose timing must not be drawn as-is in the PDF description.
**EXEMPT** = named exemption, not a fix (see §Exemptions). Everything else
is a soft breach. This file never edits the PDF/JSON/beat files; fixes ride
ATOM rows (verified pending ones cited per beat).

## B009 (1)
- HARD `std.pacing.density` 76.1% speech (5.730 s / 7.534 s beat,
  38.578–46.112 s) vs ≤75% — marginal, 1.1 pts over.

## B010 (1)
- HARD `std.pacing.density` 77.4% (3.640 s / 4.700 s, 46.112–50.812 s)
  vs ≤75%.

## B011 (2)
- HARD `std.pacing.gap_before` 0.18 s (voice-10 end 50.8117 → voice-11
  start 50.986667) vs 0.6–1.2 s. **Pending ATOM row 6472
  ATOM-B011-GAP-BEFORE** (verified pending, owner ravi): shift voice-11
  chain to a 0.65 s gap.
- EXEMPT `std.story.payoff_gap` 'name' 24.1 s (4 beats) vs 60–180 s —
  deliberate plant: "name tag" (B011) pays off in B015 "putting its name
  over eight". Do not propose cutting/stretching.

## B012 (2)
- `std.motion.ease_kind` 1 linear segment starting in beat
  (59.35→80.2 s, 20.85 s, spans B012–B015) vs decelerate/standard ease.
  **Pending ATOM row 6078 ATOM-B012-EASE-KIND** (verified pending).
- `std.transitions.hold` both sides <0.5 s event-free at B012 boundary
  vs ≥0.5 s on at least one side.

## B013 (5)
- `std.motion.ease_kind` same 59.35→80.2 s linear segment spanning the
  beat (covered by pending row 6078).
- `std.attention.one_idea` 3 sentences vs 1–2/beat — transcript is
  LOCKED; PDF answer is panel/balloon split, never a wording cut.
- `std.transitions.hold` both sides <0.5 s at B013 boundary.
- `std.story.signpost` 0 spoken signposts vs ≥1 spoken or visual —
  visual signpost in the panel can satisfy this.
- EXEMPT `std.story.setup_payoff` 'twice' B013@59.5 s → B014 (7.3 s),
  'anything' B013 → B015 (15.4 s) vs 60–180 s — deliberate teaching
  plants: "twice" is the unit's core thread (B013→B014→B015 quoted
  "twice"). Hadi wins; do not propose cutting.

## B014 (4)
- HARD `std.legibility.caption_time` 7.13 s on screen (66.945–74.075 s)
  vs ≤7 s — split the caption/balloons at a sentence boundary.
- `std.attention.one_idea` 3 sentences (66.8–74.9 s, 22 words) vs 1–2 —
  LOCKED transcript; panel split only.
- EXEMPT `std.story.setup` / `std.story.payoff_gap` 'watch' B014@66.8 s
  → B038@264.2 s (197.4 s, 24 beats) vs 60–180 s; 'labels'/'canoes'
  unclosed — 'watch' is a deliberate long plant into Unit 4; the
  unclosed words are census noise, not setups. Do not propose cutting.

## B015 (8)
- HARD `std.legibility.caption_cps` **21.9 CPS** (130 chars / 5.95 s,
  74.945–83.41 s) vs ≤17 target / **20 hard cap** — the unit's worst
  caption breach. **Pending ATOM row 6844 ATOM-B015-CAPTION-CPS**
  (verified pending). PDF balloons for B015 must split, not reproduce
  one 130-char caption.
- HARD `std.pacing.gap_after` 2.62 s (voice-15 end ~80.99 → voice-16
  start 83.612) and `std.pacing.gap_max` 2.62 s vs ≤1.2 s — same gap
  counted from both sides (see B016); one fix, not two.
- `std.motion.ease_kind` linear segment 59.35–80.2 s spanning beat
  (covered by pending row 6078).
- `std.story.signpost` 0 spoken signposts vs ≥1 — visual signpost can
  satisfy.
- EXEMPT (wpm, see §Exemptions) `std.narration.window_wpm` 171 wpm
  B011–B015 window; `std.narration.speech_wpm` 232 wpm (23 words /
  5.95 s); `std.narration.new_term_rate` quoted 'twice' at 163 wpm
  running. Governing metric is syl/s 4.8–5.4, not wpm.

## B016 (9)
- HARD `std.pacing.gap_before` 2.63 s (80.986 → 83.612) and
  `std.pacing.gap_max` 2.63 s vs ≤1.2 s — the B015→B016 gap above.
- HARD `std.legibility.caption_time` 7.40 s (83.612–91.012 s) vs ≤7 s.
- `std.attention.one_idea` 3 sentences (83.4–91.8 s) vs 1–2 — LOCKED;
  panel split only.
- `std.transitions.hold` B016 among failing boundaries.
- EXEMPT `std.story.setup` / `std.story.payoff_gap` 'size'→B017
  (8.4 s), 'larger'/'right'→B018 (15.5 s), 'order'→B019 (23.4 s) —
  deliberate size-line teaching chain; 'carefully'/'choose'/'vessels'/
  'farther' unclosed = census noise. Do not propose cutting.
- EXEMPT (wpm) `std.narration.speech_wpm` 186 wpm;
  `std.narration.new_term` 'size'/'vessels' at 165 running wpm.

## B017 (5)
- `std.transitions.hold` B017 among failing boundaries.
- EXEMPT `std.story.setup` / `std.story.payoff_gap` 'line'/'show'
  B017 → B022 (39.7 s) — deliberate plant into Unit 3 (the second
  direction); 'earlier'/'brings'/'mind' unclosed = census noise.
- EXEMPT (wpm) `std.narration.speech_wpm` 216 wpm (22 words / 6.12 s);
  `std.narration.new_term` 'earlier era' at 186 running wpm.

## B018 (7)
- HARD `std.pacing.gap_after` 0.50 s (voice-18 end 106.313 → voice-19
  start 106.812) vs 0.6–1.2 s — same gap as B019 gap_before.
- HARD `std.legibility.caption_time` 7.24 s (99.078–106.313 s) vs ≤7 s.
- `std.attention.one_idea` 3 sentences (98.9–106.8 s) vs 1–2 — LOCKED;
  panel split only.
- `std.story.signpost` 0 spoken signposts vs ≥1 — visual can satisfy.
- EXEMPT `std.story.setup` / `std.story.payoff_gap` 'smaller'→B025
  (53.8 s), 'change'→B038 (165.3 s, in-window); 'left'/'moves'/'saying'
  unclosed = census noise. Deliberate plants; do not propose cutting.
- EXEMPT (wpm) `std.narration.speech_wpm` 199 wpm.

## B019 (7)
- HARD `std.pacing.density` 79.6% (6.180 s / 7.767 s, 106.845–114.612 s)
  vs ≤75% — the unit's densest beat.
- HARD `std.pacing.gap_before` 0.50 s (106.313 → 106.812) and
  `std.pacing.gap_after` 0.43 s (voice-19 end 114.312 → voice-20 start
  114.745) vs 0.6–1.2 s.
- HARD `std.legibility.caption_time` 7.47 s (106.812–114.312 s) vs ≤7 s
  — longest in-unit caption hold.
- `std.transitions.hold` B019 listed among 6 failing boundaries in the
  INDEX/TRANSITIONS census (cue-based re-run reads 0 — disputed, treat
  as soft).
- EXEMPT `std.story.payoff_gap` 'meaning' 106.8 s in-window; 'order'
  23.4 s — the B016 size-order plant paying off here, deliberate.
- EXEMPT (wpm) `std.narration.speech_wpm` 184 wpm.

## B020 (8)
- HARD `std.pacing.gap_before` 0.43 s clip gap (114.312 → 114.745;
  speech gap 0.94 s) vs 0.6–1.2 s — same gap as B019 gap_after.
- HARD `std.pacing.gap_after` 2.46 s speech tail (cut 119.38 → B021
  121.84) and `std.pacing.gap_max` 2.46 s vs 1.5–2.0 s unit boundary —
  this is the Unit 2→3 hinge gap; same gap as B021 gap_before.
- HARD `std.legibility.caption_time` 7.08 s (114.745–121.825 s) vs ≤7 s.
- `std.story.signpost` 0 spoken signposts vs ≥1 — visual can satisfy.
- EXEMPT `std.story.setup` 'independently'/'represent' unclosed in
  live beats — the independence question is deliberately paid by
  B021's second number (Unit 3). Do not propose cutting.
- EXEMPT (wpm) `std.narration.speech_wpm` 195 wpm (178 wpm on the
  21-word wording); `std.narration.new_term` 'era'/'independently'
  at 154 wpm running.

## B021 (5) — ⚠ only s1 "You guessed it right." is in Unit 2
The other B021 lines (second number / plane / point) belong to Unit 3.
All 5 breaches below measure the whole B021 beat, so they are Unit 3's
to fix except where noted; the Unit 2 PDF carries only s1 and must not
draw these timings as Unit 2 panels.
- HARD `std.pacing.gap_before` 2.46 s (B020 cut 119.38 → B021 121.84)
  and `std.pacing.gap_max` 2.46 s vs 1.5–2.0 s unit boundary — this one
  IS the Unit 2 exit hinge (same gap as B020 gap_after).
- HARD `std.legibility.caption_time` 7.62 s vs ≤7 s — whole-beat
  measure, Unit 3 scope. **Pending ATOM row 5896 ATOM-CAPTION-B021**
  (verified pending; its gate note asks for a fresh re-measure or
  close).
- EXEMPT (wpm, Unit 3 scope) `std.narration.speech_wpm` 278 wpm
  speech-only (28 words / 6.05 s); `std.narration.new_term`
  'plane'/'point' at 212 wpm running — 'plane'/'point' are not in
  Unit 2 at all.

## Exemptions (named, not fixes)
1. **wpm vs syl/s.** Every `std.narration.*wpm*` / `new_term*` breach
   above (B015, B016, B017, B018, B019, B020, B021) is measured in
   words/min, but Hadi's governing pace metric is **syllables/s over
   speech only, band 4.8–5.4** (approved 2026-12-11; re-takes, never
   time-stretch). Short-word lines inflate wpm without breaking the
   syl/s band. No wpm breach becomes a fix until re-measured in syl/s
   and found outside 4.8–5.4; the transcript is LOCKED regardless.
2. **Deliberate story plants.** The `std.story.setup*` / `payoff_gap`
   breaches are the unit's teaching chain, planted on purpose and
   locked by Hadi: 'name tag' B011→B015, 'twice' B013→B014→B015,
   'watch' B014→B038, size/order B016→B017/B018/B019, 'line'/'show'
   B017→B022, 'smaller'/'change' B018→B025/B038, independence
   B020→B021. Short gaps here are the lesson landing, not a defect.
   Hadi wins — never propose cutting, moving or stretching them.
   'Unclosed' census words (carefully, vessels, earlier, left, …) are
   census noise, not setups.

## Verified pending Learning ATOM rows covering B009–B021
Checked 2026-12-12 in `plans/jobs/ctx/` front matter (family/id ATOM,
beat in B009–B021, status pending): **6472** ATOM-B011-GAP-BEFORE ·
**6078** ATOM-B012-EASE-KIND (also covers B013/B015 ease) · **6844**
ATOM-B015-CAPTION-CPS · **5896** ATOM-CAPTION-B021 (Unit 3 scope).
All other ATOM rows for these beats are done/withdrawn (5893, 6035,
6124, 6126, 6140, 6142, 6150, 6208) and are not cited as pending.
Hard breaches with no pending row yet: density B009/B010/B019, the
2.62 s B015→B016 gap, caption_time B014/B016/B018/B019/B020, the
0.43–0.50 s gaps at B018→B019→B020, the 2.46 s unit-boundary gap.
