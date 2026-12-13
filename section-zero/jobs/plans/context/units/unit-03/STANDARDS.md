# Unit 3 — STANDARDS (breaches only, for the unit PDF to carry)
Row 9798 LEARN-UNIT03-STANDARDS, 2026-12-12 (America/New_York). Unit 3 = B021 s2–B035 + B035.1 + B036 s1 hinge, transcript LOCKED 20:28. Source: `plans/knowledge/BREACHES.md` (generated 2026-12-12 18:50 EST by std_compact.py), anchored grep `^| B021..B035 |` = **64 breach rows** across 15 beats (B021 5, B022 4, B023 6, B024 5, B025 3, B026 1, B027 3, B028 2, B029 3, B030 3, B031 6, B032 8, B033 4, B034 5, B035 6). Measured values below are copied from that file; truncated source strings there stay truncated — re-measure before building, do not treat a truncated value as exact beyond the number shown.
## Hard caps first
- **Caption time ≤7 s** (band ≥0.83 / ≤7 s): 9 breaches — B021 7.62 s, B022 7.13 s, B027 10.79 s, B029 8.83 s, B030 8.79 s, B032 12.97 s, B033 8.76 s, B034 7.05 s, B035 12.47 s. Fix shape: split into caption chunks each 0.83–7 s; do not shorten the locked wording to fit.
- **Speech density ≤75%** of beat: 4 breaches — B023 83.7%, B025 81.6%, B030 75.2%, B032 77.2% (worse mode ravi). Fix shape: lengthen beat window / re-place clips, never time-stretch voice.
- **Voice pace 4.8–5.4 syl/s, fail >5.5**: 1 measured breach — B032 6.02 syl/s (worst playing take B032-01 mixed). No other B021–B035 beat has a voice_pace breach row; that is absence of a breach row, not proof every take was pace-measured.

## Exemptions — Hadi decisions, not fixes
- **13-arrow / label counts:** Hadi's thirteen-arrow rule (every local space shown with 13 arrows; labels vary, all 13 early, 5–8 later) outranks the generic clutter bands (≤6 labels, ≤8 chunks). B031–B035 clutter rows (12–15 labels, 12 chips + 12 rays + 3 axis labels) are therefore **named, not ordered removed**: the PDF must show the intended vessel map; any reduction is Hadi's call, not a standards fix. Same for B031's 7 new vessel plaques (intended picture).
- **wpm monosyllable inflation:** `std.narration.speech_wpm` breaches on all 15 beats (185–281 wpm vs 140–170) overstate pace on monosyllable-heavy lines (e.g. B033 notes this explicitly). Judge pace by syl/s (4.8–5.4) where measured; wpm alone does not order a re-take. New-term rows (≤140 wpm) inherit the same caution.
- Unit-boundary gap: B021's 2.46 s gap before is a unit boundary (band 1.5–2.0 s there), still over that band — named as a boundary, not silently passed.

## Pending Learning ATOM rows covering breaches (checked 2026-12-12, all status: pending, owner ravi)
- 6136 ATOM-B031-EVENT-SPACING — B031 event spacing (12 events, 4.34 ev/s, entries ~0.27–0.37 s apart vs ≥0.5 s).
- 6137 ATOM-B032-DENSITY — B032 density; note its objective measures clip-sum 124% (overlapping clips) vs BREACHES speech density 77.2% — different measures, both pending, builder verifies on staging first.
- 6994 ATOM-B032-CAPTION-TIME (12.97 s), 6995 ATOM-B035-CAPTION-TIME (12.47 s), 6996 ATOM-B033-CAPTION-TIME (8.76 s).
- 6119 ATOM-B030-DENSITY — objective measures 83% clip/beat vs BREACHES 75.2% speech/beat; different measures, both over ≤75%.
- No pending ATOM row cited here covers: caption time B021/B022/B027/B029/B030/B034, density B023/B025, voice pace B032. Those breaches remain uncovered by the six rows above — do not read this section as 'all hard caps have a fix queued'.

## B035.1 — unmeasured
B035.1 (new bridge beat, "So speed needs its own direction, perpendicular to both. Can you find it?") has **0 rows in BREACHES.md** — it is new and **unmeasured**, not breach-free. No caption-time, density or voice-pace number exists for it yet; the PDF must not carry invented numbers for B035.1. B036 s1 hinge likewise has no row in this B021–B035 extract.

## All 64 breaches by beat (hard caps in full above; rest rule: measured vs band)

