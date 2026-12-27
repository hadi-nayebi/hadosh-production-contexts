# Unit 6 · Ravi v1 — independent review brief (prepared Dec 23, 2026, ~07:48 EST)

Review-prep only: the J10 build was still running when this was written.
Start this review the minute the build lands; do not review a partial
deliverable. Read-only, change no unit file, publish nothing.
Blender/ffmpeg `-t 1`, at most 2 Blender processes at once (memory).
Estimate ~25 min; 2× rule — at 50 min stop, keep evidence, report.

Method model: `unit5-ravi-v1/review/INDEPENDENT-REVIEW.md` (own
measurements from the delivered MP4, source WAVs, clean recording and
blends; evidence JSON/crops in this `review/` folder; verdict
pass / fail / flag per check, with the smallest correct fix + render
cost for any fail). Yardstick: `~/workspace/custom-skills/worker_review/SKILL.md`
Lessons + `section_zero_standards`. Inputs: `unit6-inventory/unit6-inventory.md`
(44 rows, 13 apply-on-upgrade, 4 Hadi's call), `clean-music/PLAN.md`,
the build's `deliver/CHANGES-LOG.md` + `deliver/QA-*.json` when present.

Expected deliverables (confirm names from the build report, don't assume):
`deliver/Unit-06-Ravi-v1.mp4` (music Option B), an Option A comparison
file, `deliver/HADI-QUESTIONS.md`, strips, scene in `work/`.

## 0. Frame map first (everything else depends on it)

- Cut 16 Unit 6 = 2,340 frames. Pauses net **+6** (+17 after "axes?",
  −11 after "come from?"), so v1 should be **2,346 frames**. Any other
  count is a fail until explained by the changes log.
- Derive the exact out↔Cut 16 frame map from the build log / pause map
  (`clean-music/logs/plan.json`), then **prove it by pixel match** at
  ≥6 spots (before F368, between the pauses, after F1633, last frame):
  right frame must beat ±10 neighbours; ~2 levels mean difference is
  re-encode noise, judge by average-brightness shift, not raw diff.
  Provisional map: out = orig before the first pause, orig+17 between
  pauses, orig+6 after the second. Word frames below are Cut 16 frames;
  convert with the proven map before judging any landing.
- Word frames from the production word list; no speech recogniser is
  installed. Voice must be sample-identical to Cut 16 outside the two
  pause edits (§3), which makes Cut 16 word positions exact.
- Reconcile the changes log against the 13 items below: every item is
  applied, or explicitly rejected/not-applied with a reason that becomes
  a flag or a Hadi question. A silently missing item is a fail.
  The 4 Hadi's-call items (U6-14 pause, U6-27 camera swing, U6-35
  "common origin", U6-44 chimes/music) must NOT be applied — verify
  picture/sound there is unchanged from Cut 16 apart from the pause map.

## 1. The 13 applied items — timing from curves AND pixels

For each: evaluated-curve landing **and** visible peak/full frame from
pixels (Unit 4 lesson: the key can be on the word while the light peaks
7 f early). Pass = lands 0/−1 f from the word, full size exactly 100%
(no overshoot past it except the intended bounce), settles before the
next move. Report a table like Unit 5 review §1 (item, word frame, v1
lands, Cut 16 landed).

| Item | Check | Cut 16 word frame |
|---|---|---|
| U6-04 ID labels "houseboat"/"cutter" | grow from ~3% dot in place (was fade, +7/+8 late), full on word, 3 bounces, leader lines arrive WITH the tag (see §2) | "houseboat" F62, "cutter" F81 |
| U6-07 role labels "a home"/"patrol" | grow in place, full on word (was fade, +1/+4) | "home." F233, "patrol." F278 |
| U6-09 pause after "axes?" | §3 (1.04 → ~1.6 s, +17 f) | "axes?" F368 |
| U6-11 drums glow | accent peak on "properties." | F461 |
| U6-20 origin/hearth glow | accent peak on "directions." | F988 |
| U6-21 "transport" arc+label | shifted +14, full on "goods." (was 14 early) | F1070 |
| U6-22 "sport" arc+label | shifted +8, full on "sport" (was 8 early) | F1132 |
| U6-25 cruise/houseboat glow | accent peak on "both" | F1247 |
| U6-32 step-arrow glow | accent peak on "direction" | F1545 |
| U6-33 pause after "come from?" | §3 (1.95 → ~1.6 s, −11 f) | "from?" F1564 |
| U6-37 "house" label | grow in place, full on "house." (was fade, +19 late) | F1921 |
| U6-38 house label/tip glow | accent peak on "live on." | F2023–2028 |
| U6-41 average glint | shifted −10, peak on "average." (was +10 late) | F2286 |

Also spot-check untouched neighbours still land as in Cut 16 (e.g.
"patrol." arc F1153, "ship" F1213, "cluster." F2183) — a shifted
neighbour means the pause/key pull leaked.

## 2. Visibility: contrast, phone size, no pop-ons

- **Five still accents (U6-11, 20, 25, 32, 38) + glint (U6-41):**
  measure contrast against the **actual background in the delivered
  frame**, rest vs peak. Pass: ≥3:1 at peak, object never less visible
  than at rest (Unit 3 cream washout / Unit 5 rejected glow), accent
  returns to rest. Unit 6 is dark concept space, so a brightening glow
  should pass — prove it, don't assume (drums U6-11 are mid-blue).
- **Eye check at phone size (640 px wide)** for every accent and label
  grow: contrast numbers are necessary, not sufficient (Unit 3 shimmer
  passed 3.59:1 and was invisible). Save rest/peak crops; if you can't
  see it at phone size, it's a fail/flag even if numbers pass.
- **No one-way pop-ons** (curve scans miss these; Unit 5 leader lines):
  pixel-check first-appearance frames of every new/changed element —
  ID + role + "house" labels **and their leader lines** (line must draw
  or fade over the grow frames, never snap on full-length beside a 3%
  dot), both shifted arcs (U6-21/22), each accent's first frame.
  Report worst one-frame mean change in the element's region, before/after.
- Label legibility/safe areas/clipping on the changed labels; text size
  itself is Hadi's film-wide call — flag, don't fail, unless v1 made a
  label smaller than Cut 16.

## 3. Pauses and voice

- "axes?" gap ≈1.6 s (+17 f) and "come from?" gap ≈1.6 s (−11 f),
  measured from the voice waveform (speech off/on), not the log.
  Net +6 frames; no other pause changed (check the inventory pause
  table: 0.94 / 1.29 / 2.51 / 1.34 / 1.14 / 1.60 s all untouched —
  2.51 s after "a different three." is Hadi's call, must stay).
- Voice sample-identical to Cut 16 outside the two edits; edits are
  silence inserted/removed only, whole takes moved, no word cut.
  Mix = voice + bed exactly (residual ~1e-7), no effects track in B.
- Held/trimmed picture at both pauses is truly still (frame diff ~0,
  no stall/jump at the seams).

## 4. Music Option B (delivered) — proof

Plan: one continuous run of the clean recording from **162.206 s**,
seamless from Unit 5 (which ends at recording sample 7,785,864),
volume only, ducking raised **+1.6 dB** to Units 3–5 levels
(−24.84 dB under voice / −18.84 dB gaps; was −26.46/−20.46),
authored fade-out ending on the last frame. If the build's length or
pause map differs from plan, `clean-music/logs/plan.json` must have
been updated and the bed rebuilt — check, don't assume.

- **One run, sample-exact:** bed − recording[162.206 s + n] × envelope
  max error ≤1 LSB of 24-bit on every sample; per-second correlation
  with the recording at that fixed offset ≥ ~0.97 (no hidden splice —
  Unit 3's Cut 13 jump is the cautionary tale); envelope has no gain
  jumps and never dips below the −24.84 dB floor except the authored
  end fade.
- **Ducking +1.6 dB:** own block-gain fit of bed vs recording; under-
  voice and gap levels match Units 3–5 within ~0.2 dB, and the
  envelope step at the 5→6 join is 0.00 dB (was 1.6 dB).
- **Fade to last frame:** envelope/music present through the final
  frame (Cut 16's last 62 frames were music-free, silence from
  77.94 s); fade is smooth, reaches its end exactly at the last
  sample — no abrupt cut, no early silence, no level step. Report
  music level per 0.5 s over the last 4 s.
- **Chimes absent — HF/residual check at all 7 chime spots + 4 ticks.**
  In the delivered bed (and mix minus voice), residual vs
  recording × envelope at each spot must show no narrowband sine:
  check spectrum/residual level in a ±0.5 s window at the chime
  frequency; pass ≈ null residual (≪ the old −43…−48 dB peaks).
  Cut 16 frames (convert with §0 map; provisional out = +17 before
  F1633, +6 after):

  | Cut 16 | Tone | Was |
  |---|---|---|
  | F670 / F680 / F693 | ~733/800/800 Hz ticks | −58/−57/−54 dB |
  | F746 | 588 Hz chime, drum 1 "price" | −43 dB |
  | F803 | 742 Hz chime, drum 2 "capacity" | −44 dB |
  | F843 | 881 Hz chime, drum 3 "time aboard" | −43 dB |
  | F1723 | 490 Hz chime, copy travelling | −47 dB |
  | F1801 | 734 Hz chime, copy growing | −47 dB |
  | F1924 | 980 Hz chime, "house." | −47 dB |
  | F2026 | ~367 Hz tick, "live on." | −55 dB |
  | F2260 | 490 Hz chime, average glint | −48 dB |

  Also confirm no shutter or other effect anywhere in the bed
  (cross-correlation vs clean shutter ≈ noise; Unit 6 has no photo).
- **Level per 0.5 s** (`kit/qa.py join_music` method): no stretch
  ≥1 s below −55 dB under voice anywhere in the unit; report lowest
  voiced blocks. Voice-over-music balance vs Cut 16 (median / 5th
  percentile / worst, same voice): flag any block >3 dB closer than
  Cut 16 for one listen (Units 3/5 pattern), don't fail on it alone.
- **Loudness/clicks:** integrated ≈ −14.5 LUFS (±0.5; Units 1–5 span
  −14.53…−14.83), true peak ≤ −1 dBTP; MP4 decodes aligned to the mix
  (lag 0), encode added no clicks (largest transient identical in mix).

## 5. Option A comparison file

- It is a comparison only, clearly named/labelled, not the deliverable.
- Picture frame-identical to Option B (hashes) and voice identical;
  **only the music differs**. If picture or voice differs, flag — Hadi
  would be comparing two variables.
- Audio is what the log claims for A (Cut 16 music behaviour: baked
  fade-in dip at 5→6, chimes present at the §4 spots, duck 1.6 dB
  lower, music-free ending) fitted to v1 length/sync without cutting
  words — verify chimes ARE present in A and absent in B (guards
  against an A/B swap, the worst silent error here).
- Same frame count and sync as B; loudness reported for both so the
  comparison is fair (note any level difference in the questions file).

## 6. Both joins

- **5→6 picture** (Unit 5 v1 last frame → Unit 6 v1 first): step
  (mean abs / brightness shift / px >30) no worse than Cut 16's
  (0.28 / — / 1,229; Unit 5 review measured v1-into-Cut-16 at
  0.30 / 1,224). First frame matches Cut 16 Unit 6 first frame;
  origin-dot/hearth size unchanged. Exit neighbourhood: Unit 5's last
  exits vs Unit 6's first (fades both sides, U6-01 star held) — same
  asset type must not change exit style across the join.
- **5→6 music:** sample-contiguous — Unit 6 bed starts at exactly the
  recording sample Unit 5's bed ends (7,785,864), first sample equals
  predicted continuation; `join_music` per 0.5 s across the join,
  lowest ≈ −49.6 dB, fail if >1 s below −55 dB under voice (Cut 16
  failed here: 2.5 s, lowest −76.7 dB). No crossfade (seamless join;
  a crossfade here would be a plan deviation to flag).
- **Film end:** last frame vs Cut 16 last frame (mean diff, brightness
  shift, px >30 — content should match, end hold U6-42 unchanged);
  music fade per §4; speech tail/end hold timing unchanged apart from
  the +6 map. No black frames anywhere; only brightness jumps are
  intended ones (camera swing F1333–1459 is Hadi's call, unchanged).

## 7. Scene, scans, spelling

- **Scene length == movie length:** scene frame range = 1–2,346
  (or the proven v1 count), markers match, stored re-time/pause map
  matches the movie's; search the renderer code for hard-coded frame
  numbers (Units 3/4 lesson) and confirm any are routed through the
  pause map / overlay. Render 3–4 proof frames from the scene
  (one label grow, one accent peak, last frame) and match to the MP4
  (right frame beats ±10; ~2 levels = codec noise).
- **Curve scans proven first:** run blink/overshoot/exit-drift scans
  (`unit3-inventory/scripts/curve_scans.py`) on Unit 2 v1 — must catch
  canoe blink F1101–1105 and brass-reader drift — before trusting
  Unit 6 numbers. Then v1 vs Cut 16: blinks 0 (Cut 16: 0); overshoot
  and exit-drift counts vs Cut 16's explained 120 / 77 — every **new**
  hit must be an intended grow/bounce/accent, none unexplained, none
  of the explained ones silently changed character. Leftover-key audit
  on the 13 items' objects (stale keys caused Unit 2's two bugs).
- **Spelling:** every text object identical to Cut 16 (drum words,
  labels, "boatness", "common origin", "house"); image references
  identical. Any text change is a fail unless Hadi approved it.
- Sign: no workshop in Unit 6 — confirm nothing sign-like was added
  or is missing; environment look (dark concept space) matches Cut 16
  (mean brightness of unchanged stretches within ~0.1 level; no
  YUV→RGB round-trip darkening).

## 8. HADI-QUESTIONS.md — full-context standard

Every question gives: unit, timestamp **in the v1 video Hadi will
watch** (not Cut 16 — Unit 5 review fix), exact words spoken, what's
on screen now, what each option would look/sound like, recommendation
+ why, and cost (frames/render) where it changes length. No unexplained
shorthand or beat IDs (explain or drop "B0xx", "(C)", "Option B"
without saying what it is). Spot-check ≥3 timestamps against the word
list + proven pause map. Expected questions: music A vs B + chimes
return (U6-44, recommendation stated), 2.51 s "a different three."
pause (U6-14), fast camera swing (U6-27), "common origin" label
(U6-35, tied to film-wide label size/style), plus anything the build
rejected or flagged (accent visibility, closer voice/music blocks).
Confirm none of these was applied in v1.

## Verdict format

`review/INDEPENDENT-REVIEW.md`: verdict line first (n FAIL / n flag /
rest pass), then §§1–8 with own numbers and evidence files in
`review/` (timing/curves/audio/joins/scans/texts JSON, rest/peak and
phone-size crops). For each fail: smallest correct fix, frames to
re-render, seam-test note. State plainly what was not checked and why.
Nothing published; fixes are Ravi's/Hadi's call, not the reviewer's.
