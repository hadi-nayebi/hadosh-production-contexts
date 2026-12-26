# Review: grid-timing proof clips (independent)

Clips: `proofs/U5-B-timing.mp4` (Unit 5 f1600–1840), `proofs/U5-C-timing.mp4`
(f2820–3060), `proofs/U6-D2-timing.mp4` (Unit 6 f470–700). Each is NOW half
then PROPOSED half, with burnt-in "NOW (delivered)" / "PROPOSED timing"
labels top-left. Proposal: `TIMING-TABLE.md` / `proposal.py`
(B appear 1634, word 1674, leave 1804; C 2875/2913/3001; D2 515/555/653).

Method: ffprobe; full decode (ffmpeg `-threads 1`) to raw frames; per-frame
PROPOSED-vs-NOW diff at the same source frame (mean abs diff, % pixels with
any channel >12/255), with the burnt-in label region (top-left 430×80)
masked for the quoted spot numbers; frame-to-frame diffs for both halves;
border excess = PROPOSED minus NOW luminance in the outer 2 px; audio
decoded to 48 kHz PCM, halves compared sample-wise, seam jump measured.
Proof frames, sheets, diffs and 400 px phone frames: `review/`
(`metrics.json` holds the full numbers).

## Verdicts

| Clip | Verdict | One line |
|---|---|---|
| U5-B | **PASS** (1 flag) | Grid full at "local", held, gone by leave; left-edge shaft excess is not grid (below). |
| U5-C | **FLAG** | Timing/edges/audio pass; at 400 px the side-on grid reads but the pulse ring does not. |
| U6-D2 | **FLAG** (picture pass, proof audio fail) | Grid/axes timing passes; the proof clip's audio seam clicks. |

## 1. Format and audio

All three: 1280×720, 30 fps, H.264 + AAC 48 kHz stereo. Frame counts
482 / 482 / 462 = exactly 2× (241 / 241 / 231), so two equal halves.
Audio halves carry the same narration: correlation 0.99998 / 0.99997 /
0.99990, RMS matched to ≤0.0001 (e.g. B 0.17497 vs 0.17496); residual is
re-encode noise (mean abs diff ≤0.0008).

Seam: B jump 0.029 and C jump 0.002 (both well under each clip's 99.9th
percentile sample jump, 0.11/0.13) — no click. **U6-D2 seam jump 0.534, the
largest sample jump in the whole clip** (99.9th pct 0.102): last NOW samples
≈0.03, first PROPOSED sample 0.402, 10 ms RMS 0.0078 → 0.236. That is an
audible hard cut/click in the proof as assembled. It is a proof-assembly
fault, not the proposal: in the delivered Unit 6 the audio at f470 is loud
and continuous (RMS 0.41 before, 0.33 after). Fix the proof with a short
fade at the seam/head if it is shown to Hadi. Minor, all clips: decoded
audio peaks at 1.10–1.11 (>0 dBFS, AAC overshoot/clipping risk).

## 2. NOW half vs delivered film

Alignment: delivered mp4 index = source frame − 1 (clear minimum at that
offset on moving frames, e.g. U5 f1700, f2950; U6 f580, f690). Label-masked
spot checks (3 per clip):

| Clip | Frames | Mean abs diff | p99 | % px >12 |
|---|---|---|---|---|
| U5-B | 1610 / 1700 / 1830 | 0.18 / 0.45 / 0.33 | 3 / 7 / 5 | 0.002 / 0.51 / 0.14 |
| U5-C | 2830 / 2950 / 3050 | 0.27 / 0.43 / 0.21 | 4 / 8 / 4 | 0.04 / 0.67 / 0.01 |
| U6-D2 | 480 / 580 / 690 | 0.33 / 0.41 / 0.32 | 4 / 5 / 4 | 0.01 / 0.08 / 0.07 |

Consistent with re-encode only. **Pass** — NOW really is the delivered film.

## 3. PROPOSED grid timing

PROPOSED-vs-NOW diff (label-masked). Note this understates grid strength
where NOW also has a grid (at the naming word), and equals grid-plus-noise
where NOW has none (the hold checks). Re-encode baseline is ~0.2–0.45 MAD,
≤0.7% px >12.

