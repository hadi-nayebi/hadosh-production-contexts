# Music restart plan for Units 7–14 (tail plan, Dec 23, 2026)

Research only. No audio files were changed and nothing is published.
This extends `PLAN.md` (Units 3–6, plan P2) to the unbuilt tail.
Whole-film music is still to be replaced after Unit 14 (Hadi's standing
plan), so this is a continuity plan, not a final score decision.

**† = provisional.** Every length, frame count, recording span, in-point,
similarity score and slack figure below depends on narration takes that do
not exist yet (Units 7–14, 118 spoken beats). Recompute at build time from
the real frame counts; do not copy these numbers into a build.

## Inputs and fixed facts (not provisional)

- Recording: `src/workshop-score.f32.wav`, 262.032 s, 48 kHz stereo.
  Quiet intro for roughly the first 28.5 s (0.5 s blocks below −30 dB,
  which ducking would push below −55 dB under voice); its own ending fade
  runs from about 256 s. Usable span per run: **28.5 → 256 s ≈ 227.5 s**.
- Units 1–2 are locked. Units 3–6 follow PLAN P2: restarts at 2→3 and
  4→5, seamless 3→4 and 5→6. Unit 6 (Option B, Hadi to confirm) starts at
  recording 162.206 s and, at 2,346 frames, ends at **240.41 s**† — only
  about 21.6 s† of recording remain, so **6→7 must be a restart**.
- Estimated tail length: Unit 7 ≈75 s† (72–78 s range), then 8 ≈75†,
  9 ≈70†, 10 ≈110†, 11 ≈95†, 12 ≈110†, 13 ≈108†, 14 ≈65† s
  (locked-file estimates from `unit7-prep/PLAN.md` and
  `unit7-prep/UNITS-8-14-AUDIT.md`, before researched pauses).
  Total ≈708 s†.
- **Four restarts is the minimum under these estimates:** three runs could
  cover at most 3 × 227.5 = 682.5 s < 708 s†. If the real tail comes in
  under ~680 s, re-examine three runs; do not add a fifth restart unless a
  grouping fails its checks.

## Rules carried over (Hadi's, unchanged)

- Within each unit the music is **one continuous unedited run** of the
  recording; only volume changes. No splices, loops, stretches, or syncing
  picture/voice to the music inside a unit.
- Every restart sits **at a unit join**: a 1.0 s equal-power crossfade
  inside the incoming unit's first second, so the outgoing unit's file is
  never touched. The outgoing run plays 1 s past its unit end, under the
  incoming unit's volume curve (the `build_units.py` `bed()` formula).
- Every other join is **seamless**: the next unit starts at exactly the
  sample where the previous was cut (`p_next = p + frames × 1600`).
- No sound effects inside the music, ever. Any effect (shutter, chimes if
  Hadi wants them back) is its own track placed on its picture moment;
  never patch with a volume dip.
- In-points never start in the quiet intro (< 28.5 s) and runs end before
  the recording's fade (plan target: **end ≤ 250 s**, 6 s of margin;
  hard limit 256 s).
- Ducking floor **−24.84 dB** under voice, gap level **−18.84 dB**
  (Units 3–6 levels), never below the floor except Unit 14's final fade.

## Method for choosing in-points (same as Units 3–5, measured)

1. **Feature similarity** (`sim.py`): chroma (harmony) plus onset/beat
   pattern over ±3 s, comparing the outgoing music at the join (recording
   position `q`) with each candidate in-point `p`; score =
   0.5·chroma + 0.5·onset correlation. Candidates scanned every 0.01 s
   over the allowed range `p ∈ [28.5, 250 − run length]`.
   The method is validated: it finds ChatGPT's own Cut 13 loop jump
   (239.2 → 83.9 s) at 0.899, and it produced the accepted Units 3–5
   restarts (feature 0.657 / 0.912).
2. **Sample-exact refinement** (`align_fine.py` method): maximise the
   normalised waveform correlation of the 1 s crossfade (outgoing
   `q…q+1 s` vs incoming `p…p+1 s`) over ±50 ms around the feature peak.
   Units 3–5 accepted correlations were 0.468 and 0.669; a variant was
   rejected in P2 for a correlation of 0.218 despite a similar feature
   score — judge both numbers, not the feature score alone.
