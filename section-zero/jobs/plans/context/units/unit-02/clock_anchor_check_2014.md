# Unit 2 clock anchor check — UPDF-CTX-U02-CLOCK-2014 (row 9298, CTXREV-2014-1212, 2026-12-12 20:14 EST)

Independent re-verification of `groundtruth/CLOCK_TABLE.md` (row 9166, 19:47) against
`desc_v1.json` (27 panels, beats B009–B021), `groundtruth/v1/INDEX.csv` (25 frames),
`plans/context/CLOCK.md:14-26`, `TRANSCRIPT_v1.md` (locked 19:19), `fresh_check_v1.md`.
Recomputed by script from the source files, not copied from the table. Builder merges;
this lane did not edit `desc_v1.json` or `consolidation.json` and did not rebuild the PDF.

## 1. Re-verification: CLOCK_TABLE.md is numerically exact (0 mismatches)

All 13 beat rows and all 27 panel rows re-derived:

- **Film − cut window = +2.145 s at BOTH ends, all 13 beats B009–B021**, durations
  identical cut vs film every beat (e.g. B009 7.534 = 7.534, B015 8.467 = 8.467,
  B019 7.767 = 7.767, B021 7.934 = 7.934). No drift, no per-beat exception.
- **desc clip windows = table screen clip** to <0.001 s, all 13 beats.
- **CLOCK.md cut speech + final_clock window = table** exactly, all 13 beats
  (CLOCK.md:14 B009 … :24 B019 104.91–111.78 speech / 104.700–112.467 window … :26 B021).
- **Panel rows**: beat, img, t0, t1, frame_t all match desc_v1.json, and frame_t matches
  INDEX.csv `time_s` for that img, **27/27, 0 mismatches**; table `frame−t1` column
  recomputes within 0.01 s (rounding) for 27/27.
- **Clip − cut-speech-start** recomputes as tabled: +1.592 (B009) … +2.397 (B015),
  B019 +1.902, B021 +1.935 — not a constant, correctly not treated as drift.
  Clips starting before their film beat window: B009 −0.366, B010 −0.055,
  B012 −0.100, B019 −0.033 s — all recompute exact.

Spot table (≥6 panels across B009/B015/B019/B021, recomputed):

| panel | beat | screen t0–t1 | frame (INDEX) | frame−t1 | verdict |
|---|---|---|---|---|---|
| P2 | B009 | 39.97–41.73 | p02.jpg @42.5 | +0.77 | frame after window (named in table) |
| P3 | B009 | 41.73–45.60 | p03.jpg @45.3 | −0.30 | in window |
| P12 | B015 | 75.04–78.40 | p12.jpg @77.5 | −0.90 | in window |
| P13 | B015 | 78.40–80.99 | p13.jpg @80.7 | −0.29 | in window |
| P14 | B015 | 81.00–83.40 | p14.jpg @82.6 | −0.80 | in window; window itself is past clip end 80.986 (restored line, row 8954 — tabled) |
| P22 | B019 | 106.81–109.09 | p21.jpg @110.0 | +0.91 | frame after window (named in table) |
| P23 | B019 | 109.09–111.70 | p22.jpg @114.0 | +2.30 | frame after window; see §3 — this panel is the defect |
| P24 | B019 | 111.70–114.31 | p22.jpg @114.0 | −0.31 | in window |
| P27 | B021 | 123.78–124.86 | p25.jpg @125.0 | +0.14 | frame after window (small; tabled) |

Frames after panel t1, complete list recomputed: P1 +0.03, P2 +0.77, P8 +0.05,
P20 +1.46, P22 +0.91, P23 +2.30, P27 +0.14 — identical to the table's anomaly list.
No mismatch found anywhere; the only naming trap (not an error): INDEX.csv `panel`
numbers frames (p21.jpg = INDEX panel 21 = desc P22), desc numbers panels — the
table maps by img correctly.

## 2. Consolidation clock item: exact replacement for builder