### B021 (5)
- `std.pacing.gap_before`: 2.46 s speech gap (B020 ends cut 119.38 -> B021 starts 121.84), unit boundary — band 0.6/0.8-1.0/1.2 s (1.5-2.0 unit boundary)
- `std.pacing.gap_max`: max gap 2.46 s — band <=2.0 s unit boundary / <=1.2 s between lines
- `std.legibility.caption_time` **[hard cap]**: 7.62 s on screen — band >=0.83 / <=7 s
- `std.narration.speech_wpm`: 278 wpm speech-only (28 words / 6.05 s speech) — band 140-170 wpm
- `std.narration.new_term`: 'plane'/'point' introduced at 212 wpm running, 2.46 s pause before line — band new term <=140 wpm + >=0.6 s pause

### B022 (4)
- `std.legibility.caption_time` **[hard cap]**: 7.13 s on screen — band >=0.83 / <=7 s
- `std.story.signpost`: 0 spoken signposts (one of 21 beats with none) — band >=1 spoken or visual
- `std.narration.speech_wpm`: 245 wpm clip (26 words / 6.36 s clip) — band 140-170 wpm
- `std.narration.new_term`: 'history' question introduced at 202 wpm running, 0.90 s pause before line — band new term <=140 wpm + >=0.6 s pause