3. **Lookahead:** a restart's in-point sets the outgoing position `q` for
   the next restart. Score the whole chain of groupings, not one join at
   a time (a greedy pick that ends a run inside the recording fade
   poisons the next join's similarity window).
4. **Slack check:** prefer groupings whose runs keep margin to both the
   250 s target and the 256 s fade, because lengths will move.

The numbers below were measured today by running this method read-only on
the recording with the estimated lengths†. They are a feasibility proof
and a starting point, not build values.

## Recommended grouping A (audit grouping) — provisional†

Restarts at **6→7, 9→10, 11→12, 13→14**; seamless at 7→8, 8→9, 10→11,
12→13.

| Run | Units | Run length† | In-point† (recording s) | Feature† | Waveform corr.† | Run ends† | Slack to fade† |
|---|---|---|---|---|---|---|---|
| 1 | 7+8+9 | 220 s | 28.66 | 0.869 | 0.538 | 248.66 | 7.3 s |
| 2 | 10+11 | 205 s | 36.91 | 0.873 | 0.517 | 241.91 | 14.1 s |
| 3 | 12+13 | 218 s | 30.14 | 0.858 | 0.528 | 248.14 | 7.9 s |
| 4 | 14 | 65 s | 64.63 | 0.879 | 0.628 | 129.63 | — (authored fade) |

Per-unit recording spans† (seamless joins continue sample-exactly):

| Unit | Est. length† | Frames† | Recording span† | Join into it |
|---|---|---|---|---|
| 7 | 75 s | 2,250 | 28.66 → 103.66 | **restart** (crossfade from Unit 6's run at 240.41) |
| 8 | 75 s | 2,250 | 103.66 → 178.66 | seamless |
| 9 | 70 s | 2,100 | 178.66 → 248.66 | seamless |
| 10 | 110 s | 3,300 | 36.91 → 146.91 | **restart** (from 248.66) |
| 11 | 95 s | 2,850 | 146.91 → 241.91 | seamless |
| 12 | 110 s | 3,300 | 30.14 → 140.14 | **restart** (from 241.91) |
| 13 | 108 s | 3,240 | 140.14 → 248.14 | seamless |
| 14 | 65 s | 1,950 | 64.63 → 129.63 | **restart** (from 248.14), authored fade-out |

Why A: every restart measures strong on both numbers (feature 0.86–0.88,
correlation 0.52–0.63 — comparable to the accepted 4→5 restart), and
Unit 14 gets its own run, so the film's final fade is authored on clean
music far from the recording's own fade.

Risk in A: runs 1 and 3 are long. Their in-points sit near the intro edge
because the runs need the room; if Units 7–9 (or 12–13) grow by more than
~7 s† in total, the run reaches the recording fade. Mitigation, in order:
(1) re-pick the in-point with the real lengths (the similarity peaks
repeat roughly every 14.1 s, so a few seconds of growth usually just
shifts the best peak); (2) if the run still cannot fit before 256 s, add
one extra restart at 8→9 (or 12→13) — a join crossfade, never a mid-unit
splice; (3) only then consider grouping B.

## Alternative grouping B (balanced) — provisional†, fallback

Restarts at **6→7, 8→9, 10→11, 12→13**; runs 7+8 (150 s†), 9+10 (180†),
11+12 (205†), 13+14 (173†). Measured greedily with the same method and
end ≤ 250 s: feature 0.901 / 0.688 / 0.864 / 0.902, waveform correlation
0.482 / 0.271 / 0.163 / 0.359. Runs have far more slack, but the 8→9 and
10→11 joins measure noticeably weaker than any join in A, and Unit 14
shares a run with Unit 13 (the final fade is still authored, so that part
is fine). Use B only if real lengths break A's long runs; re-measure with
real lengths before choosing — the ranking could change.

## Volume curves (envelopes) for Units 7–14

Units 3–6 inherited fitted Cut 16 ducking curves. Units 7–14 have no
precedent curve, so author each unit's envelope explicitly:

- **Levels:** −24.84 dB under voice, rising to −18.84 dB in voice gaps —
  identical to Units 3–6, so no loudness step at any join. (In Units 3–6
  the curve sits at the floor ~85–90% of the time and rises only in gaps.)
- **Shape:** derive from the unit's voice stem activity; smooth ramps, no
  steps. At build time, measure the median attack/release profile of the
  Units 3–5 envelopes and copy it, rather than inventing ramp times.
- **Floor:** never below −24.84 dB anywhere except Unit 14's final fade.
  No baked fade-in/fade-out at unit boundaries — boundary dips are what
  caused the Cut 16 5→6 hole.
- **Pause edits:** apply the unit's pause map to the envelope exactly as
  to the voice, so ducking stays under the moved takes (Units 3–6
  precedent). If a length or pause map changes, rebuild the bed and
  re-prove; downstream seamless in-points shift by the same samples.
- **Seamless joins:** envelope value must be continuous across the join
  (target 0.00 dB step, as at 5→6). If a voice gap straddles the join,
  carry the curve across; do not reset to the floor.
- **Restart joins:** the incoming unit's envelope applies to both sides
  of the 1 s crossfade (existing `bed()` formula), so the crossfade
  itself introduces no level change beyond the equal-power gains.
- **Loudness:** finished unit mixes at −14.5 LUFS ±0.5, true peak
  ≤ −1 dBTP (`kit/qa.py`, `kit/audio.py`), matching Units 1–6.

## Unit 14 fade-out (film end)

- Authored in the envelope, not taken from the recording (provisional
  span ends at 129.63 s†, far from the recording fade).
- Raised-cosine amplitude fade reaching **exact silence on the last
  sample** of the last frame — music covers the film to the end, with no
  music-free tail (the Cut 16 ending-silence fault must not return).
- Start point decided once the final takes and end hold are real,
  following the Unit 6 precedent: if the hold after the last word is
  short, start at the final sentence's onset, stay near full under most
  of it, and be roughly 8 dB down as the last word ends; if the end hold
  is long (≥ ~3 s), the fade may start after the last word. Hadi
  ear-checks the last 10 s before lock.
- The fade is part of the envelope, so the sample-exact proof
  (bed = recording × envelope) covers it; volume-only rule holds.

## Proof steps per join (all joins, 6→7 through 13→14)

Run at each unit's build, and again on the assembled film:

1. **One-run proof:** bed = recording[`p` + n] × envelope[n]
   (× crossfade gains in a restart's first second), max error ≤ 1 LSB of
   24-bit on every sample. This also proves no effect is baked in.
2. **Seamless joins:** assert `p_next = p + frames × 1600` exactly;
   envelope step across the join = 0.00 dB (report the measured value).
3. **Restart joins:** record outgoing `q` sample, chosen in-point sample,
   feature score and waveform correlation in `logs/plan.json`; assert the
   outgoing unit's file is unchanged (hash) and the crossfade uses
   `xf_from_sample = q`.
4. **Level across the join:** `kit/qa.py join_music` — bed RMS per 0.5 s
   block from 4 s before to 4 s after the join; fail if below −55 dB for
   more than 1 s contiguous while voice is active. Also scan the whole
   unit for any ≥1 s stretch below −55 dB under voice.
5. **Clicks and loudness:** no clicks at the join (`kit/audio.py clicks`);
   unit mix −14.5 LUFS ±0.5, true peak ≤ −1 dBTP; loudness continuity
   across the join within the Units 1–5 spread (~0.3 LU).
6. **Effects separation:** any effect near a join sits on its own track;
   if a shutter/chime moment exists in the unit, HF-burst check that the
   bed itself carries none of it (FOUND.md method).
7. **Ear check:** listen to the last 4 s + first 4 s of every join.
   Numbers are necessary, not sufficient (Unit 3 shimmer lesson): a
   restart that passes similarity but audibly stumbles gets re-picked
   from the distinct-candidate list.

## Build-time procedure (per run, when its units' takes exist)

1. Lock the real frame counts for every unit in the run (or confirm the
   run total is inside its slack†). Do not lock an in-point while the run
   total can still grow past the fade.
2. Re-run the similarity scan with the real outgoing `q` and run length,
   allowed range [28.5, 250 − run length]; take the top distinct peaks,
   refine each ±50 ms by waveform correlation, and choose on both
   numbers plus slack — recording the rejected candidates and why.
3. Add the units to `clean-music/logs/plan.json` (`frames`, `pauses`,
   `p_sample`, `xf_from_sample` for restarts) and extend
   `build_units.py` to author envelopes from voice activity (it currently
   fits Cut 16 curves, which Units 7–14 do not have).
4. Build beds, run the proof steps above, and note the decision in the
   unit's changes log (join, in-point, scores, reason).
5. If any unit length changes afterwards: seamless successors shift
   automatically; re-pick every downstream restart (its `q` moved) and
   re-prove those joins. Never splice inside a unit to absorb a change.

## Open items for Hadi (already asked elsewhere, listed for completeness)

- Accept music restarts at roughly every second join in the tail (theme
  returns rather than continues), vs a different/longer recording for
  Units 7+ — `unit7-prep/PLAN.md` Q5, `UNITS-8-14-AUDIT.md` Q4.
  Recommendation: accept restarts; whole-film music is replaced after
  Unit 14 anyway.
- Unit 6 Option B (clean bed, chimes absent) must be confirmed for the
  6→7 outgoing position above to hold; if Unit 6's ending changes,
  re-measure the 6→7 restart.
- Whether the Unit 6 chimes return anywhere as a separate effects track
  is Hadi's call; this plan assumes no effects in the tail beds.