Current (stale): `done 0.3`, evidence "all times screen clock; no CLOCK_TABLE for
B009–B021 yet" — `consolidation_check.py unit-02` exits 1 on this stale negation
(CLOCK_TABLE.md exists since 19:47) plus the B019 transcript defect in §3.

Replace with exactly:

- **done: 0.9**
- **evidence:** `groundtruth/CLOCK_TABLE.md (row 9166): 13 beats B009-B021 + 27 panels on screen/cut/film clocks, film=cut+2.145 exact both ends all 13 beats; independently re-verified row 9298 (clock_anchor_check_2014.md, 0 mismatches); remaining 0.1: ASR word times replacing word-proportional panel splits + in-window frames for P2/P20/P22 (P23 resolved by B019 merge)`

Justification, recomputable: the one-clock mapping itself is complete and exact
(13/13 beats, 27/27 panels, §1) — that is the item's deliverable. The withheld 0.1
is exactly the two named residuals: (a) in-clip panel splits are still
word-proportional APPROX, no ASR word times yet (consolidation description item
says the same); (b) 3 panels (P2 +0.77, P20 +1.46, P22 +0.91) still show a frame
taken after their spoken window. 1.0 requires both closed. Also delete
"One clock table B009–B021 (JSON key vs screen)" from `left[]`.

## 3. B019 defect and exact panel restoration (builder applies mechanically)

Defect, measured: `transcript_check.py unit-02` → 28 sentences, 27 panels,
1 defect: B019 sentence "and if we assign the numbers by size their order can
express one aspect of meaning" (TRANSCRIPT_v1.md:15) has no panel. Cause: desc
splits the sentence mid-way across P23 ("And if we assign the numbers by size, --",
109.09–111.70) and P24 ("-- their order can express one aspect of meaning.",
111.70–114.31), so no single panel text contains the locked sentence. The words
are all present (fresh_check_v1.md joined-balloon check passed); the panel
structure is what fails the sentence-for-sentence gate.

Restoration — merge P23+P24 into ONE panel (the only form that passes the gate
without duplicating text; two balloons keep the max-2-balloon standard):

- `panel: 23`, `beat: "B019"`, renumber old P25/P26/P27 → 24/25/26 (26 panels total)
- `text: "And if we assign the numbers by size, their order can express one aspect of meaning."`
- `balloons: ["And if we assign the **numbers** by **size,**", "their order can express one aspect of **meaning.**"]`
- `balloon_text: ["And if we assign the numbers by size,", "their order can express one aspect of meaning."]` (drop both "--" continuation marks)
- `words: 16` (already the value on both P23 and P24)
- `t0: 109.09, t1: 114.31` — word-proportional inside clip 106.812–114.312
  (7.500 s, 23 words: sentence 1 ends 106.812 + 7.5×7/23 = 109.094; sentence 2
  runs to clip end 114.312; B019 film beat window 106.845–114.612,
  plans/context/B019.md:38). APPROX until ASR, same status as every other split.
- `img: "p22.jpg", frame_t: 114.0, frame: 3420` (INDEX.csv p22.jpg row: B019,
  114.0, "And if we assign the numbers by size, their order…") — frame now sits
  INSIDE the merged window (114.0 ≤ 114.31), so the worst frame-after-window
  anomaly (+2.30) disappears with the merge; no new frame needed.
- `keepout`/`band`: keep P23's (identical on P23/P24). `note: ""`.
- `moves`: "An order register with three teal keys is set into the wooden guide;
  a brass keeper latches on the galleon's key; the three keys hold through
  'one aspect of meaning' (frame 114.0 s)." (P23+P24 moves joined; fresh_check
  wording fix applied — guide stays, register inset into it.)

After the merge `transcript_check.py unit-02` should read 28 sentences,
26 panels, 0 defects, and with §2 applied `consolidation_check.py unit-02`
exits 0. Builder: re-run both before quoting the score.

## 4. Beat-file anchoring

B019.md anchored under new heading `## UNIT2-ANCHOR (UPDF-CTX-U02-CLOCK-2014)`
(sourced row naming the split sentence + merge spec + PROPOSED curiosity row).