### B023 (6)
- `std.pacing.gap_before`: 1.37 s (B022 speech ends cut 135.96 -> B023 starts 137.33) — band 0.6/0.8-1.0/1.2 s (1.5-2.0 unit boundary)
- `std.pacing.gap_after`: 1.21 s (B023 ends cut 143.78 -> B024 starts 144.99; -40 dB check 1.02 s, threshold-sensitive) — band 0.8-1.0 target / 1.2 cap
- `std.pacing.gap_max`: max gap 1.37 s — band <=2.0 s unit boundary / <=1.2 s between lines
- `std.pacing.density` **[hard cap]**: 83.7% (6.280 s speech / 7.500 s beat 139.245-146.745; both modes play [voice-023:ravi=ravi-b023]; -40 dB cross — band <=75%
- `std.narration.speech_wpm`: 216 wpm clip (24 words / 6.67 s Ravi take) — band 140-170 wpm
- `std.narration.new_term`: era axis introduced at 192 wpm running, 1.37 s pause before line — band new term <=140 wpm + >=0.6 s pause

### B024 (5)
- `std.pacing.gap_before`: 1.21 s cut (B023 speech ends 143.78 -> B024 starts 144.99; -40 dB cross-check 1.02 s, threshold-sensitive) — band 0.6/0.8-1.0/1.2 s (1.5-2.0 unit boundary)
- `std.pacing.gap_max`: max gap 1.21 s — band <=2.0 s unit boundary / <=1.2 s between lines
- `std.story.signpost`: 0 spoken signposts (one of 21 beats with none) — band >=1 spoken or visual
- `std.narration.speech_wpm`: 241 wpm clip (20 words / 4.97 s ravi clip) — band 140-170 wpm
- `std.narration.new_term`: 'yacht' test introduced at 203 wpm running, 1.21 s pause before line — band new term <=140 wpm + >=0.6 s pause

### B025 (3)
- `std.pacing.density` **[hard cap]**: 81.6% (6.090 s speech / 7.467 s beat 152.645-160.112; both modes play [voice-025:ravi=ravi-b025]; -40 dB cross — band <=75%
- `std.narration.speech_wpm`: 281 wpm cut speech (26 words / 5.55 s speech) — band 140-170 wpm
- `std.narration.new_term`: 'runabout'/'motorboat' introduced at 209 wpm running, 1.06 s pause before line — band new term <=140 wpm + >=0.6 s pause

### B026 (1)
- `std.narration.speech_wpm`: 221 wpm clip (23 words / 6.247 s ravi clip; cut 226 wpm) — band 140-170 wpm

### B027 (3)
- `std.sync.entry`: ours arrows group starts 166.733, 1.51 s before voice-027 clip start 168.246 (cut: dot on 'arrow', arrow 1 und — band entries start >=0.2 s before the word, err late never early
- `std.legibility.caption_time` **[hard cap]**: 10.79 s on screen — band >=0.83 / <=7 s
- `std.narration.speech_wpm`: 195 wpm (35 words / 10.79 s caption/narration span) — band 140-170 wpm

### B028 (2)
- `std.sync.entry`: canoe-set opacity film 171.868-172.802 + kayak-set film 172.602-173.535 (node 169.735-170.668 / 170.468-171.40 — band entries start 0.2-0.5 s before the word, err late never earl
- `std.narration.speech_wpm`: 207 wpm (20 words / 5.8 s speech) — band 140-170 wpm

### B029 (3)
- `std.legibility.caption_time` **[hard cap]**: 8.83 s on screen (132 chars, whole voice clip) — band >=0.83 / <=7 s
- `std.attention.one_idea`: 4 sentences — band 1-2 sentences/beat, flag >=4
- `std.narration.speech_wpm`: 185 wpm (25 words / 8.1 s speech) — band 140-170 wpm

### B030 (3)
- `std.pacing.density` **[hard cap]**: 75.2% (7.840 s speech / 10.423 s beat 195.945-206.368; both modes play [take-30:ravi=ravi-b030]; -40 dB cross- — band <=75%
- `std.legibility.caption_time` **[hard cap]**: 8.79 s on screen — band >=0.83 / <=7 s
- `std.narration.speech_wpm`: 211 wpm (33 words / 9.4 s speech) — band 140-170 wpm

### B031 (6)
- `std.density.new_elements`: 12 events, 7 new vessel plaques+rays arrive (coracle first), newL=2, text=12 — band <=3-4 new elements per beat
- `std.density.event_spacing`: 12 events, 4.34 ev/s; new chip entries ~0.27-0.37 s apart (chip-coracle/longship/trireme/carrack/speedboat/hou — band >=0.5 s between events (<=2/s)
- `std.clutter.chunks`: 18 elements (3 layers + 15 text), >12 = defect — band <=8 chunks
- `std.clutter.labels`: 15 labels — band <=6
- `std.attention.new_labels`: 8 new labels (15 labels total) — band <=2 (target 1)
- `std.narration.speech_wpm`: 226 wpm live (7 words / 1.857 s speech; cut 264 wpm, 7/1.59 s) — band 140-170 wpm

### B032 (8)
- `std.pacing.density` **[hard cap]**: 77.2% worse mode ravi (8.668 s speech / 11.233 s beat 209.135-220.368, takes [voice-b032-01..05:ravi=ravi-b032 — band <=75%
- `std.pacing.voice_pace` **[hard cap]**: 6.02 syl/s (worst playing take B032-01 mixed; per take, calibrated peak−50 dB scan with −35 dB 10 ms cross-che — band 4.8–5.4 syl/s, fail >5.5
- `std.clutter.chunks`: 12 word chips + 12 rays + 3 axis labels visible in frame (census metadata counts only 1 layer/0 text, inherite — band <=8 chunks, >12 defect
- `std.clutter.labels`: 12 word labels (+3 axis labels) — band <=6 labels
- `std.legibility.caption_time` **[hard cap]**: 12.97 s voice/caption span — band >=0.83 / <=7 s
- `std.attention.one_idea`: 5 sentences — band 1-2 sentences/beat, flag >=4
- `std.narration.speech_wpm`: 189 wpm (36 words / 11.4 s speech) — band 140-170 wpm
- `std.narration.new_term`: hovercraft is a new word (no 1D number); live clip before its sentence overlaps it (voice-b032-02 ends 214.405 — band new term <=140 wpm + >=0.6 s pause

### B033 (4)
- `std.clutter.chunks`: 12 word chips + 12 rays + 3 axis labels + 1 picture inset visible in frame (census metadata counts only 2 laye — band <=8 chunks, >12 defect
- `std.clutter.labels`: 12 word labels (+3 axis labels) — band <=6 labels
- `std.legibility.caption_time` **[hard cap]**: 8.76 s voice/caption span — band >=0.83 / <=7 s
- `std.narration.speech_wpm`: 207 wpm (22 words / 6.37 s speech; monosyllable-heavy lines) — band 140-170 wpm

### B034 (5)
- `std.clutter.chunks`: 12 word chips + 12 rays + 3 axis labels visible in frame (census metadata counts only 2 layers/0 text, inherit — band <=8 chunks, >12 defect
- `std.clutter.labels`: 12 word labels (+3 axis labels) — band <=6 labels
- `std.legibility.caption_time` **[hard cap]**: 7.05 s voice/caption span — band >=0.83 / <=7 s
- `std.narration.speech_wpm`: 234 wpm (20 words / 5.12 s speech-only cut segments) — band 140-170 wpm
- `std.narration.new_term`: houseboat/speedboat are new words (no 1D number) introduced at 164 wpm running / 234 wpm speech, no >=0.6 s pa — band new term <=140 wpm + >=0.6 s pause

### B035 (6)
- `std.pacing.gap_max`: max internal pause 2.38 s (file 5.88-8.26, film 243.70-246.08 mixed; cut 2.37 s 231.07-233.44, untagged, stati — band <=1.2 s between lines / <=2.0 s unit boundary
- `std.clutter.chunks`: 12 word chips + 12 rays + 3 axis labels visible in frame (census metadata counts only 1 layer/0 text, inherite — band <=8 chunks, >12 defect
- `std.clutter.labels`: 12 word labels + 3 axis labels — band <=6 labels
- `std.legibility.caption_time` **[hard cap]**: 12.47 s voice/caption span — band >=0.83 / <=7 s
- `std.attention.one_idea`: 4 sentences — band 1-2 sentences/beat, flag >=4
- `std.narration.speech_wpm`: 261 wpm mixed (32 words / 7.37 s speech-only -35 dB), 198 wpm ravi (32 / 9.68 s) — band 140-170 wpm
