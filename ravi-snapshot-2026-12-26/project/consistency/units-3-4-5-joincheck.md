# Units 3–5 joined-stretch pre-check (independent review)

Date: 2026-12-23 ~07:28–07:40 EST. Read-only; nothing changed or published.
Files checked (own measurements, ffmpeg `-threads 1`, frame-exact seeks verified
against packet timestamps):

- `unit3-ravi-v2/deliver/Unit-03-Ravi-v2.mp4` — 4,084 frames, 136.13 s
- `unit4-ravi-v1/deliver/Unit-04-Ravi-v1.mp4` — 1,928 frames, 64.27 s
- `unit5-ravi-v1/deliver/Unit-05-Ravi-v1.mp4` — 3,085 frames, 102.83 s
- Cut 16 full film for the Unit 2 tail and join baselines
  (boundaries: U2 ends frame 4104, U3 8249, U4 10157, cumulative)

**Verdict: PASS on all five checks, 2 flags (both already Hadi's calls, not faults).**

## 1. Joins — picture, music, shutter: PASS

Picture step across each join (last frame of outgoing → first frame of incoming;
mean absolute per-pixel difference / mean brightness shift / pixels changing >30):

| Join | New units | Cut 16 same join |
|---|---|---|
| 2→3 | 1.102 / +0.037 / 43 px | 0.955 / −0.009 / 37 px |
| 3→4 | 1.429 / −0.001 / 160 px | 1.220 / +0.084 / 53 px |
| 4→5 | 1.345 / −1.226 / 169 px | 1.343 / −1.228 / 176 px |

- No brightness step at any join: mean shift is ≤0.04 levels at 2→3 and 3→4.
  The −1.23 shift at 4→5 is Cut 16's own content change (dark CRT dive into
  Unit 5's opening), reproduced almost exactly (169 vs 176 px >30) — the
  Unit 4 tail fix holds in the joined stretch.
- 3→4 has more >30 px than Cut 16 (160 vs 53) but zero mean shift; that is
  re-encode edge noise on the same picture (Unit 4 first frame vs Cut 16's:
  mean abs 1.729, shift −0.036), not a visible step. Context steps inside the
  units are 0.0–0.66 mean abs, so join steps sit in the normal range for a
  held workshop frame.
- Boundary identity: Unit 5 first frame and Unit 4 last frame match Cut 16 to
  0.016 / 0.019 mean abs; Unit 3 first frame to 0.775 (shift +0.046).

Music level per 0.5 s across each join (total RMS dBFS, 3 s either side;
voice is present in most windows, so this measures continuity, and the
music-bed-only figures are in each unit's QA):

- 2→3: identical to Cut 16 window-for-window (the 1 s crossfade is baked into
  Unit 3's head). Quietest window −42.2 dBFS, a voice pause, same in Cut 16.
- 3→4: seamless bed (Unit 4 continues Unit 3's recording run). Windows
  either side of the join −15.3 → −16.0 dBFS; no dip. (The first window of
  the stretch differs from Cut 16 because Unit 3's pause edits moved the
  voice; the join itself matches.)
- 4→5: restart with 1 s crossfade inside Unit 5's first second. The two
  windows straddling the join are −48.0 → −48.1 dBFS — quiet (voice pause,
  Unit 5 starts quietly) but level, and better than Cut 16's −49.8 → −53.5.
  No window anywhere near the −55 dB music-bed fail line; Unit 5 QA's
  bed-only minimum is −55.6 dB for one 0.5 s block, then normal.

Shutter (cross-correlation of the whole soundtrack against the clean shutter
sample; template onset is ~2 frames after its file start):

- Unit 3: single strongest match at frame 2966 (+2 = audible onset ≈2968),
  just before the flash peak on "keep" (frame 2970). No second peak.
- Unit 4: single strongest match at frame 697 (onset ≈699), against the
  claimed onset 700.7 and flash peak on "keep" (frame 701) — within ~2
  frames given AAC smearing under voice. No second peak.
- Unit 5: no match above the noise floor (max 0.049 vs 0.060/0.066 for the
  real shutters, at an unrelated spot) — correctly no shutter, its photos
  are remembered, not taken.
- No shutter anywhere near a join; the old baked-in positions are gone.

## 2. Exit-style neighbourhood across joins: PASS

- 2→3: Unit 2's props leave inside Unit 3's first seconds (frames 72–96,
  2.4 s in) by the same 14-frame kit shrink as Unit 2 FINAL's exits.
- 3→4: no exits in Unit 3's last 5 s (held end still); Unit 4's ten tray
  names shrink away frames 3–16 (0.1–0.53 s in) — same tags, same shrink as
  Unit 3's tag exits.
- 4→5: Unit 4's last exits (grid ending on "three.", register, houseboat
  witness) are shrinks; Unit 5 has no exit in its first 5 s (first is the
  memory-photo fade at 9.07 s, a photo dissolving — a different asset type,
  and Unit 5's photo exits match each other). No asset type changes exit
  style across any join.

## 3. Label style/size as it stands: FLAG (Hadi's open call, unchanged)

- Within Units 3–5 the labels are consistent: boat-name tags are capital
  Oswald at ~16 px cap height in all three (including Unit 5's SPEEDBOAT /
  HOUSEBOAT), axis titles Oswald, number readouts DM Mono.
- The inconsistency is against Unit 2, where the same boat names are
  lowercase Lora on cream plaques, and 16 px is below the kit's 24 px phone
  minimum. Both are already in front of Hadi with the fair three-style test
  frame and the Unit 4 taste items (recommendation: lowercase Lora at a
  readable size). Nothing new found; not fixed here, per instructions.

## 4. Loudness continuity: PASS

Integrated loudness (ffmpeg loudnorm, own measurement):

| Stretch | LUFS | True peak |
|---|---|---|
| Units 1–2 FINAL v2 | −14.61 | −1.91 dBTP |
| Unit 3 v2 | −14.53 | −1.81 dBTP |
| Unit 4 v1 | −14.83 | −1.84 dBTP |
| Unit 5 v1 | −14.76 | −1.85 dBTP |

Spread across Units 1–5 is 0.30 LU — no unit will sound louder or quieter
than its neighbours. (Flag only in the sense already reported: the music
volume curves in Units 3–5 no longer dip below the under-voice level, with
two closer voice/music spots in Unit 3 and two in Unit 5 for one listen
each; that is a within-unit balance call for Hadi, not a join fault.)

## 5. Runtime Units 1–5 and Unit 6 start

- Units 1–2 (Cut 16, locked): 4,104 frames = 136.80 s
- Unit 3 v2: 4,084 frames; Unit 4 v1: 1,928; Unit 5 v1: 3,085
- **Units 1–5 total: 13,201 frames = 440.03 s = 7:20.03**
- **Unit 6 would start at frame 13,202, film time 7:20.0** — 31 frames
  (1.03 s) earlier than in Cut 16 (7:21.07), exactly the sum of the pause
  edits (Unit 3 −61, Unit 4 +20, Unit 5 +10). With Unit 6 at its Cut 16
  length (2,340 frames) the film would be 15,541 frames = 8:38.03, before
  any of Hadi's pending pause calls.

## Method notes

- Frame extraction by input seek discards frames with pts < seek time, so
  seeks were placed 0.005 s before each frame's pts and verified by hash
  against neighbouring frames (an initial +0.001 s offset silently returned
  the next frame and failed on the last frame — caught and redone).
- One earlier whole-file `select` decode was OOM-killed under concurrent
  Unit 6/dashboard load; all measurements above are from the seek-based
  rerun at 1 thread.
