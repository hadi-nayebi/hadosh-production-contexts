# SKEL-FIX-MUSIC-240 (row 5363) — 2026-12-13 14:12 EST

## Result
Score jump at 240.0523 s removed on staging (enqueued, not yet landed):
**+9.30 dB → +1.42 dB** raw RMS over 1 s either side (target ≤3 dB). Spool
`1797189104015-SKEL-FIX-MUSIC-240`, 1 file, based 1/1, spool hash
`e81552653df79dba2bdf553c8b9927b9c50c3e5e` ≠ base
`b40bf0b0beb8559278bba1ff293f75648f475e8f` (staging head 0f23fa4a, state.json rem).

## What was wrong
Row 6043 (SKEL-FIX-MUSIC-JOIN-LEVELS, reviewed effective) already fixed this seam
2026-12-12 with a −9 dB gainKeys ride at 240.0473/240.0523/247.1118. Since then
beat-clock shifts moved that triplet +7.811 s to 247.86345/247.86845/254.92795,
while the grid seam (`music.edits[1]`, bar 68→25) stayed at 240.0523 — so the
jump was back at full size and the score additionally dipped −9 dB at 247.87 s
where no seam is. The b036-040 fragment named in the job holds no music/score
keys at all; the score lives in the root
`system/scenes/section-zero-b001-035.final.json` (6043 precedent), so that is
the file enqueued. One continuous track, no new edit, no audio asset touched.

## Fix (JSON only, 4 lines)
gainKeys triplet restored to `edits[1].at−0.005 / at / at+2 bars` =
240.0473 / 240.0523 / 247.1118, value 0.3548 unchanged; `gainKeysWhy` appended.
Nothing else changed (JSON diff = those 4 lines).

## Measured (score bus, shipped music_segments+envelope, no voice; work/5363/measure_*.out)
| metric (± window) | before | after |
|---|---|---|
| raw RMS 1 s | +9.30 dB | **+1.42 dB** |
| K-weighted 1 s | +9.36 LU | **+1.50 LU** |
| K-weighted 400 ms | +10.52 LU | **+2.07 LU** |
| duck on, 1 s / 400 ms | — | +1.50 / +2.07 (same deltas) |

`tools/music_fill.py --check` on the edited tree: "edits current", rc 0.
Before tree = work/5363/pristine (root blob == state.json rem b40bf0b0);
after = work/5363/wt. No review clip made (Hadi 14:04 audio-layer rule).

## Owed
Independent review; ear check 236–248 s on the live link after the staging
batch lands and is promoted. Note for whoever retimes beats: gainKeys ride
grid seams/cues, not beats — a beat-clock shift must not move a seam triplet
unless music_fill moved its edit (same drift class may affect other triplets;
only the 240 triplet was in this row's scope).
