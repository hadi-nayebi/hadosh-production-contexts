# Unit 5 · Ravi v1: QA (Dec 23, 2026 ~06:00 EST)

Video: `deliver/Unit-05-Ravi-v1.mp4`: 3,085 frames (Cut 16 had 3,075, plus 6 and 4 pause frames), 1:42.83, 18.6 MB.

| Check | Result | Evidence |
|---|---|---|
| Accents land on their word (±1 f) | PASS. Every landing is 0 or −1 f (U5-21 at −1). | `logs/verify_merge_v1b.json`, rechecked after the W12 and W14 merges |
| Untouched animation identical | PASS. The curve signature of all untouched curves is identical to Cut 16. | `logs/verify_merge_*.json` |
| Blink scan (proved on a known bug: it catches the Unit 2 v1 canoe blink F1101–1105) | PASS. 0 blinks and 0 effective blinks, same as Cut 16. | `logs/scan_v1.json` |
| Overshoot / exit drift | PASS. Exit drift 1,346 (= Cut 16). Overshoot rose from 2,041 to 2,049: the 8 new flags are all the tag grow + bounce on SPEEDBOAT/HOUSEBOAT (the intended hops and dot-to-full, F408–510). None are elsewhere. | diff of scan vs `unit5-inventory/work/scan_u5.json` |
| Tag leaders | PASS. They stay attached (gap ≤ 0.02 px) and appear with the dot, not before it. | W12/W14 verify |
| Picture outside the changed frames | PASS. On every unchanged frame, v1 differs from Cut 16 by at most 15 luma levels at 160×90 (re-encode noise). There is no larger difference outside the 11 changed windows. | `deliver/QA-video.json` |
| Black frames | PASS. 0 | QA-video.json |
| Environment match / brightness | PASS. Mean luma is 36.27 in v1 vs 36.30 in Cut 16, so there is no brightness step. Same renderer, same scene look. | QA-video.json |
| Spelling | PASS. No text object was edited; only timing, scale and glow curves changed. | merge signature |
| Exit neighbourhood + joins | PASS. The first and last frames match Cut 16, so the 4→5 and 5→6 picture joins are unchanged (the last frame differs by 2 levels). No exits were retimed. | QA-video.json |
| Pauses | PASS. Voice takes are moved whole and are sample-identical to Cut 16 (max diff 0.0). Silence was inserted only at "boats?" (+0.20 s) and "runs together." (+0.13 s). | `deliver/QA-audio.json` |
| Music is one untouched continuous run | PASS. The bed is the clean recording from 59.372 s × the volume curve, with max error 1.0 LSB (24-bit) after the 1 s join crossfade. | QA-audio.json |
| Music level every 0.5 s | PASS. Lowest block −55.6 dB; 2 single blocks below −55 dB, both at music phrase ends; none longer than 0.5 s under voice. | QA-audio.json |
| 4→5 join (restart, 1 s crossfade) | PASS. Lowest −55.6 dB for one 0.5 s block, then normal. | QA-audio.json |
| 5→6 join | PASS by plan. The recording is sample-contiguous into Unit 6's run (min −49.6 dB). The Cut 16 dip is gone once Unit 6 uses its clean bed (Unit 6 upgrade). | `clean-music/logs/qa_joins.json` |
| Loudness | PASS. −14.7 LUFS integrated, true peak −1.9 dBFS (≤ −1). | QA-audio.json |
| Mix | PASS. Mix = voice + bed exactly (error 3e-8). No clicks: the largest sample step is 0.21, which is within normal program audio. | QA-audio.json |

Duplicate frames (identical to the one before at 160×90): v1 has 126 and Cut 16 has 338, all inside still holds. v1 has fewer because it was rendered fresh in one pass. The 10 pause-hold frames are intended.

**Flags (your eye):** U5-49's "boat" rise now crosses the fading "ness" about 7 frames earlier (~F2653), and at F409/F458 the tag leader is full length to the tiny dot.

## Re-check after the leader fix (Dec 23, 2026 ~06:45 EST)
- **Leader pop: FIXED.** On the leader-line pixels only, the worst one-frame step went from 112.6 to 39.7 levels (SPEEDBOAT, now spread over F409–416) and from 80.0 to 51.8 (HOUSEBOAT, spread over F458–465). The large steps right after full size (F418, F467) are the existing bounce moving the line, unchanged from before. Data: `items/W12L/leader_steps.json`; proof crop `items/W12L/proof_leader_409_411_413.png`; strips `deliver/strips/U5-12-speedboat-tag.png`, `U5-14-houseboat-tag.png`.
- **Everything else unchanged:** 3,085 frames. Frames 1–365 and 501–3085 decode byte-identical to the pre-fix file; frames 366–404 / 421–453 / 471–500 differ only by encoder noise (mean ≤ 0.14 levels) because the encoder re-coded that stretch. Audio bit-identical.
- **Unit 4 → Unit 5 picture join (with the new Unit 4 v1): FLAG for the Unit 4 build.** Unit 4 v1's last frame is darker than Cut 16's (mean 27.6 vs 31.4 levels; 637 px differ by > 30, the origin dot is smaller), while Unit 5 v1's first frame still matches Cut 16. So the step at the join is now 3.23 mean / 992 px > 30, where Cut 16 had none. The cause is on the Unit 4 side (its end frame changed); Unit 5 needs no change. Image `items/W12L/join_u4v1_c16last_u4v1last_u5v1first.png` (Cut 16 Unit 4 last | Unit 4 v1 last | Unit 5 v1 first).