| Clip | At naming word | Pulse peak (word+4) | Hold check | At leave |
|---|---|---|---|---|
| U5-B | f1674: MAD 1.15, 2.84% | f1678: 1.25, 2.77% | f1760: 0.95, 1.34% | f1804: 0.42, 0.18% |
| U5-C | f2913: MAD 0.85, 1.88% | f2917: 0.94, 1.93% | f2960: 1.10, 2.13% | f3001: 0.27, 0.06% |
| U6-D2 | f555: MAD 0.97, 0.84% | f559: 1.07, 0.99% | f610: 1.32, 1.82% | f653: 0.57, 0.22% |

Visually (sheets in `review/`): B grid is a full square grid around the
origin already at f1674, still full at f1760 (NOW: nothing), gone at f1803.
C grid is present at f2913 as a side-on hatched plane, clearly held at f2960
(ellipse + grid; NOW only a faint ellipse), gone at f3000. D2 grid + dashed
axes present at f555, still full at f610 (NOW: nothing), gone at f652.
Pulse ring: visible as a small ellipse at the origin at peak in B (f1678)
and D2 (f559; NOW's ring is already larger, confirming the old pulse was
early); in C the ring is edge-on at f2917 and only reads once the camera
turns (f2960 ellipse). **Timing passes on all three** — full at the word,
held past sentence end, gone by leave, diff back to baseline at leave.

## 4. Frame edges

Worst PROPOSED-minus-NOW border excess (outer 2 px, whole grid window):
U5-C 2.67/255 (top), U6-D2 3.0/255 (top, f535), U5-B top 1.33, bottom 2.0,
right 2.0 — all ≤ ~3/255. **Pass**, with one B exception that is not grid:
left edge max 26/255 at f1733, but only 8 px in the 2-px strip exceed 3,
all at row ≈373 where the horizontal shaft crosses the edge (strip mean
0.037), and the same spot still reads 8.33/255 at f1803/1840 after the grid
has left. So it is a half-to-half shaft-glow mismatch at the edge, not grid
light reaching the border. Flag for whoever splices the real unit; it does
not block the timing proposal.

## 5. New pops

Frame-to-frame diff (grayscale MAD), PROPOSED top transitions are the same
expected motion as NOW, slightly larger because the grid/ring is present:
B 1672→1673: 7.71 (NOW same transition 7.17; camera/bend motion);
C 2920→2921: 2.76 (NOW 2.37; camera turn); D2 581→582: 0.77 (NOW 0.46).
Largest PROPOSED-minus-NOW frame-to-frame deltas form contiguous runs
around the pulse/ring (B f1675–1681, Δ≤0.84; C f2915–2921, Δ≤0.41;
D2 f590–599, Δ≤0.70 while the ring expands and NOW is static) — no isolated
single-frame spike anywhere. **Pass.**

## 6. Phone legibility (400 px wide, pulse peak)

Frames: `review/*-PROP-phone400-*.png`. B (f1678): grid clearly readable.
D2 (f559): grid faint but readable, ring a small ellipse at the origin —
reads, just. C (f2917): the smaller grid (k 0.65 vs delivered 0.85) still
reads as a hatched plane at the origin, so the size cut is survivable; but
because it is side-on at "local", the pulse ring does not read at 400 px
(and barely at full size). If the pulse must land on the word in C, that is
a legibility flag on the event, not on the timing rule — the held grid
reads fine by f2960 as the camera turns.

## 7. Anything else wrong

- No labels covered by grid, no arrowhead changes, no grid over a photo in
  any clip (diffs show grid/ring/axes only, plus label and re-encode noise).
- U6 axes do not pop: they hold with the grid to f610 and are gone by f652,
  fading with it as proposed. SIZE/AGE/SPEED cards and houseboat/cutter
  labels stay clear. One proof-only blemish: the burnt-in "PROPOSED timing"
  label overlaps the top-left of the SIZE card (same in NOW half).
- U5-C hold is 1.8 s, under the proposed 2 s floor — already declared in
  `TIMING-TABLE.md` (camera geometry), not a new finding; the proof matches
  the declared frames.
- B's held grid sits under the light sweep (f1733 sheet) without competing;
  shafts remain the brightest element.

## Bottom line

The proposed timing does what it claims in all three proofs: grid full when
the naming word starts, pulse on the word, held through the sentence, gone
by the leave frame, edges clean, no new pops. Before showing Hadi: fix the
U6-D2 proof audio seam click. Decide separately: U5-C pulse legibility at
phone size, and the B left-edge shaft mismatch when the real unit is spliced.
